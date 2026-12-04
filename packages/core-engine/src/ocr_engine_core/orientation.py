"""
Orientation detection and deterministic correction for FIBA scoresheets.

Primary classifier: TypeSafe Jev via OpenRouter Decisions API
(``POST https://openrouter.ai/api/alpha/decisions``) on a compact thumbnail.
Automatic fallback: the configured cropper ``ModelProvider.structured_completion``
whenever Jev is unavailable, fails, returns low confidence, or contradicts image
geometry (e.g., returning 0/180 for a landscape sheet).

Physical image rotation is always performed deterministically in Python/OpenCV.
"""

from __future__ import annotations

import math
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import requests

from ocr_engine_core.config.pipeline_config import PipelineConfig
from ocr_engine_core.prompts.orientation import ORIENTATION_PROMPT
from ocr_engine_core.providers import create_provider
from ocr_engine_core.providers.base import ModelProvider, TokenUsage
from ocr_engine_core.providers.gemini import GeminiProvider
from ocr_engine_core.resources.schemas import load_schema
from ocr_engine_core.types import OrientationAngle, OrientationSource
from ocr_engine_core.utils.image_utils import (
    create_orientation_thumbnail,
    encode_file,
    guess_mime_type,
    read_image,
    rotate_image_cw,
)

OPENROUTER_DECISIONS_ENDPOINT = "https://openrouter.ai/api/alpha/decisions"
OPENROUTER_REFERER = "https://github.com/peks-dev/ocr-fiba"
OPENROUTER_TITLE = "ocr-fiba"
DEFAULT_JEV_TIMEOUT_SECONDS = 15
DEFAULT_THUMBNAIL_MAX_SIDE = 768

_VALID_ROTATION_VALUES = frozenset({0, 90, 180, 270})
_RAW_ROTATION_RE = re.compile(r"\b(0|90|180|270)\b")


@dataclass(frozen=True)
class OrientationDecision:
    """Structured outcome of an image orientation classification."""

    rotation_cw: OrientationAngle
    confidence: float | None
    source: OrientationSource
    model: str
    usage: TokenUsage
    raw_probabilities: dict[str, float] | None = None
    fallback_reason: str | None = None


class _JevDecisionError(Exception):
    """Internal recoverable error signaling fallback from Jev to cropper LLM."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def _parse_rotation_angle(value: Any) -> OrientationAngle | None:
    """Parse a clockwise rotation angle (0, 90, 180, or 270) from int or string."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return cast(OrientationAngle, value) if value in _VALID_ROTATION_VALUES else None
    if isinstance(value, str):
        cleaned = value.strip()
        if cleaned in {"0", "90", "180", "270"}:
            return cast(OrientationAngle, int(cleaned))
    return None


def _parse_probabilities(raw: Any) -> dict[str, float] | None:
    """Extract a clean ``{choice: probability}`` map when present."""
    if not isinstance(raw, dict):
        return None
    parsed: dict[str, float] = {}
    for key, val in raw.items():
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            continue
        fval = float(val)
        if math.isfinite(fval):
            parsed[str(key)] = fval
    return parsed or None


def _parse_confidence(raw_confidence: Any, probabilities: dict[str, float] | None) -> float | None:
    """Parse explicit confidence or derive normalized confidence from probabilities."""
    if not isinstance(raw_confidence, bool) and isinstance(raw_confidence, (int, float)):
        value = float(raw_confidence)
        if math.isfinite(value):
            return max(0.0, min(1.0, value))
    if probabilities:
        p_max = max(probabilities.values())
        return max(0.0, min(1.0, (p_max - 0.25) / 0.75))
    return None


