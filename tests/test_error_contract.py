"""Error contract across core, API, and MCP: callers must learn what failed and what to do next."""

from __future__ import annotations

import asyncio
import http.client
import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch
from urllib.error import HTTPError

import requests
from fastapi import HTTPException
from fastapi.testclient import TestClient
from PIL import Image

from ocr_engine_api.main import create_app
from ocr_engine_api.responses import sanitize_for_public_response
from ocr_engine_api.routes.runs import get_run_result, upload_and_create_run
from ocr_engine_api.services.run_executor import RunExecutor
from ocr_engine_api.services.run_repository import RunRepository
from ocr_engine_core.config.pipeline_config import PipelineConfig, resolve_correction_mode
from ocr_engine_core.exceptions import (
    ConfigurationError,
    ErrorCode,
    InputError,
    OcrEngineError,
    ProviderAuthError,
    ProviderConnectionError,
    ProviderInvalidResponseError,
    ProviderRateLimitError,
    ProviderServerError,
)
from ocr_engine_core.extractor import TARGETS, Extractor
from ocr_engine_core.providers import create_provider, run_with_provider_fallback
from ocr_engine_core.providers.base import TokenUsage
from ocr_engine_core.providers.docstrange import DocstrangeProvider
from ocr_engine_core.providers.openrouter import OpenrouterProvider
from ocr_engine_core.toolbox import OcrToolbox
from ocr_engine_core.tracing import RunTracer
from ocr_engine_core.types import RunContext
from ocr_engine_core.validation.registry import resolve_plugins
from ocr_engine_mcp.client import OcrApiClient
from ocr_engine_mcp.tools import poll_run, wait_for_run

PRODUCTION_ENV = {"OCR_ENV": "production", "OCR_ENGINE_API_KEY": "secret"}


class UnreadableSectionTest(unittest.TestCase):
    """A section the model could not return as JSON must never look like an empty success."""

    def test_every_section_fails_with_its_name(self) -> None:
        provider = StubProvider({"raw_text": '{"league": "x", "tourn'})
        extractor = Extractor(provider)

        for target in TARGETS:
            with self.subTest(section=target.name), self.assertRaises(ProviderInvalidResponseError) as exc:
                extractor._extract_section_with_provider(Path(target.image_name), target, provider)
            self.assertEqual(exc.exception.code, ErrorCode.PROVIDER_INVALID_RESPONSE)
            self.assertEqual(exc.exception.details, {"section": target.name, "model": "stub-model"})

    def test_fallback_provider_recovers_the_section(self) -> None:
        extractor = Extractor(
            StubProvider({"raw_text": "sorry"}),
            fallback_provider=StubProvider({"league": "x"}, name="backup"),
        )

        call = extractor._extract_section_with_fallback(Path("header.png"), TARGETS[0])

        self.assertTrue(call.used_fallback)
        self.assertEqual(call.value, {"league": "x"})


