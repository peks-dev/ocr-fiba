"""Unit and integration tests for automatic EXIF + 0/90/180/270 orientation support."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from types import MethodType
from unittest import mock

import cv2
import numpy as np
import requests
from PIL import ExifTags, Image

from ocr_engine_core.config.pipeline_config import PipelineConfig
from ocr_engine_core.exceptions import CroppingError, ErrorCode
from ocr_engine_core.orientation import OrientationDecision, detect_orientation
from ocr_engine_core.preprocessor import _score_sheet_candidate, preprocess_sheet
from ocr_engine_core.providers.base import DetectionMeta, ModelProvider, PixelBox, TokenUsage
from ocr_engine_core.resources.schemas import load_schema
from ocr_engine_core.toolbox import OcrToolbox
from ocr_engine_core.tracing import RunTracer
from ocr_engine_core.types import ProviderUsage, ToolResult
from ocr_engine_core.utils.image_utils import (
    create_orientation_thumbnail,
    normalize_exif_orientation,
    read_image,
    rotate_image_cw,
)
from ocr_engine_core.validation import ValidationEngine

_EXIF_ORIENTATION_TAG = int(ExifTags.Base.Orientation)


class _FakeProvider(ModelProvider):
    name = "openrouter"

    def __init__(
        self,
        response: dict | None = None,
        usage: TokenUsage | None = None,
        model_name: str = "google/gemini-3-flash-preview",
    ) -> None:
        super().__init__(model_name=model_name, api_key="fake-key")
        self.response = response if response is not None else {"rotation_cw": "90"}
        self.usage = usage if usage is not None else TokenUsage(prompt_tokens=40, completion_tokens=5, total_tokens=45)
        self.calls: list[dict] = []

    def structured_completion(self, image_path, prompt, schema=None, max_tokens=4000):
        self.calls.append(
            {
                "image_path": image_path,
                "prompt": prompt,
                "schema": schema,
                "max_tokens": max_tokens,
            }
        )
        return self.response, self.usage

    def detect_bounding_boxes(self, image_path, prompt, schema, max_tokens=2000):
        return [], TokenUsage()


def _make_marked_upright_rgb(width: int = 80, height: int = 120) -> np.ndarray:
    """Create a white portrait RGB image with a bright red square in the top-left corner."""
    img = np.full((height, width, 3), 240, dtype=np.uint8)
    img[0:20, 0:20] = (230, 20, 20)  # Red corner marker at top-left
    return img


def _is_red_rgb(pixel: tuple[int, int, int]) -> bool:
    r, g, b = pixel
    return r > 170 and g < 80 and b < 80


def _mock_jev_http_response(payload: dict, status_code: int = 200) -> mock.Mock:
    resp = mock.Mock()
    resp.status_code = status_code
    resp.json.return_value = payload
    return resp


class ExifAndImageUtilsTest(unittest.TestCase):
    def test_normalize_exif_orientation_handles_3_6_8_and_strips_tag(self) -> None:
        upright = _make_marked_upright_rgb(width=80, height=120)

        # Stored pixels are pre-rotated opposite to the EXIF tag so exif_transpose restores upright.
        cases = [
            (3, np.rot90(upright, k=2)),  # EXIF 3 = 180°
            (6, np.rot90(upright, k=1)),  # EXIF 6 = 90° CW -> raw pixels rotated 90° CCW
            (8, np.rot90(upright, k=3)),  # EXIF 8 = 270° CW -> raw pixels rotated 90° CW
        ]

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for orientation_tag, raw_pixels in cases:
                with self.subTest(exif_orientation=orientation_tag):
                    src = tmp_path / f"exif_{orientation_tag}.jpg"
                    dst = tmp_path / f"norm_{orientation_tag}.jpg"

                    pil = Image.fromarray(raw_pixels)
                    exif = pil.getexif()
                    exif[_EXIF_ORIENTATION_TAG] = orientation_tag
                    pil.save(src, format="JPEG", quality=95, exif=exif)

                    transposed = normalize_exif_orientation(src, dst)
                    self.assertTrue(transposed)
                    self.assertTrue(dst.exists())

                    with Image.open(dst) as out_img:
                        self.assertEqual(out_img.size, (80, 120))
                        out_exif = out_img.getexif()
                        self.assertIn(out_exif.get(_EXIF_ORIENTATION_TAG), (None, 1))
                        # Marker restored to top-left corner
                        self.assertTrue(_is_red_rgb(out_img.getpixel((10, 10))))

    def test_normalize_exif_orientation_returns_false_when_identity_or_absent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "plain.png"
            dst = Path(tmp) / "plain.jpg"
            Image.new("RGBA", (80, 120), (255, 255, 255, 255)).save(src, format="PNG")

            transposed = normalize_exif_orientation(src, dst)
            self.assertFalse(transposed)
            self.assertTrue(dst.exists())
            with Image.open(dst) as out_img:
                self.assertEqual(out_img.size, (80, 120))
                self.assertEqual(out_img.mode, "RGB")

    def test_rotate_image_cw_for_all_valid_angles_and_invalid_raises(self) -> None:
        upright = _make_marked_upright_rgb(width=80, height=120)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "src.png"
            Image.fromarray(upright).save(src, format="PNG")

            out0 = rotate_image_cw(src, 0, tmp_path / "r0.png")
            with Image.open(out0) as img0:
                self.assertEqual(img0.size, (80, 120))
                self.assertTrue(_is_red_rgb(img0.getpixel((10, 10))))

            out90 = rotate_image_cw(src, 90, tmp_path / "r90.png")
            with Image.open(out90) as img90:
                self.assertEqual(img90.size, (120, 80))
                # Top-left moves to top-right after 90° CW
                self.assertTrue(_is_red_rgb(img90.getpixel((110, 10))))

            out180 = rotate_image_cw(src, 180, tmp_path / "r180.png")
            with Image.open(out180) as img180:
                self.assertEqual(img180.size, (80, 120))
                # Top-left moves to bottom-right after 180°
                self.assertTrue(_is_red_rgb(img180.getpixel((70, 110))))

            out270 = rotate_image_cw(src, 270, tmp_path / "r270.png")
            with Image.open(out270) as img270:
                self.assertEqual(img270.size, (120, 80))
                # Top-left moves to bottom-left after 270° CW (90° CCW)
                self.assertTrue(_is_red_rgb(img270.getpixel((10, 70))))

            for bad_angle in (45, -90, 360, True):
                with self.assertRaises(ValueError):
                    rotate_image_cw(src, bad_angle)  # type: ignore[arg-type]

    def test_create_orientation_thumbnail_respects_max_side_and_aspect(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "large.jpg"
            dst = Path(tmp) / "thumb.jpg"
            Image.new("RGB", (2400, 1800), (200, 200, 200)).save(src, format="JPEG")

            out = create_orientation_thumbnail(src, dst, max_side=768)
            self.assertEqual(out, dst)
            with Image.open(dst) as thumb:
                self.assertEqual(thumb.format, "JPEG")
                self.assertEqual(thumb.size, (768, 576))
                self.assertLessEqual(max(thumb.size), 768)


class LandscapePreprocessorTest(unittest.TestCase):
    def test_score_sheet_candidate_accepts_landscape_aspect_ratio(self) -> None:
        # Landscape canvas (h=1600, w=2000) containing a 1.32:1 horizontal sheet (w=1452, h=1100)
        image_shape = (1600, 2000, 3)
        landscape_quad = np.array(
            [[250, 250], [1702, 250], [1702, 1350], [250, 1350]],
            dtype=np.float32,
        )
        landscape_area = 1452.0 * 1100.0
        score = _score_sheet_candidate(landscape_quad, landscape_area, image_shape)

        # Equivalent portrait canvas/quad for symmetry comparison
        portrait_shape = (2000, 1600, 3)
        portrait_quad = np.array(
            [[250, 250], [1350, 250], [1350, 1702], [250, 1702]],
            dtype=np.float32,
        )
        portrait_score = _score_sheet_candidate(portrait_quad, landscape_area, portrait_shape)
        self.assertAlmostEqual(score, portrait_score, places=2)
        self.assertGreater(score, 4.5)

    def test_preprocess_sheet_detects_landscape_sheet_without_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "landscape.jpg"
            dst = tmp_path / "landscape_out.jpg"

            # Synthetic dark background with a horizontal 1.32:1 white sheet (area > 1_000_000)
            canvas = np.zeros((1600, 2000, 3), dtype=np.uint8)
            cv2.rectangle(canvas, (220, 220), (1780, 1400), (245, 245, 245), thickness=-1)
            cv2.imwrite(str(src), canvas)

            out = preprocess_sheet(src, dst)
            self.assertEqual(out, dst)
            self.assertTrue(dst.exists())
            warped = read_image(dst)
            h, w = warped.shape[:2]
            self.assertGreater(w, h)


class OrientationConfigAndSchemaTest(unittest.TestCase):
    def test_orientation_schema_loads_for_canonical_and_gemini(self) -> None:
        canonical = load_schema("orientation")
        self.assertEqual(canonical["required"], ["rotation_cw"])
        self.assertFalse(canonical["additionalProperties"])
        self.assertEqual(canonical["properties"]["rotation_cw"]["enum"], ["0", "90", "180", "270"])

        gemini = load_schema("orientation", provider="gemini")
        self.assertEqual(gemini["type"], "OBJECT")
        self.assertNotIn("additionalProperties", gemini)
        self.assertEqual(gemini["properties"]["rotation_cw"]["type"], "STRING")
        self.assertEqual(gemini["properties"]["rotation_cw"]["enum"], ["0", "90", "180", "270"])

    def test_pipeline_config_honors_orientation_env_vars(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            default_cfg = PipelineConfig()
        self.assertTrue(default_cfg.orientation_enabled)
        self.assertEqual(default_cfg.orientation_mode, "on_demand")
        self.assertEqual(default_cfg.orientation_provider, "openrouter")
        self.assertEqual(default_cfg.orientation_model, "typesafe/jev-1.13")
        self.assertAlmostEqual(default_cfg.orientation_confidence_threshold, 0.80)
        self.assertTrue(default_cfg.orientation_fallback_to_cropper)

        with mock.patch.dict(
            os.environ,
            {
                "OCR_ORIENTATION_ENABLED": "false",
                "OCR_ORIENTATION_MODE": "always",
                "OCR_ORIENTATION_PROVIDER": "cropper",
                "OCR_ORIENTATION_MODEL": "typesafe/jev-1.14",
                "OCR_ORIENTATION_CONFIDENCE_THRESHOLD": "0.90",
            },
            clear=True,
        ):
            env_cfg = PipelineConfig()
        self.assertFalse(env_cfg.orientation_enabled)
        self.assertEqual(env_cfg.orientation_mode, "always")
        self.assertEqual(env_cfg.orientation_provider, "cropper")
        self.assertEqual(env_cfg.orientation_model, "typesafe/jev-1.14")
        self.assertAlmostEqual(env_cfg.orientation_confidence_threshold, 0.90)

        with self.assertRaises(ValueError):
            PipelineConfig(orientation_mode="invalid")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            PipelineConfig(orientation_confidence_threshold=1.5)


class OrientationDetectorClientTest(unittest.TestCase):
    def _write_sample(self, directory: Path, width: int, height: int) -> Path:
        path = directory / "sample.jpg"
        Image.new("RGB", (width, height), (240, 240, 240)).save(path, format="JPEG")
        return path

    def test_jev_high_confidence_succeeds_without_calling_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = self._write_sample(tmp_path, width=1200, height=800)
            cfg = PipelineConfig(openrouter_api_key="or-key")
            fallback = _FakeProvider(response={"rotation_cw": "270"})

            jev_payload = {
                "answers": {
                    "rotation_cw": {
                        "type": "choice",
                        "choice": "90",
                        "probabilities": {"0": 0.01, "90": 0.96, "180": 0.01, "270": 0.02},
                        "confidence": 0.95,
                    }
                },
                "usage": {"prompt_tokens": 120, "completion_tokens": 0, "total_tokens": 120},
            }

            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ) as post_mock:
                decision = detect_orientation(
                    img,
                    config=cfg,
                    fallback_provider=fallback,
                    thumbnail_dir=tmp_path,
                )

            self.assertEqual(decision.rotation_cw, 90)
            self.assertEqual(decision.source, "jev")
            self.assertAlmostEqual(decision.confidence or 0.0, 0.95)
            self.assertEqual(decision.usage.total_tokens, 120)
            self.assertIsNone(decision.fallback_reason)
            self.assertEqual(len(fallback.calls), 0)
            post_mock.assert_called_once()
            # Ensure temporary thumbnail was deleted
            self.assertEqual(list(tmp_path.glob(".*-orient-thumb-*.jpg")), [])

    def test_jev_low_confidence_escalates_to_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = self._write_sample(tmp_path, width=1200, height=800)
            cfg = PipelineConfig(openrouter_api_key="or-key", orientation_confidence_threshold=0.80)
            fallback = _FakeProvider(
                response={"rotation_cw": "270"},
                usage=TokenUsage(prompt_tokens=60, completion_tokens=5, total_tokens=65),
            )

            jev_payload = {
                "answers": {
                    "rotation_cw": {
                        "choice": "90",
                        "confidence": 0.55,
                        "probabilities": {"0": 0.1, "90": 0.55, "180": 0.1, "270": 0.25},
                    }
                },
                "usage": {"prompt_tokens": 100, "completion_tokens": 0, "total_tokens": 100},
            }

            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ):
                decision = detect_orientation(img, config=cfg, fallback_provider=fallback)

            self.assertEqual(decision.rotation_cw, 270)
            self.assertEqual(decision.source, "llm_fallback")
            self.assertEqual(decision.usage.total_tokens, 165)
            self.assertIn("low_confidence", decision.fallback_reason or "")
            self.assertEqual(len(fallback.calls), 1)

    def test_jev_http_500_and_timeout_escalate_cleanly_to_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = self._write_sample(tmp_path, width=1200, height=800)
            cfg = PipelineConfig(openrouter_api_key="or-key")

            # HTTP 500
            fallback_500 = _FakeProvider(response={"rotation_cw": 90})
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response({"error": "upstream"}, status_code=500),
            ):
                d_500 = detect_orientation(img, config=cfg, fallback_provider=fallback_500)
            self.assertEqual(d_500.rotation_cw, 90)
            self.assertEqual(d_500.source, "llm_fallback")
            self.assertEqual(d_500.fallback_reason, "jev_http_500")

            # Timeout
            fallback_to = _FakeProvider(response={"rotation_cw": "270"})
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                side_effect=requests.exceptions.Timeout("timed out"),
            ):
                d_to = detect_orientation(img, config=cfg, fallback_provider=fallback_to)
            self.assertEqual(d_to.rotation_cw, 270)
            self.assertEqual(d_to.source, "llm_fallback")
            self.assertEqual(d_to.fallback_reason, "jev_timeout")

    def test_geometric_inconsistency_on_landscape_triggers_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = self._write_sample(tmp_path, width=1400, height=900)
            cfg = PipelineConfig(openrouter_api_key="or-key")
            fallback = _FakeProvider(response={"rotation_cw": "90"})

            jev_payload = {
                "answers": {
                    "rotation_cw": {
                        "choice": "0",
                        "confidence": 0.99,
                    }
                },
                "usage": {"prompt_tokens": 80, "completion_tokens": 0, "total_tokens": 80},
            }

            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ):
                decision = detect_orientation(img, config=cfg, fallback_provider=fallback)

            self.assertEqual(decision.rotation_cw, 90)
            self.assertEqual(decision.source, "llm_fallback")
            self.assertIn("geometric_inconsistency", decision.fallback_reason or "")
            self.assertEqual(len(fallback.calls), 1)

    def test_jev_derives_confidence_from_probabilities_and_cropper_provider_skips_jev(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = self._write_sample(tmp_path, width=1200, height=800)

            # Probabilities-only Jev response -> confidence = (0.94 - 0.25) / 0.75 = 0.92
            cfg_jev = PipelineConfig(openrouter_api_key="or-key")
            jev_payload = {
                "answers": {
                    "rotation_cw": {
                        "choice": "270",
                        "probabilities": {"0": 0.02, "90": 0.02, "180": 0.02, "270": 0.94},
                    }
                },
                "usage": {"prompt_tokens": 50, "completion_tokens": None, "total_tokens": 50},
            }
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ):
                d_prob = detect_orientation(img, config=cfg_jev, fallback_provider=_FakeProvider())
            self.assertEqual(d_prob.rotation_cw, 270)
            self.assertEqual(d_prob.source, "jev")
            self.assertAlmostEqual(d_prob.confidence or 0.0, (0.94 - 0.25) / 0.75, places=4)

            # orientation_provider="cropper" bypasses Jev completely
            cfg_cropper = PipelineConfig(openrouter_api_key="or-key", orientation_provider="cropper")
            fallback = _FakeProvider(response={"rotation_cw": "90"})
            with mock.patch("ocr_engine_core.orientation.requests.post") as post_mock:
                d_crop = detect_orientation(img, config=cfg_cropper, fallback_provider=fallback)
            post_mock.assert_not_called()
            self.assertEqual(d_crop.rotation_cw, 90)
            self.assertEqual(d_crop.source, "llm_fallback")
            self.assertEqual(d_crop.fallback_reason, "orientation_provider:cropper")


class ToolboxOrientationIntegrationTest(unittest.TestCase):
    def _make_toolbox(self, **config_kwargs) -> OcrToolbox:
        toolbox = OcrToolbox.__new__(OcrToolbox)
        defaults = {
            "cropper_provider": "openrouter",
            "cropper_model": "google/gemini-3-flash-preview",
            "extractor_provider": "openrouter",
            "extractor_model": "google/gemini-4-carbon",
            "openrouter_api_key": "or-key",
        }
        defaults.update(config_kwargs)
        toolbox.config = PipelineConfig(**defaults)
        toolbox.cropper = mock.Mock()
        toolbox.cropper.provider = _FakeProvider()
        toolbox.validation_engine = ValidationEngine(plugins=[])
        return toolbox

    def test_landscape_sheet_triggers_orientation_in_preprocess_and_outputs_portrait(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "sheet_landscape.jpg"
            # Large landscape photo containing a 1.32:1 white sheet
            canvas = np.zeros((1600, 2000, 3), dtype=np.uint8)
            cv2.rectangle(canvas, (220, 220), (1780, 1400), (245, 245, 245), thickness=-1)
            cv2.imwrite(str(src), canvas)

            toolbox = self._make_toolbox()
            context = toolbox.create_context(src, tmp_path / "out", run_id="run_land")

            jev_payload = {
                "answers": {"rotation_cw": {"choice": "90", "confidence": 0.96}},
                "usage": {"prompt_tokens": 110, "completion_tokens": 0, "total_tokens": 110},
            }
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ) as post_mock:
                result = toolbox.preprocess_sheet(context)

            post_mock.assert_called_once()
            self.assertTrue(result.success)
            self.assertFalse(result.data["used_fallback"])
            self.assertTrue(result.data["orientation_checked"])
            self.assertEqual(result.data["applied_rotation_cw"], 90)
            self.assertEqual(result.data["orientation_source"], "jev")
            self.assertIsNotNone(result.usage)
            self.assertEqual(result.usage.total_tokens, 110)

            processed = read_image(Path(result.data["processed_image"]))
            h, w = processed.shape[:2]
            self.assertGreater(h, w)

    def test_upright_portrait_makes_zero_orientation_calls_in_on_demand_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "sheet_portrait.jpg"
            canvas = np.zeros((2000, 1600, 3), dtype=np.uint8)
            cv2.rectangle(canvas, (220, 220), (1400, 1780), (245, 245, 245), thickness=-1)
            cv2.imwrite(str(src), canvas)

            toolbox = self._make_toolbox(orientation_mode="on_demand")
            context = toolbox.create_context(src, tmp_path / "out", run_id="run_port")

            with mock.patch("ocr_engine_core.orientation.requests.post") as post_mock:
                result = toolbox.preprocess_sheet(context)

            post_mock.assert_not_called()
            self.assertEqual(len(toolbox.cropper.provider.calls), 0)
            self.assertFalse(result.data["orientation_checked"])
            self.assertEqual(result.data["applied_rotation_cw"], 0)
            self.assertEqual(result.data["orientation_source"], "none")
            self.assertIsNone(result.usage)

    def test_upside_down_portrait_recovers_in_detect_sections_after_layout_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            # Create an upside-down portrait image with red marker at bottom-right
            upright = _make_marked_upright_rgb(width=80, height=120)
            upside_down = np.rot90(upright, k=2)
            context = self._make_toolbox().create_context(
                tmp_path / "raw.jpg", tmp_path / "out", run_id="run_180"
            )
            context.ensure_dirs()
            processed_path = context.output_dir / "raw-recortada.jpg"
            Image.fromarray(upside_down).save(processed_path, format="JPEG", quality=95)

            toolbox = self._make_toolbox(orientation_mode="on_demand")
            expected_boxes = [PixelBox(name="header", x=0, y=0, width=80, height=20)]
            expected_meta = DetectionMeta(
                detector="openrouter",
                model="google/gemini-3-flash-preview",
                processing_time_ms=15,
                usage={"prompt_tokens": 50, "completion_tokens": 10, "total_tokens": 60},
            )
            toolbox.cropper.detect_and_crop_sections.side_effect = [
                CroppingError(
                    "Layout inválido: header debe estar arriba de team_a",
                    code=ErrorCode.CROP_LAYOUT_INVALID,
                ),
                (expected_boxes, expected_meta),
            ]

            jev_payload = {
                "answers": {"rotation_cw": {"choice": "180", "confidence": 0.94}},
                "usage": {"prompt_tokens": 90, "completion_tokens": 0, "total_tokens": 90},
            }
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ) as post_mock:
                result = toolbox.detect_sections(context, processed_path)

            post_mock.assert_called_once()
            self.assertEqual(toolbox.cropper.detect_and_crop_sections.call_count, 2)
            self.assertTrue(result.success)
            self.assertTrue(result.data["orientation_retry_after_layout_error"])
            self.assertEqual(result.data["applied_rotation_cw"], 180)
            self.assertEqual(result.data["orientation_source"], "jev")
            self.assertEqual(result.warnings[0]["type"], "orientation_retry_after_layout_error")
            # Combined usage: 60 (cropper retry) + 90 (orientation)
            self.assertEqual(result.usage.total_tokens, 150)

            # Verify image was physically rotated 180° (red marker back at top-left)
            with Image.open(processed_path) as rotated_img:
                self.assertTrue(_is_red_rgb(rotated_img.getpixel((10, 10))))

    def test_detect_sections_does_not_mutate_external_input_image_on_retry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            external_input = tmp_path / "user_original.jpg"
            upright = _make_marked_upright_rgb(width=80, height=120)
            Image.fromarray(np.rot90(upright, k=2)).save(external_input, format="JPEG", quality=95)
            original_bytes = external_input.read_bytes()

            toolbox = self._make_toolbox(orientation_mode="on_demand")
            context = toolbox.create_context(external_input, tmp_path / "out", run_id="run_safe")
            expected_boxes = [PixelBox(name="header", x=0, y=0, width=80, height=20)]
            expected_meta = DetectionMeta(
                detector="openrouter",
                model="google/gemini-3-flash-preview",
                processing_time_ms=10,
                usage={"prompt_tokens": 20, "completion_tokens": 5, "total_tokens": 25},
            )
            toolbox.cropper.detect_and_crop_sections.side_effect = [
                CroppingError("Layout inválido", code=ErrorCode.CROP_LAYOUT_INVALID),
                (expected_boxes, expected_meta),
            ]
            jev_payload = {
                "answers": {"rotation_cw": {"choice": "180", "confidence": 0.92}},
                "usage": {"prompt_tokens": 40, "completion_tokens": 0, "total_tokens": 40},
            }

            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ):
                result = toolbox.detect_sections(context, external_input)

            self.assertTrue(result.success)
            # Original external image must remain untouched byte-for-byte
            self.assertEqual(external_input.read_bytes(), original_bytes)
            oriented_copy = context.output_dir / "user_original-oriented.jpg"
            self.assertTrue(oriented_copy.exists())
            with Image.open(oriented_copy) as img:
                self.assertTrue(_is_red_rgb(img.getpixel((10, 10))))

    def test_detect_sections_skips_retry_if_orientation_already_checked_in_preprocess(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = tmp_path / "sheet.jpg"
            Image.new("RGB", (80, 120), (240, 240, 240)).save(img, format="JPEG")

            toolbox = self._make_toolbox(orientation_mode="on_demand")
            context = toolbox.create_context(img, tmp_path / "out", run_id="run_once")
            tracer = RunTracer(context)
            with tracer.step("preprocess_sheet") as pre_step:
                pre_step.complete(output={"orientation_checked": True})

            toolbox.cropper.detect_and_crop_sections.side_effect = CroppingError(
                "Layout inválido", code=ErrorCode.CROP_LAYOUT_INVALID
            )

            with mock.patch("ocr_engine_core.orientation.requests.post") as post_mock:
                with self.assertRaises(CroppingError):
                    toolbox.detect_sections(context, img, tracer=tracer)

            post_mock.assert_not_called()
            self.assertEqual(toolbox.cropper.detect_and_crop_sections.call_count, 1)

    def test_detect_sections_propagates_when_angle_zero_or_retry_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = tmp_path / "sheet.jpg"
            Image.new("RGB", (80, 120), (240, 240, 240)).save(img, format="JPEG")

            # Case 1: orientation returns 0 -> propagate without second detect call
            toolbox_zero = self._make_toolbox(orientation_mode="on_demand")
            context_zero = toolbox_zero.create_context(img, tmp_path / "out_zero", run_id="run_z")
            toolbox_zero.cropper.detect_and_crop_sections.side_effect = CroppingError(
                "Layout inválido", code=ErrorCode.CROP_LAYOUT_INVALID
            )
            jev_zero = {"answers": {"rotation_cw": {"choice": "0", "confidence": 0.95}}}
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_zero),
            ):
                with self.assertRaises(CroppingError):
                    toolbox_zero.detect_sections(context_zero, img)
            self.assertEqual(toolbox_zero.cropper.detect_and_crop_sections.call_count, 1)

            # Case 2: orientation returns 180, second attempt also fails -> no infinite loop
            toolbox_fail = self._make_toolbox(orientation_mode="on_demand")
            context_fail = toolbox_fail.create_context(img, tmp_path / "out_fail", run_id="run_f")
            toolbox_fail.cropper.detect_and_crop_sections.side_effect = CroppingError(
                "Layout inválido", code=ErrorCode.CROP_LAYOUT_INVALID
            )
            jev_180 = {"answers": {"rotation_cw": {"choice": "180", "confidence": 0.95}}}
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_180),
            ):
                with self.assertRaises(CroppingError):
                    toolbox_fail.detect_sections(context_fail, img)
            self.assertEqual(toolbox_fail.cropper.detect_and_crop_sections.call_count, 2)

    def test_orientation_mode_always_and_disabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            portrait_src = tmp_path / "portrait.jpg"
            Image.new("RGB", (300, 500), (128, 128, 128)).save(portrait_src, format="JPEG")

            # mode="always" runs orientation even on portrait images
            tb_always = self._make_toolbox(orientation_mode="always")
            ctx_always = tb_always.create_context(portrait_src, tmp_path / "out_always", run_id="run_a")
            jev_0 = {"answers": {"rotation_cw": {"choice": "0", "confidence": 0.98}}}
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_0),
            ) as post_always:
                res_always = tb_always.preprocess_sheet(ctx_always)
            post_always.assert_called_once()
            self.assertTrue(res_always.data["orientation_checked"])
            self.assertEqual(res_always.data["orientation_source"], "jev")

            # orientation_enabled=False skips orientation even on landscape images
            landscape_src = tmp_path / "landscape.jpg"
            Image.new("RGB", (500, 300), (128, 128, 128)).save(landscape_src, format="JPEG")
            tb_off = self._make_toolbox(orientation_enabled=False)
            ctx_off = tb_off.create_context(landscape_src, tmp_path / "out_off", run_id="run_off")
            with mock.patch("ocr_engine_core.orientation.requests.post") as post_off:
                res_off = tb_off.preprocess_sheet(ctx_off)
            post_off.assert_not_called()
            self.assertFalse(res_off.data["orientation_checked"])
            self.assertEqual(res_off.data["applied_rotation_cw"], 0)

    def test_preprocess_fallback_returns_exif_normalized_and_rotates_landscape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "flat_landscape_exif.jpg"
            # Uniform gray image -> no 4-point sheet contour -> forces preprocess fallback.
            # Store 300x500 with EXIF Orientation=6 (90° CW) -> after EXIF transpose becomes 500x300 (landscape!).
            raw = Image.new("RGB", (300, 500), (128, 128, 128))
            exif = raw.getexif()
            exif[_EXIF_ORIENTATION_TAG] = 6
            raw.save(src, format="JPEG", quality=95, exif=exif)

            toolbox = self._make_toolbox()
            context = toolbox.create_context(src, tmp_path / "out", run_id="run_fb_land")

            jev_payload = {
                "answers": {"rotation_cw": {"choice": "270", "confidence": 0.91}},
                "usage": {"prompt_tokens": 75, "completion_tokens": 0, "total_tokens": 75},
            }
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(jev_payload),
            ) as post_mock:
                result = toolbox.preprocess_sheet(context)

            post_mock.assert_called_once()
            self.assertTrue(result.data["used_fallback"])
            self.assertTrue(result.data["exif_transposed"])
            self.assertTrue(result.data["orientation_checked"])
            self.assertEqual(result.data["applied_rotation_cw"], 270)

            processed_path = Path(result.data["processed_image"])
            self.assertNotEqual(processed_path.resolve(), src.resolve())
            self.assertTrue(processed_path.exists())
            with Image.open(processed_path) as out_img:
                # EXIF-stripped and rotated from 500x300 to portrait 300x500
                self.assertEqual(out_img.size, (300, 500))
                self.assertIn(out_img.getexif().get(_EXIF_ORIENTATION_TAG), (None, 1))

    def test_run_full_pipeline_includes_preprocess_orientation_tokens_in_total_usage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            img = tmp_path / "sheet.jpg"
            img.write_bytes(b"img")

            toolbox = self._make_toolbox()

            def _ok(step: str, data: dict, usage: TokenUsage | None = None) -> ToolResult:
                return ToolResult(
                    success=True,
                    run_id="run_tok",
                    step=step,
                    status="completed",
                    data=data,
                    usage=ProviderUsage.from_usage(usage) if usage else None,
                )

            toolbox.preprocess_sheet = MethodType(
                lambda self, context, tracer=None: _ok(
                    "preprocess_sheet",
                    {"processed_image": context.input_path, "used_fallback": False},
                    TokenUsage(prompt_tokens=100, completion_tokens=0, total_tokens=100),
                ),
                toolbox,
            )
            toolbox.detect_sections = MethodType(
                lambda self, context, image_path, tracer=None: _ok(
                    "detect_sections",
                    {"pixel_boxes": [], "sections": [], "meta": {}},
                    TokenUsage(prompt_tokens=20, completion_tokens=5, total_tokens=25),
                ),
                toolbox,
            )
            toolbox.crop_team_fouls = MethodType(
                lambda self, context, tracer=None: _ok(
                    "crop_team_fouls",
                    {"pixel_boxes": [], "sections": [], "meta": {}},
                    TokenUsage(prompt_tokens=10, completion_tokens=5, total_tokens=15),
                ),
                toolbox,
            )
            toolbox.enhance_sections = MethodType(
                lambda self, context, tracer=None: _ok("enhance_sections", {"enhanced": []}),
                toolbox,
            )
            toolbox.extract_sections = MethodType(
                lambda self, context, tracer=None: _ok(
                    "extract_sections",
                    {"extracted": {"header": {}}, "sections": ["header"]},
                    TokenUsage(prompt_tokens=50, completion_tokens=10, total_tokens=60),
                ),
                toolbox,
            )
            toolbox.build_final_output = MethodType(
                lambda self, context, extracted, *, processing_time_ms, token_usage, tracer=None: _ok(
                    "build_final_output",
                    {"result": {"meta": {"total_tokens": token_usage.total_tokens}}},
                ),
                toolbox,
            )
            toolbox.validate_result = MethodType(
                lambda self, context, result, tracer=None: _ok(
                    "validate_result",
                    {"result": {**result, "match_status": "success", "validation_warnings": []}},
                ),
                toolbox,
            )

            res = toolbox.run_full_pipeline(img, runs_dir=tmp_path / "runs", run_id="run_tok", use_run_layout=True)
            self.assertEqual(res.data["total_usage"].total_tokens, 200)
            self.assertEqual(res.data["result"]["meta"]["total_tokens"], 200)


class GeminiDecisionOrientationTest(unittest.TestCase):
    def _write_sample(self, tmp_path: Path, width: int = 1200, height: int = 800) -> Path:
        path = tmp_path / "sheet.jpg"
        canvas = np.full((height, width, 3), 240, dtype=np.uint8)
        cv2.imwrite(str(path), canvas)
        return path

    def test_gemini_orientation_env_and_fallback_config(self) -> None:
        with mock.patch.dict(
            os.environ,
            {
                "OCR_ORIENTATION_PROVIDER": "google",
                "OCR_FALLBACK_PROVIDER": "openrouter",
            },
            clear=True,
        ):
            cfg = PipelineConfig(gemini_api_key="gem-key", openrouter_api_key="or-key")
        self.assertEqual(cfg.orientation_provider, "gemini")
        self.assertEqual(cfg.orientation_model, "gemini-decision-1")
        self.assertEqual(cfg.orientation_fallback_provider, "openrouter")
        self.assertEqual(cfg.orientation_fallback_model, "typesafe/jev-1.13")

        with mock.patch.dict(
            os.environ,
            {
                "OCR_ORIENTATION_PROVIDER": "gemini",
                "OCR_FALLBACK_PROVIDER": "openrouter",
                "OCR_ORIENTATION_FALLBACK_PROVIDER": "none",
            },
            clear=True,
        ):
            cfg_disabled = PipelineConfig(gemini_api_key="gem-key", openrouter_api_key="or-key")
        self.assertIsNone(cfg_disabled.orientation_fallback_provider)
        self.assertIsNone(cfg_disabled.get_orientation_fallback())

    def test_gemini_decision_primary_succeeds_and_maps_usage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = self._write_sample(Path(tmp), width=1200, height=800)
            cfg = PipelineConfig(
                gemini_api_key="gem-key",
                openrouter_api_key="or-key",
                orientation_provider="gemini",
                orientation_fallback_provider="openrouter",
            )
            payload = {
                "answers": {
                    "rotation_cw": {
                        "choice": "90",
                        "confidence": 0.91,
                        "probabilities": {"0": 0.01, "90": 0.91, "180": 0.02, "270": 0.06},
                    }
                },
                "usage": {
                    "total_input_tokens": 1230,
                    "total_output_tokens": 0,
                    "total_tokens": 1230,
                },
            }
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response(payload),
            ) as post_mock:
                decision = detect_orientation(img, config=cfg, fallback_provider=_FakeProvider())

            post_mock.assert_called_once()
            call_args, call_kwargs = post_mock.call_args
            self.assertEqual(
                call_args[0],
                "https://generativelanguage.googleapis.com/v1beta/decisions",
            )
            self.assertEqual(call_kwargs["headers"]["x-goog-api-key"], "gem-key")
            sent_input = call_kwargs["json"]["input"]
            self.assertEqual(sent_input[1]["type"], "image")
            self.assertIn("mime_type", sent_input[1])
            self.assertIn("data", sent_input[1])
            self.assertEqual(decision.rotation_cw, 90)
            self.assertEqual(decision.source, "gemini_decision")
            self.assertEqual(decision.provider, "gemini")
            self.assertEqual(decision.model, "gemini-decision-1")
            self.assertEqual(decision.usage.prompt_tokens, 1230)
            self.assertEqual(decision.usage.total_tokens, 1230)
            self.assertEqual(decision.warnings, [])

    def test_gemini_decision_cascades_to_openrouter_jev_and_tracks_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = self._write_sample(Path(tmp), width=1200, height=800)
            cfg = PipelineConfig(
                gemini_api_key="gem-key",
                openrouter_api_key="or-key",
                orientation_provider="gemini",
                orientation_fallback_provider="openrouter",
            )
            jev_payload = {
                "answers": {"rotation_cw": {"choice": "270", "confidence": 0.95}},
                "usage": {"prompt_tokens": 150, "completion_tokens": 0, "total_tokens": 150},
            }
            responses = [
                _mock_jev_http_response({"error": "unavailable"}, status_code=503),
                _mock_jev_http_response(jev_payload, status_code=200),
            ]
            fallback = _FakeProvider(response={"rotation_cw": "90"})
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                side_effect=responses,
            ) as post_mock:
                decision = detect_orientation(img, config=cfg, fallback_provider=fallback)

            self.assertEqual(post_mock.call_count, 2)
            self.assertEqual(len(fallback.calls), 0)
            self.assertEqual(decision.rotation_cw, 270)
            self.assertEqual(decision.source, "jev")
            self.assertEqual(decision.provider, "openrouter")
            self.assertEqual(decision.model, "typesafe/jev-1.13")
            self.assertEqual(decision.fallback_reason, "gemini_decision_http_503")
            self.assertEqual(decision.usage.total_tokens, 150)
            self.assertEqual(len(decision.warnings), 1)
            self.assertEqual(decision.warnings[0]["type"], "provider_fallback")
            self.assertEqual(decision.warnings[0]["primary_provider"], "gemini")
            self.assertEqual(decision.warnings[0]["fallback_provider"], "openrouter")

    def test_gemini_and_jev_failures_cascade_to_cropper_llm_fallback_chain(self) -> None:
        from ocr_engine_core.exceptions import ProviderRateLimitError

        class _FailingCropperProvider(_FakeProvider):
            name = "gemini"

            def structured_completion(self, image_path, prompt, schema=None, max_tokens=4000):
                raise ProviderRateLimitError("429 quota exceeded", provider="gemini")

        with tempfile.TemporaryDirectory() as tmp:
            img = self._write_sample(Path(tmp), width=1200, height=800)
            cfg = PipelineConfig(
                gemini_api_key="gem-key",
                openrouter_api_key="or-key",
                orientation_provider="gemini",
                orientation_fallback_provider="openrouter",
            )
            responses = [
                _mock_jev_http_response({"error": "down"}, status_code=503),
                _mock_jev_http_response({"error": "no credits"}, status_code=402),
            ]
            cropper_primary = _FailingCropperProvider(model_name="gemini-3-flash-preview")
            cropper_fallback = _FakeProvider(
                response={"rotation_cw": "90"},
                usage=TokenUsage(prompt_tokens=60, completion_tokens=10, total_tokens=70),
                model_name="google/gemini-3-flash-preview",
            )
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                side_effect=responses,
            ) as post_mock:
                decision = detect_orientation(
                    img,
                    config=cfg,
                    fallback_provider=cropper_primary,
                    fallback_llm_provider=cropper_fallback,
                )

            self.assertEqual(post_mock.call_count, 2)
            self.assertEqual(len(cropper_fallback.calls), 1)
            self.assertEqual(decision.rotation_cw, 90)
            self.assertEqual(decision.source, "llm_fallback")
            self.assertEqual(decision.provider, "openrouter")
            self.assertEqual(decision.model, "google/gemini-3-flash-preview")
            self.assertEqual(decision.fallback_reason, "gemini_decision_http_503;fallback_jev_http_402")
            self.assertEqual(decision.usage.total_tokens, 70)
            self.assertEqual(len(decision.warnings), 2)

    def test_missing_openrouter_key_skips_decision_fallback_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            img = self._write_sample(Path(tmp), width=1200, height=800)
            cfg = PipelineConfig(
                gemini_api_key="gem-key",
                openrouter_api_key="",
                orientation_provider="gemini",
                orientation_fallback_provider="openrouter",
            )
            cropper_primary = _FakeProvider(
                response={"rotation_cw": "270"},
                usage=TokenUsage(prompt_tokens=50, completion_tokens=5, total_tokens=55),
            )
            with mock.patch(
                "ocr_engine_core.orientation.requests.post",
                return_value=_mock_jev_http_response({"error": "timeout"}, status_code=504),
            ) as post_mock:
                decision = detect_orientation(img, config=cfg, fallback_provider=cropper_primary)

            post_mock.assert_called_once()
            self.assertEqual(decision.rotation_cw, 270)
            self.assertEqual(decision.source, "llm_fallback")
            self.assertIn(
                "orientation_fallback_skipped:missing_openrouter_api_key",
                decision.fallback_reason or "",
            )


if __name__ == "__main__":
    unittest.main()