def _build_jev_payload(thumbnail_path: Path, model: str) -> dict[str, Any]:
    """Build the OpenRouter Decisions API payload for 4-way orientation classification."""
    mime_type = guess_mime_type(thumbnail_path)
    encoded = encode_file(thumbnail_path)
    return {
        "model": model,
        "state": [
            (
                "FIBA basketball official scoresheet image. Determine the clockwise "
                "rotation needed so the document is upright in portrait orientation "
                "with the FIBA header at the top and the footer at the bottom."
            ),
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{mime_type};base64,{encoded}",
                },
            },
        ],
        "questions": {
            "rotation_cw": {
                "type": "choice",
                "instructions": (
                    "How many degrees clockwise must this FIBA scoresheet image be rotated "
                    "so it is upright in portrait orientation (header at the top, team "
                    "tables on the left, progressive score on the right, footer at the bottom)?"
                ),
                "criteria": {
                    "0": (
                        "Already upright in portrait orientation: header is at the top "
                        "and text reads normally left to right."
                    ),
                    "90": (
                        "Rotated 90 degrees counter-clockwise (landscape): header is on "
                        "the left edge; rotating 90 degrees clockwise makes it upright."
                    ),
                    "180": (
                        "Upside down in portrait orientation: header is at the bottom; "
                        "rotating 180 degrees makes it upright."
                    ),
                    "270": (
                        "Rotated 90 degrees clockwise (landscape): header is on the right "
                        "edge; rotating 270 degrees clockwise (90 counter-clockwise) makes it upright."
                    ),
                },
            }
        },
    }


