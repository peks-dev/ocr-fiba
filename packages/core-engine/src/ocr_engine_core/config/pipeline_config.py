"""
Pipeline configuration for model selection per phase.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field
from typing import Any, cast

from ocr_engine_core.providers import ProviderType
from ocr_engine_core.types import OrientationMode, OrientationProvider
from ocr_engine_core.utils.image_utils import resolve_provider_api_key

DEFAULT_CROPPER_PROVIDER: ProviderType = "openrouter"
DEFAULT_CROPPER_MODEL = "google/gemini-3-flash-preview"
DEFAULT_EXTRACTOR_PROVIDER: ProviderType = "openrouter"
DEFAULT_EXTRACTOR_MODEL = "google/gemini-4-carbon"
DEFAULT_EXTRACTOR_REASONING: dict[str, Any] = {"effort": "low", "exclude": True}

DEFAULT_ORIENTATION_ENABLED = True
DEFAULT_ORIENTATION_MODE: OrientationMode = "on_demand"
DEFAULT_ORIENTATION_PROVIDER: OrientationProvider = "openrouter"
DEFAULT_ORIENTATION_MODEL = "typesafe/jev-1.13"
DEFAULT_ORIENTATION_CONFIDENCE_THRESHOLD = 0.80

_REASONING_EFFORTS = frozenset({"max", "xhigh", "high", "medium", "low", "minimal", "none"})
_REASONING_DISABLED_VALUES = frozenset({"off", "false", "disabled"})
_ORIENTATION_MODES = frozenset({"on_demand", "always", "off"})
_ORIENTATION_PROVIDERS = frozenset({"openrouter", "cropper"})
_TRUE_BOOL_VALUES = frozenset({"1", "true", "yes", "on"})
_FALSE_BOOL_VALUES = frozenset({"0", "false", "no", "off"})
_UNSET_REASONING: Any = object()


def default_extractor_reasoning() -> dict[str, Any]:
    """Return a fresh copy of the default extractor reasoning config."""
    return dict(DEFAULT_EXTRACTOR_REASONING)


def parse_reasoning_config(raw: str | None) -> tuple[bool, dict[str, Any] | None]:
    """Parse ``OCR_DEFAULT_EXTRACTOR_REASONING`` into ``(is_set, reasoning_dict)``.

    Accepts a JSON object string (e.g. ``'{"effort":"low","exclude":true}'``),
    a bare OpenRouter effort name (``max``, ``xhigh``, ``high``, ``medium``,
    ``low``, ``minimal``, ``none`` -> ``{"effort": ..., "exclude": True}``),
    or ``off`` / ``false`` / ``disabled`` (maps to ``None``).
    """
    if raw is None or not raw.strip():
        return False, None

    cleaned = raw.strip()
    lowered = cleaned.lower()
    if lowered in _REASONING_DISABLED_VALUES:
        return True, None
    if lowered in _REASONING_EFFORTS:
        return True, {"effort": lowered, "exclude": True}
    if cleaned.startswith("{"):
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise ValueError("OCR_DEFAULT_EXTRACTOR_REASONING JSON must be an object")
        return True, parsed
    raise ValueError(
        "OCR_DEFAULT_EXTRACTOR_REASONING must be a JSON object, an effort level "
        "(max/xhigh/high/medium/low/minimal/none), or off/false/disabled"
    )


def normalize_provider_name(provider: str) -> ProviderType:
    """Normalize provider aliases (e.g. ``'google'`` -> ``'gemini'``) to canonical names."""
    cleaned = provider.strip().lower()
    if cleaned == "google":
        return "gemini"
    return cast(ProviderType, cleaned)


def resolve_default_cropper(
    provider: ProviderType | str | None = None,
    model: str | None = None,
) -> tuple[ProviderType, str]:
    """Resolve the default cropper provider/model from overrides or env vars.

    Reads OCR_DEFAULT_CROPPER_PROVIDER (default: openrouter) and
    OCR_DEFAULT_CROPPER_MODEL (default: gemini-3-flash-preview when gemini,
    or google/gemini-3-flash-preview otherwise).
    """
    env_provider = os.environ.get("OCR_DEFAULT_CROPPER_PROVIDER", "").strip()
    resolved_provider = normalize_provider_name(
        str(provider) if provider is not None else (env_provider or DEFAULT_CROPPER_PROVIDER)
    )
    env_model = os.environ.get("OCR_DEFAULT_CROPPER_MODEL", "").strip() if provider is None else ""
    default_model = "gemini-3-flash-preview" if resolved_provider == "gemini" else DEFAULT_CROPPER_MODEL
    resolved_model = model or env_model or default_model
    return resolved_provider, resolved_model


def resolve_default_extractor(
    provider: ProviderType | str | None = None,
    model: str | None = None,
) -> tuple[ProviderType, str]:
    """Resolve the default extractor provider/model from overrides or env vars.

    Reads OCR_DEFAULT_EXTRACTOR_PROVIDER (default: openrouter) and
    OCR_DEFAULT_EXTRACTOR_MODEL (default: google/gemini-4-carbon,
    or nanonets-ocr-3 when provider is docstrange).
    """
    env_provider = os.environ.get("OCR_DEFAULT_EXTRACTOR_PROVIDER", "").strip()
    resolved_provider = normalize_provider_name(
        str(provider) if provider is not None else (env_provider or DEFAULT_EXTRACTOR_PROVIDER)
    )
    resolved_model = (
        model
        or (os.environ.get("OCR_DEFAULT_EXTRACTOR_MODEL", "").strip() if provider is None else "")
        or ("nanonets-ocr-3" if resolved_provider == "docstrange" else DEFAULT_EXTRACTOR_MODEL)
    )
    return resolved_provider, resolved_model


def resolve_default_extractor_reasoning(
    provider: str,
    model: str,
    *,
    from_env: bool = True,
    env_value: str | None = None,
) -> dict[str, Any] | None:
    """Resolve reasoning config for the given extractor provider/model.

    Honors OCR_DEFAULT_EXTRACTOR_REASONING when ``from_env`` is True (applied
    for ``openrouter`` and ``gemini``). Otherwise defaults to
    ``{"effort": "low", "exclude": True}`` when ``openrouter`` +
    ``google/gemini-4-carbon`` is active, ``{"effort": "low"}`` when
    ``gemini`` + a Gemini 3/4 model is active, and ``None`` elsewhere.
    """
    normalized_provider = normalize_provider_name(provider)
    if normalized_provider not in ("openrouter", "gemini"):
        return None
    if from_env:
        raw = env_value if env_value is not None else os.environ.get("OCR_DEFAULT_EXTRACTOR_REASONING")
        is_set, parsed = parse_reasoning_config(raw)
        if is_set:
            return parsed
    if normalized_provider == "openrouter" and model == DEFAULT_EXTRACTOR_MODEL:
        return default_extractor_reasoning()
    if normalized_provider == "gemini":
        normalized_model = model.strip().removeprefix("google/").strip().lower()
        if normalized_model.startswith(("gemini-3", "gemini-4")):
            return {"effort": "low"}
    return None


def build_reasoning_config(
    effort: str | None,
    provider: str,
    model: str,
) -> dict[str, Any] | None:
    """Resolve reasoning config from an optional CLI effort override or defaults."""
    if effort is not None:
        return {"effort": effort, "exclude": True}
    return resolve_default_extractor_reasoning(provider, model)


def resolve_orientation_enabled(env_value: str | None = None) -> bool:
    """Resolve ``OCR_ORIENTATION_ENABLED`` (default: True)."""
    raw = env_value if env_value is not None else os.environ.get("OCR_ORIENTATION_ENABLED")
    if raw is None or not raw.strip():
        return DEFAULT_ORIENTATION_ENABLED
    lowered = raw.strip().lower()
    if lowered in _TRUE_BOOL_VALUES:
        return True
    if lowered in _FALSE_BOOL_VALUES:
        return False
    raise ValueError(
        "OCR_ORIENTATION_ENABLED must be a boolean value (true/false/1/0/yes/no/on/off)"
    )


def resolve_orientation_mode(env_value: str | None = None) -> OrientationMode:
    """Resolve ``OCR_ORIENTATION_MODE`` (default: ``on_demand``)."""
    raw = env_value if env_value is not None else os.environ.get("OCR_ORIENTATION_MODE")
    if raw is None or not raw.strip():
        return DEFAULT_ORIENTATION_MODE
    lowered = raw.strip().lower()
    if lowered in _ORIENTATION_MODES:
        return cast(OrientationMode, lowered)
    raise ValueError("OCR_ORIENTATION_MODE must be one of: on_demand, always, off")


def resolve_orientation_provider(env_value: str | None = None) -> OrientationProvider:
    """Resolve ``OCR_ORIENTATION_PROVIDER`` (default: ``openrouter``)."""
    raw = env_value if env_value is not None else os.environ.get("OCR_ORIENTATION_PROVIDER")
    if raw is None or not raw.strip():
        return DEFAULT_ORIENTATION_PROVIDER
    lowered = raw.strip().lower()
    if lowered in _ORIENTATION_PROVIDERS:
        return cast(OrientationProvider, lowered)
    raise ValueError("OCR_ORIENTATION_PROVIDER must be one of: openrouter, cropper")


def resolve_orientation_model(env_value: str | None = None) -> str:
    """Resolve ``OCR_ORIENTATION_MODEL`` (default: ``typesafe/jev-1.13``)."""
    raw = env_value if env_value is not None else os.environ.get("OCR_ORIENTATION_MODEL")
    if raw is None or not raw.strip():
        return DEFAULT_ORIENTATION_MODEL
    return raw.strip()


def resolve_orientation_confidence_threshold(env_value: str | None = None) -> float:
    """Resolve ``OCR_ORIENTATION_CONFIDENCE_THRESHOLD`` in ``[0.0, 1.0]`` (default: 0.80)."""
    raw = (
        env_value
        if env_value is not None
        else os.environ.get("OCR_ORIENTATION_CONFIDENCE_THRESHOLD")
    )
    if raw is None or not raw.strip():
        return DEFAULT_ORIENTATION_CONFIDENCE_THRESHOLD
    try:
        value = float(raw.strip())
    except ValueError as exc:
        raise ValueError(
            "OCR_ORIENTATION_CONFIDENCE_THRESHOLD must be a float between 0.0 and 1.0"
        ) from exc
    if not math.isfinite(value) or not (0.0 <= value <= 1.0):
        raise ValueError(
            "OCR_ORIENTATION_CONFIDENCE_THRESHOLD must be between 0.0 and 1.0"
        )
    return value


@dataclass
class SectionOverride:
    """Override the default extractor for a specific section."""
    provider: ProviderType
    model: str
    reasoning: dict[str, Any] | None = None
    max_tokens: int | None = None


@dataclass
class PipelineConfig:
    """
    Configuration object that defines which model/provider to use
    for each phase of the OCR pipeline.
    """

    # === Cropping Phase ===
    # Defaults honor OCR_DEFAULT_CROPPER_PROVIDER / OCR_DEFAULT_CROPPER_MODEL
    # and otherwise fall back to openrouter (google/gemini-3-flash-preview).
    cropper_provider: ProviderType = field(default_factory=lambda: resolve_default_cropper()[0])
    cropper_model: str = field(default_factory=lambda: resolve_default_cropper()[1])

    # === Extraction Phase ===
    # Defaults honor OCR_DEFAULT_EXTRACTOR_PROVIDER / OCR_DEFAULT_EXTRACTOR_MODEL /
    # OCR_DEFAULT_EXTRACTOR_REASONING and otherwise fall back to openrouter
    # (google/gemini-4-carbon with {"effort": "low", "exclude": True}).
    extractor_provider: ProviderType = field(default_factory=lambda: resolve_default_extractor()[0])
    extractor_model: str = field(default_factory=lambda: resolve_default_extractor()[1])
    extractor_reasoning: dict[str, Any] | None = field(default_factory=lambda: cast(Any, _UNSET_REASONING))
    extractor_max_workers: int = 7

    # === Section-specific extractor overrides ===
    # Map section name → SectionOverride to use a different model for that section.
    # Example: {"progressive_score": SectionOverride(provider="openrouter", model="google/gemini-3.5-flash", reasoning={"effort": "high"})}
    section_overrides: dict[str, SectionOverride] = field(default_factory=dict)

    # === Enhancement Phase ===
    # Grid removal mode for the progressive_score section:
    #   False / "off"    — no grid removal (default)
    #   "inpaint"        — morphological grid detection + cv2.inpaint
    #   "handwriting"    — grid removal + restore handwritten marks (HSV + morphology)
    grid_removal: str | bool = False

    # Gamma correction value applied before CLAHE:
    #   None or 1.0 — disable gamma correction
    #   0.7         — darken overexposed images (recommended for FIBA photos)
    gamma: float | None = 0.7

    # === Orientation Phase ===
    # Automatic EXIF normalization + on-demand 0/90/180/270 orientation correction.
    # Defaults honor OCR_ORIENTATION_ENABLED, OCR_ORIENTATION_MODE,
    # OCR_ORIENTATION_PROVIDER, OCR_ORIENTATION_MODEL, and
    # OCR_ORIENTATION_CONFIDENCE_THRESHOLD.
    orientation_enabled: bool = field(default_factory=resolve_orientation_enabled)
    orientation_mode: OrientationMode = field(default_factory=resolve_orientation_mode)
    orientation_provider: OrientationProvider = field(
        default_factory=resolve_orientation_provider
    )
    orientation_model: str = field(default_factory=resolve_orientation_model)
    orientation_confidence_threshold: float = field(
        default_factory=resolve_orientation_confidence_threshold
    )
    orientation_fallback_to_cropper: bool = True

    # === Validation Phase ===
    # List of plugin names to run. None = core plugins only (default).
    # Use "all" to run every registered plugin.
    # Examples: ["core_quarter_sums", "fiba_player_fouls", "referee_player_points_sum"]
    validation_plugins: list[str] | str | None = None

    # === API Keys (optional, auto-loaded from env) ===
    interfaze_api_key: str | None = None
    gemini_api_key: str | None = None
    glm_api_key: str | None = None
    docstrange_api_key: str | None = None
    qubrid_api_key: str | None = None
    openrouter_api_key: str | None = None

    def __post_init__(self):
        self.cropper_provider = normalize_provider_name(self.cropper_provider)
        self.extractor_provider = normalize_provider_name(self.extractor_provider)
        for override in self.section_overrides.values():
            override.provider = normalize_provider_name(override.provider)

        if self.orientation_mode not in _ORIENTATION_MODES:
            raise ValueError(
                f"orientation_mode inválido: {self.orientation_mode!r}. "
                "Valores permitidos: on_demand, always, off"
            )
        if self.orientation_provider not in _ORIENTATION_PROVIDERS:
            raise ValueError(
                f"orientation_provider inválido: {self.orientation_provider!r}. "
                "Valores permitidos: openrouter, cropper"
            )
        if (
            isinstance(self.orientation_confidence_threshold, bool)
            or not math.isfinite(float(self.orientation_confidence_threshold))
            or not (0.0 <= float(self.orientation_confidence_threshold) <= 1.0)
        ):
            raise ValueError(
                "orientation_confidence_threshold debe ser un número entre 0.0 y 1.0"
            )
        self.orientation_confidence_threshold = float(self.orientation_confidence_threshold)

        if self.extractor_reasoning is _UNSET_REASONING:
            self.extractor_reasoning = resolve_default_extractor_reasoning(
                self.extractor_provider,
                self.extractor_model,
            )

        # Resolve any unset key from its provider's canonical env vars
        # (single source of truth in utils.image_utils).
        if self.interfaze_api_key is None:
            self.interfaze_api_key = resolve_provider_api_key("interfaze")
        if self.gemini_api_key is None:
            self.gemini_api_key = resolve_provider_api_key("gemini")
        if self.glm_api_key is None:
            self.glm_api_key = resolve_provider_api_key("glm")
        if self.docstrange_api_key is None:
            self.docstrange_api_key = resolve_provider_api_key("docstrange")
        if self.qubrid_api_key is None:
            self.qubrid_api_key = resolve_provider_api_key("qubrid")
        if self.openrouter_api_key is None:
            self.openrouter_api_key = resolve_provider_api_key("openrouter")

    def get_cropper_api_key(self) -> str:
        """Get the API key for the cropper provider."""
        key = self._resolve_api_key(self.cropper_provider)
        if not key:
            raise ValueError(f"Falta API key para cropper ({self.cropper_provider})")
        return key

    def get_extractor_api_key(self) -> str:
        """Get the API key for the extractor provider."""
        key = self._resolve_api_key(self.extractor_provider)
        if not key:
            raise ValueError(f"Falta API key para extractor ({self.extractor_provider})")
        return key

    def _resolve_api_key(self, provider: str) -> str | None:
        """Resolve the API key for a given provider."""
        if provider == "gemini":
            return self.gemini_api_key
        elif provider == "glm":
            return self.glm_api_key
        elif provider == "docstrange":
            return self.docstrange_api_key
        elif provider == "qubrid":
            return self.qubrid_api_key
        elif provider == "openrouter":
            return self.openrouter_api_key
        else:
            return self.interfaze_api_key

    def get_section_override(self, section_name: str) -> SectionOverride | None:
        """Get the override for a section, if any."""
        return self.section_overrides.get(section_name)

    def get_override_api_key(self, override: SectionOverride) -> str:
        """Get the API key for a section override provider."""
        key = self._resolve_api_key(override.provider)
        if not key:
            raise ValueError(f"Falta API key para override ({override.provider})")
        return key
