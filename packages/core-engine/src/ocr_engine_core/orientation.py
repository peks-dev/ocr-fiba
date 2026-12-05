"""
Orientation detection and deterministic correction for FIBA scoresheets.

Primary classifier: Google Gemini Decisions API (``gemini-decision-1``) or
TypeSafe Jev via OpenRouter Decisions API on a compact thumbnail, with
cross-provider decision fallback and final cropper ``ModelProvider`` vision
LLM fallback.

Physical image rotation is always performed deterministically in Python/OpenCV.
"""

from __future__ import annotations

import math
import re
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import requests

from ocr_engine_core.config.pipeline_config import PipelineConfig
from ocr_engine_core.prompts.orientation import ORIENTATION_PROMPT
from ocr_engine_core.providers import (
    FallbackWarning,
    create_provider,
    run_with_provider_fallback,
)
from ocr_engine_core.providers.base import ModelProvider, TokenUsage
from ocr_engine_core.providers.gemini import GeminiProvider
from ocr_engine_core.resources.schemas import load_schema
from ocr_engine_core.types import OrientationAngle, OrientationProvider, OrientationSource
from ocr_engine_core.utils.image_utils import (
    create_orientation_thumbnail,
    encode_file,
    guess_mime_type,
    read_image,
    rotate_image_cw,
)

OPENROUTER_DECISIONS_ENDPOINT = "https://openrouter.ai/api/alpha/decisions"
GEMINI_DECISIONS_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/decisions"
OPENROUTER_REFERER = "https://github.com/peks-dev/ocr-fiba"
OPENROUTER_TITLE = "ocr-fiba"
DEFAULT_JEV_TIMEOUT_SECONDS = 15
DEFAULT_THUMBNAIL_MAX_SIDE = 768

_VALID_ROTATION_VALUES = frozenset({0, 90, 180, 270})
_RAW_ROTATION_RE = re.compile(r"\b(0|90|180|270)\b")

_ORIENTATION_STATE_TEXT = (
    "FIBA basketball official scoresheet image. Determine the clockwise "
    "rotation needed so the document is upright in portrait orientation "
    "with the FIBA header at the top and the footer at the bottom."
)
_ORIENTATION_INSTRUCTIONS = (
    "How many degrees clockwise must this FIBA scoresheet image be rotated "
    "so it is upright in portrait orientation (header at the top, team "
    "tables on the left, progressive score on the right, footer at the bottom)?"
)
_ORIENTATION_CRITERIA = {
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
}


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
    provider: str | None = None
    warnings: list[dict[str, Any]] = field(default_factory=list)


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


def _parse_decision_usage(raw: Any) -> TokenUsage:
    """Normalize Decisions API token usage (OpenRouter or Google Gemini formats)."""
    if not isinstance(raw, dict):
        return TokenUsage()
    prompt_raw = (
        raw.get("prompt_tokens")
        if raw.get("prompt_tokens") is not None
        else raw.get("total_input_tokens")
    )
    completion_raw = (
        raw.get("completion_tokens")
        if raw.get("completion_tokens") is not None
        else raw.get("total_output_tokens")
    )
    prompt = int(prompt_raw or 0)
    completion = int(completion_raw or 0)
    total_raw = raw.get("total_tokens")
    total = int(total_raw if total_raw is not None else (prompt + completion))
    return TokenUsage(prompt_tokens=prompt, completion_tokens=completion, total_tokens=total)


def _orientation_questions() -> dict[str, Any]:
    return {
        "rotation_cw": {
            "type": "choice",
            "instructions": _ORIENTATION_INSTRUCTIONS,
            "criteria": _ORIENTATION_CRITERIA,
        }
    }


def _build_jev_payload(thumbnail_path: Path, model: str) -> dict[str, Any]:
    """Build the OpenRouter Decisions API payload for 4-way orientation classification."""
    mime_type = guess_mime_type(thumbnail_path)
    encoded = encode_file(thumbnail_path)
    return {
        "model": model,
        "state": [
            _ORIENTATION_STATE_TEXT,
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{mime_type};base64,{encoded}",
                },
            },
        ],
        "questions": _orientation_questions(),
    }


def _build_gemini_decision_payload(thumbnail_path: Path, model: str) -> dict[str, Any]:
    """Build the Google Gemini Decisions API payload for 4-way orientation classification."""
    mime_type = guess_mime_type(thumbnail_path)
    encoded = encode_file(thumbnail_path)
    return {
        "model": model,
        "input": [
            {"type": "text", "text": _ORIENTATION_STATE_TEXT},
            {"type": "image", "mime_type": mime_type, "data": encoded},
        ],
        "questions": _orientation_questions(),
    }