def _call_jev_decisions(
    thumbnail_path: Path,
    *,
    api_key: str,
    model: str,
    timeout: int = DEFAULT_JEV_TIMEOUT_SECONDS,
) -> OrientationDecision:
    """Query OpenRouter's alpha Decisions API using a Jev decision model."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "HTTP-Referer": OPENROUTER_REFERER,
        "X-OpenRouter-Title": OPENROUTER_TITLE,
    }
    payload = _build_jev_payload(thumbnail_path, model)

    try:
        response = requests.post(
            OPENROUTER_DECISIONS_ENDPOINT,
            headers=headers,
            json=payload,
            timeout=timeout,
        )
    except requests.exceptions.Timeout as exc:
        raise _JevDecisionError("jev_timeout") from exc
    except requests.RequestException as exc:
        raise _JevDecisionError(f"jev_request_error:{exc.__class__.__name__}") from exc

    if response.status_code >= 400:
        raise _JevDecisionError(f"jev_http_{response.status_code}")

    try:
        body = response.json()
    except ValueError as exc:
        raise _JevDecisionError("jev_invalid_json") from exc

    if not isinstance(body, dict):
        raise _JevDecisionError("jev_invalid_payload")

    answers = body.get("answers")
    if not isinstance(answers, dict):
        raise _JevDecisionError("jev_missing_answers")

    answer = answers.get("rotation_cw")
    if not isinstance(answer, dict):
        raise _JevDecisionError("jev_missing_rotation_answer")

    rotation_cw = _parse_rotation_angle(answer.get("choice"))
    if rotation_cw is None:
        raise _JevDecisionError("jev_invalid_choice")

    probabilities = _parse_probabilities(answer.get("probabilities"))
    confidence = _parse_confidence(answer.get("confidence"), probabilities)
    usage = TokenUsage.from_usage(body.get("usage"))

    return OrientationDecision(
        rotation_cw=rotation_cw,
        confidence=confidence,
        source="jev",
        model=model,
        usage=usage,
        raw_probabilities=probabilities,
    )


def _parse_llm_rotation(parsed: dict[str, Any]) -> OrientationAngle:
    """Extract a valid clockwise rotation angle from a structured completion payload."""
    if isinstance(parsed, dict):
        angle = _parse_rotation_angle(parsed.get("rotation_cw"))
        if angle is not None:
            return angle
        raw_text = parsed.get("raw_text")
        if isinstance(raw_text, str):
            match = _RAW_ROTATION_RE.search(raw_text)
            if match:
                angle = _parse_rotation_angle(match.group(1))
                if angle is not None:
                    return angle
    raise ValueError(f"Respuesta inválida del fallback de orientación: {parsed!r}")


def _call_llm_fallback(
    thumbnail_path: Path,
    provider: ModelProvider,
) -> tuple[OrientationAngle, TokenUsage]:
    """Classify orientation via the fallback vision ``ModelProvider``."""
    active_provider = provider
    if isinstance(provider, GeminiProvider) and provider.reasoning is None:
        # Spatial 90/270 orientation fallback needs medium reasoning on Gemini 3/4.
        active_provider = create_provider(
            "gemini",
            provider.model_name,
            provider.api_key,
            reasoning={"effort": "medium"},
        )
    schema = load_schema("orientation", provider=active_provider.name)
    parsed, usage = active_provider.structured_completion(
        thumbnail_path,
        ORIENTATION_PROMPT,
        schema,
        max_tokens=256,
    )
    angle = _parse_llm_rotation(parsed)
    return angle, TokenUsage.from_usage(usage)


def detect_orientation(
    image_path: Path,
    *,
    config: PipelineConfig,
    fallback_provider: ModelProvider | None = None,
    thumbnail_dir: Path | None = None,
    is_landscape: bool | None = None,
    timeout: int = DEFAULT_JEV_TIMEOUT_SECONDS,
) -> OrientationDecision:
    """Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright.

    Tries Jev via OpenRouter Decisions API first when configured, and escalates to
    ``fallback_provider.structured_completion`` on errors, low confidence, or
    geometric inconsistency (e.g., landscape image classified as 0 or 180).
    """
    if is_landscape is None:
        image = read_image(image_path)
        height, width = image.shape[:2]
        is_landscape = width > height

    thumb_parent = thumbnail_dir if thumbnail_dir is not None else image_path.parent
    thumbnail_path = thumb_parent / f".{image_path.stem}-orient-thumb-{uuid.uuid4().hex[:8]}.jpg"

    total_usage = TokenUsage()
    jev_decision: OrientationDecision | None = None
    fallback_reason: str | None = None

    try:
        create_orientation_thumbnail(
            image_path,
            thumbnail_path,
            max_side=DEFAULT_THUMBNAIL_MAX_SIDE,
        )

        if config.orientation_provider != "openrouter":
            fallback_reason = f"orientation_provider:{config.orientation_provider}"
        elif not config.openrouter_api_key:
            fallback_reason = "missing_openrouter_api_key"
        else:
            try:
                jev_decision = _call_jev_decisions(
                    thumbnail_path,
                    api_key=config.openrouter_api_key,
                    model=config.orientation_model,
                    timeout=timeout,
                )
                total_usage.add(jev_decision.usage)

                if is_landscape and jev_decision.rotation_cw in (0, 180):
                    fallback_reason = (
                        f"geometric_inconsistency:landscape_got_{jev_decision.rotation_cw}"
                    )
                elif (
                    jev_decision.confidence is not None
                    and jev_decision.confidence < config.orientation_confidence_threshold
                ):
                    fallback_reason = (
                        f"low_confidence:{jev_decision.confidence:.3f}"
                        f"<{config.orientation_confidence_threshold:.2f}"
                    )
                else:
                    return jev_decision
            except _JevDecisionError as exc:
                fallback_reason = exc.reason

        if config.orientation_fallback_to_cropper and fallback_provider is not None:
            try:
                angle, llm_usage = _call_llm_fallback(thumbnail_path, fallback_provider)
                total_usage.add(llm_usage)
                return OrientationDecision(
                    rotation_cw=angle,
                    confidence=None,
                    source="llm_fallback",
                    model=fallback_provider.model_name,
                    usage=total_usage,
                    raw_probabilities=(
                        jev_decision.raw_probabilities if jev_decision is not None else None
                    ),
                    fallback_reason=fallback_reason,
                )
            except Exception as exc:
                fallback_reason = f"{fallback_reason};fallback_error:{exc.__class__.__name__}"

        return OrientationDecision(
            rotation_cw=0,
            confidence=jev_decision.confidence if jev_decision is not None else None,
            source="none",
            model=config.orientation_model,
            usage=total_usage,
            raw_probabilities=(
                jev_decision.raw_probabilities if jev_decision is not None else None
            ),
            fallback_reason=fallback_reason,
        )
    finally:
        thumbnail_path.unlink(missing_ok=True)


def detect_and_fix_orientation(
    image_path: Path,
    *,
    config: PipelineConfig,
    fallback_provider: ModelProvider | None = None,
    output_path: Path | None = None,
    thumbnail_dir: Path | None = None,
    is_landscape: bool | None = None,
    timeout: int = DEFAULT_JEV_TIMEOUT_SECONDS,
) -> tuple[Path, OrientationDecision]:
    """Detect orientation and deterministically rotate ``image_path`` if needed."""
    decision = detect_orientation(
        image_path,
        config=config,
        fallback_provider=fallback_provider,
        thumbnail_dir=thumbnail_dir,
        is_landscape=is_landscape,
        timeout=timeout,
    )
    rotated_path = rotate_image_cw(
        image_path,
        decision.rotation_cw,
        output_path=output_path,
    )
    return rotated_path, decision
