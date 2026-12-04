"""Tests for GeminiProvider thinkingConfig, usage accounting, and Gemini defaults."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ocr_engine_core.config.pipeline_config import (
    PipelineConfig,
    SectionOverride,
    build_reasoning_config,
    normalize_provider_name,
    resolve_default_cropper,
    resolve_default_extractor,
    resolve_default_extractor_reasoning,
)
from ocr_engine_core.exceptions import ProviderInvalidResponseError
from ocr_engine_core.extractor import Extractor, ExtractionTarget
from ocr_engine_core.providers import create_provider
from ocr_engine_core.providers.gemini import GeminiProvider
from ocr_engine_core.toolbox import OcrToolbox
from ocr_engine_api.pipeline_options import build_config, parse_options_json


class GeminiProviderUnitTest(unittest.TestCase):
    def test_normalizes_google_prefix_in_model_name(self) -> None:
        provider = GeminiProvider("google/gemini-3-flash-preview", "secret-key")
        self.assertEqual(provider.model_name, "gemini-3-flash-preview")
        self.assertEqual(
            provider._request_url(),
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent",
        )

    def test_thinking_config_mapping_by_model_family(self) -> None:
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-3-flash-preview", None),
            {"thinkingLevel": "MINIMAL"},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-3-flash-preview", {"effort": "low"}),
            {"thinkingLevel": "LOW"},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-3-flash-preview", {"effort": "xhigh"}),
            {"thinkingLevel": "HIGH"},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-4-carbon", None),
            {"thinkingLevel": "LOW"},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-4-carbon", {"effort": "minimal"}),
            {"thinkingLevel": "LOW"},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-4-hydrogen", {"effort": "xhigh"}),
            {"thinkingLevel": "XHIGH"},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-2.5-flash", None),
            {"thinkingBudget": 0},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-2.5-pro", None),
            {"thinkingBudget": 128},
        )
        self.assertEqual(
            GeminiProvider._build_thinking_config("gemini-2.5-pro", {"effort": "low"}),
            {"thinkingBudget": 1024},
        )
        self.assertIsNone(
            GeminiProvider._build_thinking_config("gemini-2.0-flash", {"effort": "low"})
        )

    def test_max_output_tokens_floor_and_payload_thinking_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = Path(tmp) / "sheet.jpg"
            img.write_bytes(b"\xff\xd8\xff\xd9")

            captured: list[dict] = []

            def fake_make_request(payload: dict, context: str) -> dict:
                captured.append(payload)
                return {
                    "candidates": [
                        {
                            "finishReason": "STOP",
                            "content": {"parts": [{"text": json.dumps({"rotation_cw": "270"})}]},
                        }
                    ],
                    "usageMetadata": {
                        "promptTokenCount": 100,
                        "candidatesTokenCount": 8,
                        "thoughtsTokenCount": 12,
                        "totalTokenCount": 120,
                    },
                }

            flash3 = GeminiProvider("gemini-3-flash-preview", "key")
            with mock.patch.object(flash3, "_make_request", side_effect=fake_make_request):
                parsed, usage = flash3.structured_completion(
                    img, "orient", schema={"type": "OBJECT"}, max_tokens=100
                )

            self.assertEqual(parsed, {"rotation_cw": "270"})
            self.assertEqual(usage.prompt_tokens, 100)
            self.assertEqual(usage.completion_tokens, 20)
            self.assertEqual(usage.total_tokens, 120)

            gen_cfg = captured[0]["generationConfig"]
            self.assertEqual(gen_cfg["thinkingConfig"], {"thinkingLevel": "MINIMAL"})
            self.assertGreaterEqual(gen_cfg["maxOutputTokens"], 512)
            self.assertNotIn("thinkingBudget", gen_cfg["thinkingConfig"])

            gemini4 = GeminiProvider("gemini-4-carbon", "key")
            with mock.patch.object(gemini4, "_make_request", side_effect=fake_make_request):
                gemini4.structured_completion(img, "orient", schema={"type": "OBJECT"}, max_tokens=100)

            gen_cfg_4 = captured[1]["generationConfig"]
            self.assertEqual(gen_cfg_4["thinkingConfig"], {"thinkingLevel": "LOW"})
            self.assertGreaterEqual(gen_cfg_4["maxOutputTokens"], 2048)

            pro25 = GeminiProvider("gemini-2.5-pro", "key", reasoning={"effort": "medium"})
            with mock.patch.object(pro25, "_make_request", side_effect=fake_make_request):
                pro25.structured_completion(img, "orient", schema={"type": "OBJECT"}, max_tokens=256)

            gen_cfg_25 = captured[2]["generationConfig"]
            self.assertEqual(gen_cfg_25["thinkingConfig"], {"thinkingBudget": 4096})
            self.assertGreaterEqual(gen_cfg_25["maxOutputTokens"], 4608)

    def test_extract_text_ignores_thought_parts(self) -> None:
        provider = GeminiProvider("gemini-3-flash-preview", "key")
        body = {
            "candidates": [
                {
                    "finishReason": "STOP",
                    "content": {
                        "parts": [
                            {"thought": True, "text": "internal reasoning"},
                            {"text": '{"rotation_cw": "90"}'},
                        ]
                    },
                }
            ]
        }
        self.assertEqual(provider._extract_text(body, "ctx"), '{"rotation_cw": "90"}')

    def test_max_tokens_with_unrepairable_json_raises_when_schema_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = Path(tmp) / "sheet.jpg"
            img.write_bytes(b"\xff\xd8\xff\xd9")

            provider = GeminiProvider("gemini-3-flash-preview", "key")
            truncated_body = {
                "candidates": [
                    {
                        "finishReason": "MAX_TOKENS",
                        "content": {
                            "parts": [{"text": '{"sections":[{"name":"header","x_min":840,'}]
                        },
                    }
                ],
                "usageMetadata": {
                    "promptTokenCount": 1446,
                    "candidatesTokenCount": 64,
                    "thoughtsTokenCount": 1921,
                    "totalTokenCount": 3431,
                },
            }
            with mock.patch.object(provider, "_make_request", return_value=truncated_body):
                with self.assertRaises(ProviderInvalidResponseError) as ctx:
                    provider.structured_completion(
                        img,
                        "crop",
                        schema={"type": "OBJECT"},
                        max_tokens=2000,
                    )

            msg = str(ctx.exception)
            self.assertIn("MAX_TOKENS", msg)
            self.assertIn("thoughtsTokenCount=1921", msg)
            self.assertIn("candidatesTokenCount=64", msg)


class GeminiDefaultsAndWiringTest(unittest.TestCase):
    def test_google_alias_normalizes_to_canonical_gemini(self) -> None:
        self.assertEqual(normalize_provider_name("google"), "gemini")
        provider = create_provider(
            "google",
            "google/gemini-3-flash-preview",
            "key",
            reasoning={"effort": "low"},
        )
        self.assertIsInstance(provider, GeminiProvider)
        self.assertEqual(provider.name, "gemini")
        self.assertEqual(provider.model_name, "gemini-3-flash-preview")
        self.assertEqual(provider.reasoning, {"effort": "low"})

        with mock.patch.dict(os.environ, {"GOOGLE_API_KEY": "g-key"}, clear=True):
            cfg = PipelineConfig(
                cropper_provider="google",  # type: ignore[arg-type]
                cropper_model="gemini-3-flash-preview",
                extractor_provider="google",  # type: ignore[arg-type]
                extractor_model="gemini-3-flash-preview",
                section_overrides={
                    "footer": SectionOverride(
                        provider="google",  # type: ignore[arg-type]
                        model="gemini-3-flash-preview",
                    )
                },
            )
        self.assertEqual(cfg.cropper_provider, "gemini")
        self.assertEqual(cfg.extractor_provider, "gemini")
        self.assertEqual(cfg.section_overrides["footer"].provider, "gemini")
        self.assertEqual(cfg.extractor_reasoning, {"effort": "low"})

    def test_cropper_env_defaults_apply_to_pipeline_config_and_api(self) -> None:
        env = {
            "OCR_DEFAULT_CROPPER_PROVIDER": "gemini",
            "OCR_DEFAULT_CROPPER_MODEL": "gemini-3-flash-preview",
            "OCR_DEFAULT_EXTRACTOR_PROVIDER": "gemini",
            "OCR_DEFAULT_EXTRACTOR_MODEL": "gemini-3-flash-preview",
            "OCR_DEFAULT_EXTRACTOR_REASONING": "low",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(resolve_default_cropper(), ("gemini", "gemini-3-flash-preview"))
            self.assertEqual(resolve_default_extractor(), ("gemini", "gemini-3-flash-preview"))

            core_cfg = PipelineConfig()
            api_cfg = build_config(parse_options_json(None))
            explicit_cropper = build_config(
                parse_options_json('{"cropper_provider": "openrouter", "cropper_model": "google/gemini-3-flash-preview"}')
            )

        for cfg in (core_cfg, api_cfg):
            self.assertEqual(cfg.cropper_provider, "gemini")
            self.assertEqual(cfg.cropper_model, "gemini-3-flash-preview")
            self.assertEqual(cfg.extractor_provider, "gemini")
            self.assertEqual(cfg.extractor_model, "gemini-3-flash-preview")
            self.assertEqual(cfg.extractor_reasoning, {"effort": "low", "exclude": True})

        self.assertEqual(explicit_cropper.cropper_provider, "openrouter")
        self.assertEqual(explicit_cropper.cropper_model, "google/gemini-3-flash-preview")

    def test_toolbox_and_extractor_propagate_gemini_reasoning_and_headroom(self) -> None:
        env = {
            "GOOGLE_API_KEY": "g-key",
            "OCR_DEFAULT_CROPPER_PROVIDER": "gemini",
            "OCR_DEFAULT_CROPPER_MODEL": "gemini-3-flash-preview",
            "OCR_DEFAULT_EXTRACTOR_PROVIDER": "gemini",
            "OCR_DEFAULT_EXTRACTOR_MODEL": "gemini-3-flash-preview",
            "OCR_DEFAULT_EXTRACTOR_REASONING": "low",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            cfg = PipelineConfig()
            toolbox = OcrToolbox(cfg)
            extractor = toolbox._build_extractor(cfg)

        self.assertIsInstance(toolbox.cropper.provider, GeminiProvider)
        self.assertIsNone(getattr(toolbox.cropper.provider, "reasoning", None))
        self.assertIsInstance(extractor.provider, GeminiProvider)
        self.assertEqual(extractor.provider.reasoning, {"effort": "low", "exclude": True})

        with tempfile.TemporaryDirectory() as tmp:
            img = Path(tmp) / "header.png"
            img.write_bytes(b"png")
            target = ExtractionTarget("header", "header.png", "prompt", "header", 1200)
            with mock.patch.object(
                extractor.provider,
                "structured_completion",
                return_value=({}, None),
            ) as mocked_call:
                extractor._extract_section(img, target)

            self.assertGreaterEqual(mocked_call.call_args.kwargs["max_tokens"], 16000)

    def test_reasoning_helpers_cover_gemini3_and_gemini25(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(
                resolve_default_extractor_reasoning("gemini", "gemini-3-flash-preview"),
                {"effort": "low"},
            )
            self.assertIsNone(
                resolve_default_extractor_reasoning("gemini", "gemini-2.5-flash")
            )
            self.assertEqual(
                build_reasoning_config("medium", "gemini", "gemini-3-flash-preview"),
                {"effort": "medium", "exclude": True},
            )

    def test_section_override_propagates_reasoning_to_gemini(self) -> None:
        env = {"GOOGLE_API_KEY": "g-key"}
        with mock.patch.dict(os.environ, env, clear=True):
            cfg = PipelineConfig(
                cropper_provider="gemini",
                cropper_model="gemini-3-flash-preview",
                extractor_provider="gemini",
                extractor_model="gemini-2.5-flash",
                section_overrides={
                    "progressive_score": SectionOverride(
                        provider="gemini",
                        model="gemini-3-flash-preview",
                        reasoning={"effort": "high"},
                    )
                },
            )
            toolbox = OcrToolbox(cfg)
            extractor = toolbox._build_extractor(cfg)

        override_provider = extractor.section_providers["progressive_score"]
        self.assertIsInstance(override_provider, GeminiProvider)
        self.assertEqual(override_provider.reasoning, {"effort": "high"})

    def test_cli_run_pipeline_uses_env_cropper_defaults(self) -> None:
        from ocr_engine_cli import run_pipeline

        with tempfile.TemporaryDirectory() as tmp:
            img = Path(tmp) / "sheet.jpg"
            img.write_bytes(b"img")

            captured_configs: list[PipelineConfig] = []

            class FakePipeline:
                def __init__(self, config: PipelineConfig) -> None:
                    captured_configs.append(config)
                    self.last_context = None

                def process(self, *args, **kwargs):  # noqa: ANN002, ANN003
                    return {"match_status": "success", "validation_warnings": [], "meta": {}}

                def save_result(self, result, path):  # noqa: ANN001
                    return None

            env = {
                "OCR_DEFAULT_CROPPER_PROVIDER": "google",
                "OCR_DEFAULT_CROPPER_MODEL": "gemini-3-flash-preview",
                "OCR_DEFAULT_EXTRACTOR_PROVIDER": "gemini",
                "OCR_DEFAULT_EXTRACTOR_MODEL": "gemini-3-flash-preview",
            }
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(
                run_pipeline, "load_dotenv", return_value=None
            ), mock.patch.object(
                run_pipeline, "FibaOcrPipeline", FakePipeline
            ), mock.patch(
                "sys.argv",
                ["ocr-run", str(img), "--output-dir", str(Path(tmp) / "out")],
            ):
                run_pipeline.main()

            self.assertEqual(len(captured_configs), 1)
            cfg = captured_configs[0]
            self.assertEqual(cfg.cropper_provider, "gemini")
            self.assertEqual(cfg.cropper_model, "gemini-3-flash-preview")
            self.assertEqual(cfg.extractor_provider, "gemini")
            self.assertEqual(cfg.extractor_model, "gemini-3-flash-preview")
            self.assertEqual(cfg.extractor_reasoning, {"effort": "low"})

    def test_orientation_fallback_uses_medium_reasoning_for_gemini_cropper(self) -> None:
        from ocr_engine_core.orientation import _call_llm_fallback

        with tempfile.TemporaryDirectory() as tmp:
            thumb = Path(tmp) / "thumb.jpg"
            thumb.write_bytes(b"\xff\xd8\xff\xd9")

            cropper_provider = GeminiProvider("gemini-3-flash-preview", "g-key")
            captured_payloads: list[dict] = []

            def fake_post_json(url, payload, headers, context):  # noqa: ANN001
                captured_payloads.append(payload)
                return {
                    "candidates": [
                        {
                            "finishReason": "STOP",
                            "content": {"parts": [{"text": '{"rotation_cw": "270"}'}]},
                        }
                    ],
                    "usageMetadata": {
                        "promptTokenCount": 100,
                        "candidatesTokenCount": 8,
                        "thoughtsTokenCount": 400,
                        "totalTokenCount": 508,
                    },
                }

            with mock.patch.object(GeminiProvider, "_post_json", side_effect=fake_post_json):
                angle, usage = _call_llm_fallback(thumb, cropper_provider)

            self.assertEqual(angle, 270)
            self.assertEqual(usage.completion_tokens, 408)
            self.assertEqual(
                captured_payloads[0]["generationConfig"]["thinkingConfig"],
                {"thinkingLevel": "MEDIUM"},
            )

    def test_gemini_schema_strips_non_string_enums(self) -> None:
        from ocr_engine_core.resources.schemas import load_schema

        team_schema = load_schema("team", provider="gemini")
        foul_cell_props = team_schema["properties"]["players"]["items"]["properties"]["foul_cells"]["items"]["properties"]
        self.assertEqual(foul_cell_props["kind"]["type"], "STRING")
        self.assertIn("enum", foul_cell_props["kind"])
        self.assertEqual(foul_cell_props["free_throws"]["type"], "INTEGER")
        self.assertTrue(foul_cell_props["free_throws"]["nullable"])
        self.assertNotIn("enum", foul_cell_props["free_throws"])


if __name__ == "__main__":
    unittest.main()