def _post_decision_request(
    endpoint: str,
    *,
    headers: dict[str, str],
    payload: dict[str, Any],
    timeout: int,
    tag: str,
    source: OrientationSource,
    provider: str,
    model: str,
) -> OrientationDecision:
    """Send a Decisions API POST request and parse ``answers.rotation_cw``."""
    try:
        response = requests.post(
            endpoint,
            headers=headers,
            json=payload,
            timeout=timeout,
        )
    except requests.exceptions.Timeout as exc:
        raise _JevDecisionError(f"{tag}_timeout") from exc
    except requests.RequestException as exc:
        raise _JevDecisionError(f"{tag}_request_error:{exc.__class__.__name__}") from exc

    if response.status_code >= 400:
        raise _JevDecisionError(f"{tag}_http_{response.status_code}")

    try:
        body = response.json()
    except ValueError as exc:
        raise _JevDecisionError(f"{tag}_invalid_json") from exc

    if not isinstance(body, dict):
        raise _JevDecisionError(f"{tag}_invalid_payload")

    answers = body.get("answers")
    if not isinstance(answers, dict):
        raise _JevDecisionError(f"{tag}_missing_answers")

    answer = answers.get("rotation_cw")
    if not isinstance(answer, dict):
        raise _JevDecisionError(f"{tag}_missing_rotation_answer")

    rotation_cw = _parse_rotation_angle(answer.get("choice"))
    if rotation_cw is None:
        raise _JevDecisionError(f"{tag}_invalid_choice")

    probabilities = _parse_probabilities(answer.get("probabilities"))
    confidence = _parse_confidence(answer.get("confidence"), probabilities)
    usage = _parse_decision_usage(body.get("usage"))

    return OrientationDecision(
        rotation_cw=rotation_cw,
        confidence=confidence,
        source=source,
        provider=provider,
        model=model,
        usage=usage,
        raw_probabilities=probabilities,
    )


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
    return _post_decision_request(
        OPENROUTER_DECISIONS_ENDPOINT,
        headers=headers,
        payload=payload,
        timeout=timeout,
        tag="jev",
        source="jev",
        provider="openrouter",
        model=model,
    )


