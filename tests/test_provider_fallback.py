"""Unit and integration tests for automatic per-call provider fallback."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import cv2
import numpy as np

from ocr_engine_core.config.pipeline_config import PipelineConfig
from ocr_engine_core.cropper import Cropper
from ocr_engine_core.exceptions import (
    CroppingError,
    ErrorCode,
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
    ProviderServerError,
)
from ocr_engine_core.extractor import Extractor, TARGETS
from ocr_engine_core.providers.base import BoundingBox, ModelProvider, TokenUsage
from ocr_engine_core.toolbox import OcrToolbox


class _StubProvider(ModelProvider):
    """Configurable stub provider recording schema/max_tokens per call."""

    def __init__(
        self,
        name: str,
        model_name: str,
        *,
        reasoning: dict[str, Any] | None = None,
        bbox_fn=None,
        completion_fn=None,
    ) -> None:
        super().__init__(model_name=model_name, api_key="stub-key")
        self.name = name
        self.reasoning = reasoning
        self._bbox_fn = bbox_fn
        self._completion_fn = completion_fn
        self.bbox_calls: list[dict[str, Any]] = []
        self.completion_calls: list[dict[str, Any]] = []

    def detect_bounding_boxes(self, image_path, prompt, schema, max_tokens=2000):
        self.bbox_calls.append(
            {
                "image_path": image_path,
                "schema": schema,
                "max_tokens": max_tokens,
            }
        )
        if self._bbox_fn is not None:
            return self._bbox_fn(image_path, schema)
        return [], TokenUsage()

    def structured_completion(self, image_path, prompt, schema=None, max_tokens=4000):
        self.completion_calls.append(
            {
                "image_path": image_path,
                "schema": schema,
                "max_tokens": max_tokens,
            }
        )
        if self._completion_fn is not None:
            return self._completion_fn(image_path, schema, max_tokens)
        return {}, TokenUsage()


def _valid_section_boxes() -> list[BoundingBox]:
    return [
        BoundingBox(name="header", x_min=40, y_min=20, x_max=960, y_max=150),
        BoundingBox(name="team_a", x_min=40, y_min=160, x_max=560, y_max=520),
        BoundingBox(name="team_b", x_min=40, y_min=530, x_max=560, y_max=880),
        BoundingBox(name="progressive_score", x_min=580, y_min=160, x_max=960, y_max=880),
        BoundingBox(name="footer", x_min=40, y_min=890, x_max=960, y_max=980),
    ]


def _write_test_sheet(path: Path, width: int = 800, height: int = 1200) -> None:
    canvas = np.full((height, width, 3), 240, dtype=np.uint8)
    cv2.imwrite(str(path), canvas)


class FallbackConfigResolutionTest(unittest.TestCase):
    def test_global_fallback_env_maps_gemini_models_to_openrouter(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "OCR_DEFAULT_CROPPER_PROVIDER": "gemini",
                "OCR_DEFAULT_CROPPER_MODEL": "gemini-3-flash-preview",
                "OCR_DEFAULT_EXTRACTOR_PROVIDER": "gemini",
                "OCR_DEFAULT_EXTRACTOR_MODEL": "gemini-4-carbon",
                "OCR_DEFAULT_EXTRACTOR_REASONING": '{"effort":"low"}',
                "OCR_FALLBACK_PROVIDER": "openrouter",
            },
            clear=True,
        ):
            cfg = PipelineConfig(gemini_api_key="gem-key", openrouter_api_key="or-key")

        self.assertEqual(cfg.fallback_provider, "openrouter")
        self.assertEqual(
            cfg.get_cropper_fallback(),
            ("openrouter", "google/gemini-3-flash-preview", "or-key"),
        )
        self.assertEqual(
            cfg.get_extractor_fallback(),
            (
                "openrouter",
                "google/gemini-4-carbon",
                "or-key",
                {"effort": "low", "exclude": True},
            ),
        )

    def test_google_alias_and_phase_specific_overrides(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "OCR_DEFAULT_CROPPER_PROVIDER": "openrouter",
                "OCR_DEFAULT_CROPPER_MODEL": "google/gemini-3-flash-preview",
                "OCR_DEFAULT_EXTRACTOR_PROVIDER": "openrouter",
                "OCR_DEFAULT_EXTRACTOR_MODEL": "google/gemini-4-carbon",
                "OCR_FALLBACK_PROVIDER": "google",
                "OCR_FALLBACK_EXTRACTOR_MODEL": "gemini-3-pro-preview",
                "OCR_FALLBACK_EXTRACTOR_REASONING": "medium",
            },
            clear=True,
        ):
            cfg = PipelineConfig(gemini_api_key="gem-key", openrouter_api_key="or-key")

        self.assertEqual(cfg.fallback_provider, "gemini")
        self.assertEqual(
            cfg.get_cropper_fallback(),
            ("gemini", "gemini-3-flash-preview", "gem-key"),
        )
        self.assertEqual(
            cfg.get_extractor_fallback(),
            ("gemini", "gemini-3-pro-preview", "gem-key", {"effort": "medium", "exclude": True}),
        )

    def test_missing_fallback_api_key_gracefully_disables_fallback(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "OCR_DEFAULT_CROPPER_PROVIDER": "gemini",
                "OCR_DEFAULT_CROPPER_MODEL": "gemini-3-flash-preview",
                "OCR_DEFAULT_EXTRACTOR_PROVIDER": "gemini",
                "OCR_DEFAULT_EXTRACTOR_MODEL": "gemini-4-carbon",
                "OCR_FALLBACK_PROVIDER": "openrouter",
            },
            clear=True,
        ):
            cfg = PipelineConfig(gemini_api_key="gem-key", openrouter_api_key="")

        self.assertIsNone(cfg.get_cropper_fallback())
        self.assertIsNone(cfg.get_extractor_fallback())

    def test_identical_primary_and_fallback_skips_redundant_call(self) -> None:
        cfg = PipelineConfig(
            cropper_provider="openrouter",
            cropper_model="google/gemini-3-flash-preview",
            extractor_provider="openrouter",
            extractor_model="google/gemini-4-carbon",
            fallback_provider="openrouter",
            openrouter_api_key="or-key",
        )
        self.assertIsNone(cfg.get_cropper_fallback())
        self.assertIsNone(cfg.get_extractor_fallback())


class CropperFallbackTest(unittest.TestCase):
    def test_detect_sections_falls_back_with_openrouter_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sheet = tmp_path / "sheet.jpg"
            out_dir = tmp_path / "sections"
            out_dir.mkdir()
            _write_test_sheet(sheet)

            def _fail_primary(image_path, schema):
                self.assertEqual(schema["type"], "OBJECT")
                raise ProviderRateLimitError("429 quota exceeded", provider="gemini")

            def _ok_fallback(image_path, schema):
                self.assertEqual(schema["type"], "object")
                return _valid_section_boxes(), TokenUsage(
                    prompt_tokens=100,
                    completion_tokens=40,
                    total_tokens=140,
                )

            primary = _StubProvider("gemini", "gemini-3-flash-preview", bbox_fn=_fail_primary)
            fallback = _StubProvider(
                "openrouter",
                "google/gemini-3-flash-preview",
                bbox_fn=_ok_fallback,
            )
            cropper = Cropper(primary, fallback_provider=fallback)

            boxes, meta = cropper.detect_and_crop_sections(sheet, out_dir)

            self.assertEqual(len(boxes), 5)
            self.assertEqual(len(primary.bbox_calls), 1)
            self.assertEqual(len(fallback.bbox_calls), 1)
            self.assertEqual(meta.detector, "openrouter")
            self.assertEqual(meta.model, "google/gemini-3-flash-preview")
            self.assertEqual(meta.usage["total_tokens"], 140)
            self.assertEqual(len(meta.warnings), 1)
            self.assertEqual(meta.warnings[0]["type"], "provider_fallback")
            self.assertEqual(meta.warnings[0]["error_code"], ErrorCode.PROVIDER_RATE_LIMIT)

    def test_domain_layout_error_does_not_trigger_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sheet = tmp_path / "sheet.jpg"
            out_dir = tmp_path / "sections"
            out_dir.mkdir()
            _write_test_sheet(sheet)

            def _incomplete_boxes(image_path, schema):
                return [
                    BoundingBox(name="header", x_min=40, y_min=20, x_max=960, y_max=150),
                ], TokenUsage(prompt_tokens=20, completion_tokens=10, total_tokens=30)

            primary = _StubProvider("gemini", "gemini-3-flash-preview", bbox_fn=_incomplete_boxes)
            fallback = _StubProvider("openrouter", "google/gemini-3-flash-preview")
            cropper = Cropper(primary, fallback_provider=fallback)

            with self.assertRaises(CroppingError) as ctx:
                cropper.detect_and_crop_sections(sheet, out_dir)

            self.assertEqual(ctx.exception.code, ErrorCode.CROP_SECTION_NOT_FOUND)
            self.assertEqual(len(fallback.bbox_calls), 0)

    def test_team_fouls_falls_back_per_team_independently(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sections_dir = Path(tmp)
            _write_test_sheet(sections_dir / "team_a.png", width=500, height=400)
            _write_test_sheet(sections_dir / "team_b.png", width=500, height=400)

            def _primary_team_fouls(image_path: Path, schema):
                if image_path.name == "team_b.png":
                    raise ProviderServerError("503 unavailable", provider="gemini")
                return [
                    BoundingBox(name="team_fouls", x_min=100, y_min=100, x_max=800, y_max=700)
                ], TokenUsage(prompt_tokens=20, completion_tokens=5, total_tokens=25)

            def _fallback_team_fouls(image_path: Path, schema):
                return [
                    BoundingBox(name="team_fouls", x_min=100, y_min=100, x_max=800, y_max=700)
                ], TokenUsage(prompt_tokens=30, completion_tokens=10, total_tokens=40)

            primary = _StubProvider("gemini", "gemini-3-flash-preview", bbox_fn=_primary_team_fouls)
            fallback = _StubProvider(
                "openrouter",
                "google/gemini-3-flash-preview",
                bbox_fn=_fallback_team_fouls,
            )
            cropper = Cropper(primary, fallback_provider=fallback)

            boxes, meta = cropper.detect_and_crop_team_fouls(sections_dir)

            self.assertEqual(len(boxes), 2)
            self.assertEqual(len(fallback.bbox_calls), 1)
            self.assertEqual(meta.detector, "gemini,openrouter")
            self.assertEqual(meta.model, "gemini-3-flash-preview,google/gemini-3-flash-preview")
            self.assertEqual(meta.usage["total_tokens"], 65)
            self.assertEqual(len(meta.warnings), 1)
            self.assertEqual(meta.warnings[0]["section"], "team_b")

            fouls_meta = json.loads((sections_dir / "fouls_boxes.json").read_text(encoding="utf-8"))
            self.assertEqual(fouls_meta["per_team_meta"]["team_a"]["detector"], "gemini")
            self.assertFalse(fouls_meta["per_team_meta"]["team_a"]["used_fallback"])
            self.assertEqual(fouls_meta["per_team_meta"]["team_b"]["detector"], "openrouter")
            self.assertTrue(fouls_meta["per_team_meta"]["team_b"]["used_fallback"])

    def test_dual_failure_preserves_both_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sheet = tmp_path / "sheet.jpg"
            _write_test_sheet(sheet)

            def _fail_primary(image_path, schema):
                raise ProviderRateLimitError("429 primary", provider="gemini")

            def _fail_fallback(image_path, schema):
                raise ProviderAuthError("402 no credits", provider="openrouter")

            primary = _StubProvider("gemini", "gemini-3-flash-preview", bbox_fn=_fail_primary)
            fallback = _StubProvider("openrouter", "google/gemini-3-flash-preview", bbox_fn=_fail_fallback)
            cropper = Cropper(primary, fallback_provider=fallback)

            with self.assertRaises(ProviderError) as ctx:
                cropper.detect_and_crop_sections(sheet, tmp_path)

            err = ctx.exception
            self.assertIsNotNone(err.details)
            assert err.details is not None
            self.assertEqual(err.details["primary_error"]["code"], ErrorCode.PROVIDER_RATE_LIMIT)
            self.assertEqual(err.details["primary_error"]["provider"], "gemini")
            self.assertEqual(err.details["fallback_error"]["code"], ErrorCode.PROVIDER_AUTH)
            self.assertEqual(err.details["fallback_error"]["provider"], "openrouter")


class ExtractorFallbackTest(unittest.TestCase):
    def _create_section_images(self, sections_dir: Path) -> None:
        for target in TARGETS:
            _write_test_sheet(sections_dir / target.image_name, width=300, height=200)

    def test_only_failing_section_falls_back_with_reasoning_and_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sections_dir = Path(tmp)
            self._create_section_images(sections_dir)

            def _primary_extract(image_path: Path, schema, max_tokens: int):
                if image_path.name == "progressive_score.png":
                    raise ProviderServerError("500 upstream error", provider="gemini")
                return {"ok": image_path.stem}, TokenUsage(
                    prompt_tokens=50, completion_tokens=20, total_tokens=70
                )

            def _fallback_extract(image_path: Path, schema, max_tokens: int):
                self.assertEqual(image_path.name, "progressive_score.png")
                self.assertEqual(schema["type"], "object")
                self.assertGreaterEqual(max_tokens, 16000)
                return {"ok": "progressive_score_fb"}, TokenUsage(
                    prompt_tokens=80, completion_tokens=30, total_tokens=110
                )

            primary = _StubProvider(
                "gemini",
                "gemini-4-carbon",
                reasoning={"effort": "low"},
                completion_fn=_primary_extract,
            )
            fallback = _StubProvider(
                "openrouter",
                "google/gemini-4-carbon",
                reasoning={"effort": "low", "exclude": True},
                completion_fn=_fallback_extract,
            )
            extractor = Extractor(primary, fallback_provider=fallback)

            results, usage = extractor.extract_all_sections(sections_dir, max_workers=4)

            self.assertEqual(len(primary.completion_calls), len(TARGETS))
            self.assertEqual(len(fallback.completion_calls), 1)
            self.assertEqual(results["progressive_score"], {"ok": "progressive_score_fb"})
            self.assertEqual(results["header"], {"ok": "header"})
            self.assertEqual(usage.total_tokens, 6 * 70 + 110)

            meta = results["_meta"]
            self.assertEqual(meta["extractor_provider"], "gemini,openrouter")
            self.assertEqual(meta["extractor_model"], "gemini-4-carbon,google/gemini-4-carbon")
            self.assertEqual(len(meta["fallback_warnings"]), 1)
            self.assertEqual(meta["fallback_warnings"][0]["section"], "progressive_score")

    def test_extractor_dual_failure_raises_provider_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sections_dir = Path(tmp)
            self._create_section_images(sections_dir)

            def _always_fail(image_path: Path, schema, max_tokens: int):
                raise ProviderRateLimitError("rate limited", provider="gemini")

            def _fallback_fail(image_path: Path, schema, max_tokens: int):
                raise ProviderServerError("openrouter 502", provider="openrouter")

            primary = _StubProvider("gemini", "gemini-4-carbon", completion_fn=_always_fail)
            fallback = _StubProvider("openrouter", "google/gemini-4-carbon", completion_fn=_fallback_fail)
            extractor = Extractor(primary, fallback_provider=fallback)

            with self.assertRaises(ProviderError) as ctx:
                extractor.extract_all_sections(sections_dir, max_workers=2)

            assert ctx.exception.details is not None
            self.assertEqual(ctx.exception.details["primary_error"]["provider"], "gemini")
            self.assertEqual(ctx.exception.details["fallback_error"]["provider"], "openrouter")


class ToolboxFallbackTraceIntegrationTest(unittest.TestCase):
    def test_run_full_pipeline_records_fallback_warnings_and_providers_in_trace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sheet = tmp_path / "portrait_sheet.jpg"
            canvas = np.zeros((1600, 1200, 3), dtype=np.uint8)
            cv2.rectangle(canvas, (150, 150), (1050, 1450), (245, 245, 245), thickness=-1)
            cv2.imwrite(str(sheet), canvas)

            cropper_primary = _StubProvider(
                "gemini",
                "gemini-3-flash-preview",
                bbox_fn=lambda img, schema: (
                    (
                        [
                            BoundingBox(
                                name="team_fouls",
                                x_min=100,
                                y_min=100,
                                x_max=800,
                                y_max=700,
                            )
                        ],
                        TokenUsage(prompt_tokens=15, completion_tokens=5, total_tokens=20),
                    )
                    if img.name in ("team_a.png", "team_b.png")
                    else (_ for _ in ()).throw(
                        ProviderRateLimitError("429 cropper", provider="gemini")
                    )
                ),
            )
            cropper_fallback = _StubProvider(
                "openrouter",
                "google/gemini-3-flash-preview",
                bbox_fn=lambda img, schema: (
                    _valid_section_boxes(),
                    TokenUsage(prompt_tokens=90, completion_tokens=20, total_tokens=110),
                ),
            )
            extractor_primary = _StubProvider(
                "gemini",
                "gemini-4-carbon",
                reasoning={"effort": "low"},
                completion_fn=lambda img, schema, max_tokens: (
                    (_ for _ in ()).throw(ProviderServerError("503 footer", provider="gemini"))
                    if img.name == "footer.png"
                    else (
                        {"section": img.stem},
                        TokenUsage(prompt_tokens=30, completion_tokens=10, total_tokens=40),
                    )
                ),
            )
            extractor_fallback = _StubProvider(
                "openrouter",
                "google/gemini-4-carbon",
                reasoning={"effort": "low", "exclude": True},
                completion_fn=lambda img, schema, max_tokens: (
                    {"section": "footer_fb"},
                    TokenUsage(prompt_tokens=50, completion_tokens=15, total_tokens=65),
                ),
            )

            def _fake_create(provider_type, model_name, api_key, **kwargs):
                mapping = {
                    ("gemini", "gemini-3-flash-preview"): cropper_primary,
                    ("openrouter", "google/gemini-3-flash-preview"): cropper_fallback,
                    ("gemini", "gemini-4-carbon"): extractor_primary,
                    ("openrouter", "google/gemini-4-carbon"): extractor_fallback,
                }
                return mapping[(provider_type, model_name)]

            cfg = PipelineConfig(
                cropper_provider="gemini",
                cropper_model="gemini-3-flash-preview",
                extractor_provider="gemini",
                extractor_model="gemini-4-carbon",
                fallback_provider="openrouter",
                gemini_api_key="gem-key",
                openrouter_api_key="or-key",
                orientation_mode="on_demand",
                validation_plugins=[],
            )

            with (
                mock.patch("ocr_engine_core.cropper.create_provider", side_effect=_fake_create),
                mock.patch("ocr_engine_core.extractor.create_provider", side_effect=_fake_create),
                mock.patch("ocr_engine_core.toolbox.create_provider", side_effect=_fake_create),
            ):
                toolbox = OcrToolbox(cfg)
                result = toolbox.run_full_pipeline(
                    sheet,
                    runs_dir=tmp_path / "runs",
                    run_id="run_fb",
                    use_run_layout=True,
                )

            self.assertTrue(result.success)
            trace = json.loads(Path(result.data["trace_path"]).read_text(encoding="utf-8"))
            self.assertEqual(trace["status"], "completed")
            self.assertEqual(trace["total_usage"]["provider"], "gemini,openrouter")

            steps_by_name = {step["step"]: step for step in trace["steps"]}
            self.assertEqual(steps_by_name["detect_sections"]["usage"]["provider"], "openrouter")
            self.assertEqual(len(steps_by_name["detect_sections"]["warnings"]), 1)
            self.assertEqual(
                steps_by_name["detect_sections"]["warnings"][0]["type"],
                "provider_fallback",
            )
            self.assertEqual(
                steps_by_name["extract_sections"]["usage"]["provider"],
                "gemini,openrouter",
            )
            self.assertEqual(len(steps_by_name["extract_sections"]["warnings"]), 1)
            self.assertEqual(
                steps_by_name["extract_sections"]["warnings"][0]["section"],
                "footer",
            )

            result_meta = result.data["result"]["meta"]
            self.assertEqual(result_meta["cropper"], "openrouter:google/gemini-3-flash-preview")
            self.assertEqual(
                result_meta["extractor"],
                "gemini,openrouter:gemini-4-carbon,google/gemini-4-carbon",
            )
            self.assertEqual(len(result_meta["provider_fallbacks"]), 2)


if __name__ == "__main__":
    unittest.main()