class ConfigurationAndInputTest(unittest.TestCase):
    def test_configuration_errors_are_typed_and_still_value_errors(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            config = PipelineConfig()
            cases = {
                ErrorCode.CONFIG_MISSING_API_KEY: config.get_cropper_api_key,
                ErrorCode.CONFIG_INVALID_PROVIDER: lambda: create_provider("nope", "m", "k"),
                ErrorCode.CONFIG_INVALID_OPTION: lambda: resolve_correction_mode("aply"),
            }
            for code, call in cases.items():
                with self.subTest(code=code), self.assertRaises(ConfigurationError) as exc:
                    call()
                self.assertIsInstance(exc.exception, ValueError)
                self.assertEqual(exc.exception.code, code)
                self.assertEqual(exc.exception.to_dict()["phase"], "configuration")

    def test_unknown_plugin_names_the_valid_ones(self) -> None:
        with self.assertRaises(ConfigurationError) as exc:
            resolve_plugins(["core_quarter_sum"])

        self.assertEqual(exc.exception.code, ErrorCode.CONFIG_INVALID_OPTION)
        self.assertIn("core_quarter_sums", exc.exception.message)

    def test_damaged_image_is_an_input_error_without_host_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "sheet.jpg"
            image.write_bytes(b"\xff\xd8\xffnot an image")
            toolbox = OcrToolbox.__new__(OcrToolbox)
            toolbox.config = PipelineConfig()
            context = RunContext.create_run(image, Path(tmp) / "runs", run_id="bad")

            with self.assertRaises(InputError) as exc:
                toolbox.preprocess_sheet(context, tracer=RunTracer(context))

        self.assertEqual(exc.exception.code, ErrorCode.INPUT_IMAGE_UNREADABLE)
        self.assertFalse(exc.exception.retryable)
        self.assertNotIn(tmp, exc.exception.message)


class ProviderTransportTest(unittest.TestCase):
    def _call(self, urlopen: Any) -> OcrEngineError:
        provider = OpenrouterProvider("model", "key")
        with patch("urllib.request.urlopen", side_effect=urlopen) as mocked:
            with patch.object(OpenrouterProvider, "_sleep_backoff"):
                with self.assertRaises(OcrEngineError) as exc:
                    provider._make_request({}, "header.png")
        self.attempts = mocked.call_count
        return exc.exception

    def test_non_json_success_body_is_a_retried_server_error(self) -> None:
        error = self._call(lambda *_a, **_k: FakeHttpBody(b"<html>gateway</html>"))

        self.assertIsInstance(error, ProviderServerError)
        self.assertTrue(error.retryable)
        self.assertEqual(self.attempts, OpenrouterProvider.MAX_ATTEMPTS)

    def test_dropped_connection_is_a_retried_connection_error(self) -> None:
        for dropped in (http.client.RemoteDisconnected("closed"), http.client.IncompleteRead(b"")):
            with self.subTest(dropped=type(dropped).__name__):
                error = self._call(dropped)
                self.assertIsInstance(error, ProviderConnectionError)
                self.assertTrue(error.retryable)
                self.assertEqual(self.attempts, OpenrouterProvider.MAX_ATTEMPTS)

    def test_dropped_connection_reaches_the_fallback_provider(self) -> None:
        backup = StubProvider({"ok": True}, name="backup")
        with patch("urllib.request.urlopen", side_effect=http.client.RemoteDisconnected("closed")):
            with patch.object(OpenrouterProvider, "_sleep_backoff"):
                call = run_with_provider_fallback(
                    OpenrouterProvider("model", "key"),
                    backup,
                    lambda p: (p._make_request({}, "ctx"), None) if p is not backup else ({"ok": True}, None),
                    phase="extraction",
                    step="extract_sections",
                )
        self.assertTrue(call.used_fallback)

    def test_provider_body_goes_to_details_not_to_the_message(self) -> None:
        error = self._call(HTTPError("http://x", 400, "Bad", {}, BytesIO(b"model not found")))

        self.assertNotIn("model not found", error.message)
        self.assertEqual(error.details, {"http_status": 400, "response": "model not found"})

    def test_docstrange_maps_http_status(self) -> None:
        cases = {401: ProviderAuthError, 429: ProviderRateLimitError, 500: ProviderServerError}
        for status, expected in cases.items():
            response = requests.Response()
            response.status_code = status
            response._content = b"provider says no"
            with self.subTest(status=status), tempfile.TemporaryDirectory() as tmp:
                image = Path(tmp) / "header.png"
                image.write_bytes(b"png")
                with patch("ocr_engine_core.providers.docstrange.requests.post", return_value=response) as post:
                    with patch("ocr_engine_core.providers.docstrange.time.sleep"):
                        with self.assertRaises(expected) as exc:
                            DocstrangeProvider("model", "key").structured_completion(image, "prompt")
                self.assertEqual(exc.exception.details["http_status"], status)
                self.assertEqual(post.call_count, DocstrangeProvider.MAX_RETRIES + 1 if status == 429 else 1)


class ApiErrorContractTest(unittest.TestCase):
    def test_invalid_settings_are_rejected_before_creating_a_run(self) -> None:
        cases = {
            ErrorCode.CONFIG_MISSING_API_KEY: ({}, None),
            ErrorCode.CONFIG_INVALID_OPTION: (
                {"OPENROUTER_API_KEY": "k"},
                json.dumps({"validation_plugins": ["core_quarter_sum"]}),
            ),
        }
        cases_env = {**cases, "env": ({"OPENROUTER_API_KEY": "k", "OCR_CORRECTION_MODE": "aply"}, None)}
        for name, (env, options) in cases_env.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                with patch.dict("os.environ", env, clear=True), self.assertRaises(HTTPException) as exc:
                    asyncio.run(
                        upload_and_create_run(
                            file=FakeUpload(jpeg_bytes()), run_id="r1", runs_dir=tmp, options_json=options
                        )
                    )
                self.assertEqual(exc.exception.status_code, 422)
                expected = ErrorCode.CONFIG_INVALID_OPTION if name == "env" else name
                self.assertEqual(exc.exception.detail["error"]["code"], expected)
                self.assertFalse((Path(tmp) / "r1").exists())

    def test_unexpected_failure_reports_step_and_is_logged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repository = RunRepository(tmp)
            repository.create_status("r1")
            with patch("ocr_engine_api.services.run_executor.OcrToolbox", CrashingToolbox):
                with self.assertLogs("ocr_engine_api.services.run_executor", "ERROR") as logs:
                    with self.assertRaises(KeyError):
                        RunExecutor(repository).run_full_pipeline(
                            Path("x.jpg"), run_id="r1", runs_dir=Path(tmp), config=PipelineConfig()
                        )
            error = repository.get_run("r1")["error"]

        self.assertEqual(error["code"], "INTERNAL_SERVER_ERROR")
        self.assertEqual(error["details"], {"step": "enhance_sections", "exception": "KeyError"})
        self.assertNotIn("/srv/secret", json.dumps(error))
        self.assertIn("r1", logs.output[0])

    def test_result_of_a_failed_run_carries_the_cause(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repository = RunRepository(tmp)
            repository.create_status("r1")
            error = ProviderAuthError(
                "auth", provider="openrouter", details={"http_status": 401, "response": "key sk-12"}
            ).to_dict()
            repository.update_status("r1", status="failed", error=error)

            with patch.dict("os.environ", {**PRODUCTION_ENV, "OCR_RUNS_DIR": tmp}, clear=True):
                with self.assertRaises(HTTPException) as exc:
                    asyncio.run(get_run_result("r1", runs_dir=tmp))

        body = exc.exception.detail["error"]
        self.assertEqual(body["code"], "RUN_FAILED")
        self.assertEqual(body["details"]["cause"]["code"], ErrorCode.PROVIDER_AUTH)
        self.assertEqual(body["details"]["cause"]["details"], {"http_status": 401})

    def test_every_http_error_has_the_same_top_level_shape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch.dict("os.environ", {"OCR_ENV": "development"}, clear=True):
            client = TestClient(create_app())
            cases = {
                "RUN_NOT_FOUND": client.get("/v1/runs/missing", params={"runs_dir": tmp}),
                "INVALID_REQUEST": client.get("/v1/runs", params={"limit": "abc"}),
                "HTTP_404": client.get("/v1/nope"),
                "HTTP_405": client.put("/health"),
            }
        for code, response in cases.items():
            with self.subTest(code=code):
                body = response.json()
                self.assertFalse(body["success"])
                self.assertEqual(body["error"]["code"], code)
                self.assertIs(body["error"]["retryable"], False)
                self.assertIn("detail", body)
        self.assertEqual(cases["RUN_NOT_FOUND"].json()["detail"]["error"]["code"], "RUN_NOT_FOUND")
        self.assertIn("query.limit", cases["INVALID_REQUEST"].json()["error"]["message"])
        self.assertEqual(cases["HTTP_405"].headers["allow"], "GET")

    def test_production_hides_provider_bodies_and_host_paths(self) -> None:
        trace = {
            "input": "/srv/runs/r1/input/sheet.jpg",
            "output_dir": "/srv/runs/r1/artifacts",
            "run_artifacts": [{"name": "sheet.jpg", "metadata": {"source_path": "/srv/runs/r1/input/sheet.jpg"}}],
            "steps": [
                {"input": {"image_path": "/srv/a.jpg", "mode": "apply"}, "output": {"processed_image": "/srv/b.jpg"}},
                {"input": {"sections_dir": "/srv/c"}, "error": {
                    "code": "INTERNAL_SERVER_ERROR", "type": "OSError", "message": "cannot open /srv/d.jpg",
                }},
                {"error": {"code": "PROVIDER_AUTH", "details": {
                    "http_status": 401, "primary_error": {"details": {"http_status": 401, "response": "sk-12"}},
                }}},
            ],
        }
        with patch.dict("os.environ", PRODUCTION_ENV, clear=True):
            public = sanitize_for_public_response(trace)

        self.assertNotIn("/srv", json.dumps(public))
        self.assertNotIn("sk-12", json.dumps(public))
        self.assertEqual(public["steps"][0]["input"], {"mode": "apply"})
        self.assertEqual(public["steps"][1]["error"]["type"], "OSError")
        self.assertEqual(public["steps"][2]["error"]["details"]["http_status"], 401)


class McpErrorContractTest(unittest.TestCase):
    def test_failed_run_stops_polling_and_says_what_to_do(self) -> None:
        cases = {
            "PROVIDER_RATE_LIMIT": (True, "new run"),
            "INPUT_IMAGE_UNREADABLE": (False, "readable photo"),
            "PROVIDER_AUTH": (False, "provider key"),
            "INTERNAL_SERVER_ERROR": (False, "run trace"),
        }
        for code, (retryable, hint) in cases.items():
            error = {"code": code, "message": "m", "retryable": retryable}
            client = api_client(200, {"run_id": "r1", "status": "failed", "error": error})
            for tool in (poll_run, wait_for_run):
                with self.subTest(code=code, tool=tool.__name__):
                    response = tool(client, "r1")
                    self.assertFalse(response["success"])
                    self.assertEqual(response["status"], "failed")
                    self.assertEqual(response["error"], error)
                    self.assertIn(hint, response["next_actions"][0])
                    self.assertNotIn("Poll again", " ".join(response["next_actions"]))

    def test_api_errors_keep_retryable_and_get_a_matching_next_action(self) -> None:
        cases = [
            (429, "RATE_LIMITED", True, {}, "retry the same request"),
            (409, "RUN_ALREADY_EXISTS", False, {}, "different run_id"),
            (422, "CONFIG_INVALID_OPTION", False, {}, "fix the option"),
            (422, "RUN_FAILED", False, {"cause": {"code": "PROVIDER_TIMEOUT", "retryable": True}}, "new run"),
        ]
        for status, code, retryable, details, hint in cases:
            error = {"code": code, "message": "m", "retryable": retryable, "details": details}
            with self.subTest(code=code):
                response = poll_run(api_client(status, {"success": False, "error": error}), "r1")
                self.assertIs(response["error"]["retryable"], retryable)
                self.assertIn(hint, response["next_actions"][0])

    def test_unreachable_api_is_retryable(self) -> None:
        client = OcrApiClient("http://api.test", session=SimpleNamespace(get=raise_connection_error))
        response = poll_run(client, "r1")

        self.assertEqual(response["error"]["code"], "API_CONNECTION_ERROR")
        self.assertIs(response["error"]["retryable"], True)
        self.assertIn("OCR_API_BASE_URL", response["next_actions"][0])

    def test_wait_timeout_is_retryable(self) -> None:
        response = wait_for_run(
            api_client(200, {"run_id": "r1", "status": "running"}),
            "r1",
            timeout_seconds=0.01,
            poll_interval_seconds=0.1,
        )
        self.assertEqual(response["error"]["code"], "RUN_TIMEOUT")
        self.assertIs(response["error"]["retryable"], True)


class StubProvider:
    def __init__(self, result: dict[str, Any], *, name: str = "stub") -> None:
        self.name = name
        self.model_name = f"{name}-model"
        self.result = result

    def structured_completion(self, **_kwargs: Any) -> tuple[dict[str, Any], TokenUsage]:
        return dict(self.result), TokenUsage()


class CrashingToolbox:
    def __init__(self, config: PipelineConfig) -> None:
        self.config = config

    def run_full_pipeline(self, *_args: Any, progress_callback: Any, **_kwargs: Any) -> None:
        progress_callback("step_start", {"step": "enhance_sections"})
        raise KeyError("/srv/secret/path")


class FakeHttpBody:
    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self) -> FakeHttpBody:
        return self

    def __exit__(self, *_exc: object) -> None:
        return None

    def read(self) -> bytes:
        return self.body


class FakeUpload:
    filename = "sheet.jpg"

    def __init__(self, content: bytes) -> None:
        self.stream = BytesIO(content)

    async def read(self, size: int = -1) -> bytes:
        return self.stream.read(size)


def jpeg_bytes() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (8, 8), "white").save(buffer, "JPEG")
    return buffer.getvalue()


def api_client(status: int, payload: dict[str, Any]) -> OcrApiClient:
    response = SimpleNamespace(status_code=status, text=json.dumps(payload), json=lambda: payload)
    return OcrApiClient("http://api.test", session=SimpleNamespace(get=lambda *_a, **_k: response))


def raise_connection_error(*_args: Any, **_kwargs: Any) -> None:
    raise requests.ConnectionError("refused")


if __name__ == "__main__":
    unittest.main()