def _call_gemini_decisions(
    thumbnail_path: Path,
    *,
    api_key: str,
    model: str,
    timeout: int = DEFAULT_JEV_TIMEOUT_SECONDS,
) -> OrientationDecision:
    """Query Google Gemini's Decisions API (e.g. ``gemini-decision-1``)."""
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = _build_gemini_decision_payload(thumbnail_path, model)
    return _post_decision_request(
        GEMINI_DECISIONS_ENDPOINT,
        headers=headers,
        payload=payload,
        timeout=timeout,
        tag="gemini_decision",
        source="gemini_decision",
        provider="gemini",
        model=model,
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


def _evaluate_decision(
    decision: OrientationDecision,
    *,
    is_landscape: bool,
    threshold: float,
) -> str | None:
    """Return a fallback reason if ``decision`` fails geometry or confidence checks."""
    if is_landscape and decision.rotation_cw in (0, 180):
        return f"geometric_inconsistency:landscape_got_{decision.rotation_cw}"
    if decision.confidence is not None and decision.confidence < threshold:
        return f"low_confidence:{decision.confidence:.3f}<{threshold:.2f}"
    return None


def _run_decision_provider(
    provider: OrientationProvider,
    model: str,
    thumbnail_path: Path,
    *,
    config: PipelineConfig,
    timeout: int,
) -> tuple[OrientationDecision | None, str | None]:
    """Run one Decisions API backend and return ``(decision, skip_reason)``."""
    if provider == "openrouter":
        if not config.openrouter_api_key:
            return None, "missing_openrouter_api_key"
        return (
            _call_jev_decisions(
                thumbnail_path,
                api_key=config.openrouter_api_key,
                model=model,
                timeout=timeout,
            ),
            None,
        )
    if provider == "gemini":
        if not config.gemini_api_key:
            return None, "missing_gemini_api_key"
        return (
            _call_gemini_decisions(
                thumbnail_path,
                api_key=config.gemini_api_key,
                model=model,
                timeout=timeout,
            ),
            None,
        )
    return None, f"orientation_provider:{provider}"


def detect_orientation(
    image_path: Path,
    *,
    config: PipelineConfig,
    fallback_provider: ModelProvider | None = None,
    fallback_llm_provider: ModelProvider | None = None,
    thumbnail_dir: Path | None = None,
    is_landscape: bool | None = None,
    timeout: int = DEFAULT_JEV_TIMEOUT_SECONDS,
) -> OrientationDecision:
    """Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright.

    Tries the configured Decisions API primary (Gemini ``gemini-decision-1`` or
    OpenRouter Jev), cascades to an optional secondary Decisions backend, and
    finally escalates to ``fallback_provider.structured_completion`` (with its
    own optional ``fallback_llm_provider``) on errors, low confidence, or
    geometric inconsistency.
    """
    if is_landscape is None:
        image = read_image(image_path)
        height, width = image.shape[:2]
        is_landscape = width > height

    thumb_parent = thumbnail_dir if thumbnail_dir is not None else image_path.parent
    thumbnail_path = thumb_parent / f".{image_path.stem}-orient-thumb-{uuid.uuid4().hex[:8]}.jpg"

    total_usage = TokenUsage()
    last_decision: OrientationDecision | None = None
    fallback_reason: str | None = None
    warnings: list[dict[str, Any]] = []

    try:
        create_orientation_thumbnail(
            image_path,
            thumbnail_path,
            max_side=DEFAULT_THUMBNAIL_MAX_SIDE,
        )

        if config.orientation_provider not in ("openrouter", "gemini"):
            fallback_reason = f"orientation_provider:{config.orientation_provider}"
        else:
            try:
                primary_decision, skip_reason = _run_decision_provider(
                    config.orientation_provider,
                    config.orientation_model,
                    thumbnail_path,
                    config=config,
                    timeout=timeout,
                )
                if primary_decision is not None:
                    last_decision = primary_decision
                    total_usage.add(primary_decision.usage)
                    fallback_reason = _evaluate_decision(
                        primary_decision,
                        is_landscape=is_landscape,
                        threshold=config.orientation_confidence_threshold,
                    )
                    if fallback_reason is None:
                        return primary_decision
                else:
                    fallback_reason = skip_reason
            except _JevDecisionError as exc:
                fallback_reason = exc.reason

            secondary = config.get_orientation_fallback()
            if secondary is not None and fallback_reason is not None:
                sec_provider, sec_model, sec_key = secondary
                if not sec_key:
                    fallback_reason = (
                        f"{fallback_reason};orientation_fallback_skipped:missing_{sec_provider}_api_key"
                    )
                else:
                    warnings.append(
                        FallbackWarning(
                            phase="orientation",
                            step="preprocess_sheet",
                            primary_provider=config.orientation_provider,
                            primary_model=config.orientation_model,
                            fallback_provider=sec_provider,
                            fallback_model=sec_model,
                            error_code="ORIENTATION_DECISION_FALLBACK",
                            error_message=fallback_reason,
                        ).to_dict()
                    )
                    try:
                        sec_decision, _ = _run_decision_provider(
                            sec_provider,
                            sec_model,
                            thumbnail_path,
                            config=config,
                            timeout=timeout,
                        )
                        if sec_decision is not None:
                            last_decision = sec_decision
                            total_usage.add(sec_decision.usage)
                            sec_issue = _evaluate_decision(
                                sec_decision,
                                is_landscape=is_landscape,
                                threshold=config.orientation_confidence_threshold,
                            )
                            if sec_issue is None:
                                return OrientationDecision(
                                    rotation_cw=sec_decision.rotation_cw,
                                    confidence=sec_decision.confidence,
                                    source=sec_decision.source,
                                    provider=sec_decision.provider,
                                    model=sec_decision.model,
                                    usage=total_usage,
                                    raw_probabilities=sec_decision.raw_probabilities,
                                    fallback_reason=fallback_reason,
                                    warnings=warnings,
                                )
                            fallback_reason = f"{fallback_reason};fallback_{sec_issue}"
                    except _JevDecisionError as sec_exc:
                        fallback_reason = f"{fallback_reason};fallback_{sec_exc.reason}"

        if config.orientation_fallback_to_cropper and fallback_provider is not None:
            try:
                llm_result = run_with_provider_fallback(
                    fallback_provider,
                    fallback_llm_provider,
                    lambda p: _call_llm_fallback(thumbnail_path, p),
                    phase="orientation",
                    step="preprocess_sheet",
                )
                total_usage.add(llm_result.usage)
                if llm_result.warning is not None:
                    warnings.append(llm_result.warning.to_dict())
                return OrientationDecision(
                    rotation_cw=llm_result.value,
                    confidence=None,
                    source="llm_fallback",
                    provider=llm_result.provider,
                    model=llm_result.model,
                    usage=total_usage,
                    raw_probabilities=(
                        last_decision.raw_probabilities if last_decision is not None else None
                    ),
                    fallback_reason=fallback_reason,
                    warnings=warnings,
                )
            except Exception as exc:
                fallback_reason = f"{fallback_reason};fallback_error:{exc.__class__.__name__}"

        return OrientationDecision(
            rotation_cw=0,
            confidence=last_decision.confidence if last_decision is not None else None,
            source="none",
            provider=config.orientation_provider,
            model=config.orientation_model,
            usage=total_usage,
            raw_probabilities=(
                last_decision.raw_probabilities if last_decision is not None else None
            ),
            fallback_reason=fallback_reason,
            warnings=warnings,
        )
    finally:
        thumbnail_path.unlink(missing_ok=True)


def detect_and_fix_orientation(
    image_path: Path,
    *,
    config: PipelineConfig,
    fallback_provider: ModelProvider | None = None,
    fallback_llm_provider: ModelProvider | None = None,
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
        fallback_llm_provider=fallback_llm_provider,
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
