"""
Pipeline configuration for model selection per phase.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field
from typing import Any, Literal, cast

from ocr_engine_core.exceptions import ConfigurationError, ErrorCode
from ocr_engine_core.providers import ProviderType
from ocr_engine_core.types import CorrectionMode, OrientationMode, OrientationProvider
from ocr_engine_core.utils.image_utils import resolve_provider_api_key

DEFAULT_CROPPER_PROVIDER: ProviderType = "openrouter"
DEFAULT_CROPPER_MODEL = "google/gemini-3-flash-preview"
DEFAULT_EXTRACTOR_PROVIDER: ProviderType = "openrouter"
DEFAULT_EXTRACTOR_MODEL = "google/gemini-4-carbon"
DEFAULT_EXTRACTOR_REASONING: dict[str, Any] = {"effort": "low", "exclude": True}

DEFAULT_ORIENTATION_ENABLED = True
DEFAULT_ORIENTATION_MODE: OrientationMode = "on_demand"
DEFAULT_ORIENTATION_PROVIDER: OrientationProvider = "openrouter"
DEFAULT_ORIENTATION_GEMINI_MODEL = "gemini-decision-1"
DEFAULT_ORIENTATION_MODEL = "typesafe/jev-1.13"
DEFAULT_ORIENTATION_CONFIDENCE_THRESHOLD = 0.80
DEFAULT_CORRECTION_MODE: CorrectionMode = "apply"
DEFAULT_CORRECTION_VERIFY = True

_REASONING_EFFORTS = frozenset({"max", "xhigh", "high", "medium", "low", "minimal", "none"})
_REASONING_DISABLED_VALUES = frozenset({"off", "false", "disabled"})
_NONE_VALUES = frozenset({"none", "off", "false", "disabled"})
_PROVIDER_TYPES = frozenset({"interfaze", "gemini", "glm", "docstrange", "qubrid", "openrouter"})
_ORIENTATION_MODES = frozenset({"on_demand", "always", "off"})
_CORRECTION_MODES = frozenset({"off", "suggest", "apply"})
_ORIENTATION_PROVIDERS = frozenset({"openrouter", "gemini", "cropper"})
_ORIENTATION_DECISION_PROVIDERS = frozenset({"openrouter", "gemini"})
_TRUE_BOOL_VALUES = frozenset({"1", "true", "yes", "on"})
_FALSE_BOOL_VALUES = frozenset({"0", "false", "no", "off"})
_UNSET_REASONING: Any = object()
_UNSET_VALUE: Any = object()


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
            raise ConfigurationError("OCR_DEFAULT_EXTRACTOR_REASONING JSON must be an object")
        return True, parsed
    raise ConfigurationError(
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
    raise ConfigurationError(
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
    raise ConfigurationError("OCR_ORIENTATION_MODE must be one of: on_demand, always, off")


def resolve_correction_mode(env_value: str | None = None) -> CorrectionMode:
    """Resolve ``OCR_CORRECTION_MODE`` (default: ``apply``)."""
    raw = env_value if env_value is not None else os.environ.get("OCR_CORRECTION_MODE")
    if raw is None or not raw.strip():
        return DEFAULT_CORRECTION_MODE
    lowered = raw.strip().lower()
    if lowered in _CORRECTION_MODES:
        return cast(CorrectionMode, lowered)
    raise ConfigurationError("OCR_CORRECTION_MODE must be one of: off, suggest, apply")


def resolve_correction_verify(env_value: str | None = None) -> bool:
    """Resolve ``OCR_CORRECTION_VERIFY`` (default: True)."""
    raw = env_value if env_value is not None else os.environ.get("OCR_CORRECTION_VERIFY")
    if raw is None or not raw.strip():
        return DEFAULT_CORRECTION_VERIFY
    lowered = raw.strip().lower()
    if lowered in _TRUE_BOOL_VALUES:
        return True
    if lowered in _FALSE_BOOL_VALUES:
        return False
    raise ConfigurationError(
        "OCR_CORRECTION_VERIFY must be a boolean value (true/false/1/0/yes/no/on/off)"
    )


def resolve_orientation_provider(env_value: str | None = None) -> OrientationProvider:
    """Resolve ``OCR_ORIENTATION_PROVIDER`` (default: ``openrouter``).

    Accepts ``"google"`` as an alias for ``"gemini"``.
    """
    raw = env_value if env_value is not None else os.environ.get("OCR_ORIENTATION_PROVIDER")
    if raw is None or not raw.strip():
        return DEFAULT_ORIENTATION_PROVIDER
    lowered = raw.strip().lower()
    if lowered == "google":
        return "gemini"
    if lowered in _ORIENTATION_PROVIDERS:
        return cast(OrientationProvider, lowered)
    raise ConfigurationError("OCR_ORIENTATION_PROVIDER must be one of: openrouter, gemini, cropper")


def default_orientation_model_for_provider(provider: str) -> str:
    """Return the default decision model for an orientation provider."""
    lowered = provider.strip().lower()
    if lowered in ("gemini", "google"):
        return DEFAULT_ORIENTATION_GEMINI_MODEL
    return DEFAULT_ORIENTATION_MODEL


def resolve_orientation_model(
    env_value: str | None = None,
    *,
    provider: OrientationProvider | str | None = None,
) -> str:
    """Resolve ``OCR_ORIENTATION_MODEL`` based on orientation provider defaults."""
    raw = env_value if env_value is not None else os.environ.get("OCR_ORIENTATION_MODEL")
    if raw is None or not raw.strip():
        active_provider = provider if provider is not None else resolve_orientation_provider()
        return default_orientation_model_for_provider(active_provider)
    return raw.strip()


def resolve_optional_provider(
    env_var: str,
    env_value: str | None = None,
) -> ProviderType | None:
    """Resolve an optional provider env var (normalizing ``google`` -> ``gemini``)."""
    raw = env_value if env_value is not None else os.environ.get(env_var)
    if raw is None or not raw.strip():
        return None
    lowered = raw.strip().lower()
    if lowered in _NONE_VALUES:
        return None
    normalized = normalize_provider_name(lowered)
    if normalized not in _PROVIDER_TYPES:
        valid = ", ".join(sorted(_PROVIDER_TYPES))
        raise ConfigurationError(f"{env_var} must be one of: {valid} (or none/off)")
    return normalized


def resolve_optional_orientation_provider(
    env_value: str | None = None,
) -> tuple[bool, OrientationProvider | None]:
    """Resolve ``OCR_ORIENTATION_FALLBACK_PROVIDER`` into ``(is_set, provider)``."""
    raw = (
        env_value
        if env_value is not None
        else os.environ.get("OCR_ORIENTATION_FALLBACK_PROVIDER")
    )
    if raw is None or not raw.strip():
        return False, None
    lowered = raw.strip().lower()
    if lowered in _NONE_VALUES:
        return True, None
    if lowered == "google":
        return True, "gemini"
    if lowered in _ORIENTATION_DECISION_PROVIDERS:
        return True, cast(OrientationProvider, lowered)
    raise ConfigurationError(
        "OCR_ORIENTATION_FALLBACK_PROVIDER must be one of: openrouter, gemini (or none/off)"
    )


def map_model_for_provider(
    model: str,
    target_provider: ProviderType,
    *,
    phase: Literal["cropper", "extractor"],
) -> str:
    """Map a primary model name onto an equivalent model slug for ``target_provider``."""
    stripped = model.strip()
    if target_provider == "openrouter":
        if "/" in stripped:
            return stripped
        if stripped.lower().startswith("gemini-"):
            return f"google/{stripped}"
        return DEFAULT_CROPPER_MODEL if phase == "cropper" else DEFAULT_EXTRACTOR_MODEL
    if target_provider == "gemini":
        if stripped.lower().startswith("google/gemini-"):
            return stripped[len("google/") :]
        if stripped.lower().startswith("gemini-"):
            return stripped
        return "gemini-3-flash-preview" if phase == "cropper" else "gemini-4-carbon"
    if target_provider == "docstrange" and phase == "extractor":
        return "nanonets-ocr-3"
    return stripped


def _derive_fallback_extractor_reasoning(
    primary_provider: ProviderType,
    primary_reasoning: dict[str, Any] | None,
    fallback_provider: ProviderType,
    fallback_model: str,
) -> dict[str, Any] | None:
    """Derive reasoning config for the fallback extractor provider."""
    if fallback_provider not in ("openrouter", "gemini"):
        return None
    if primary_provider in ("openrouter", "gemini"):
        if primary_reasoning is None:
            return None
        copied = dict(primary_reasoning)
        if fallback_provider == "openrouter":
            if "effort" in copied and "exclude" not in copied:
                copied["exclude"] = True
            return copied
        copied.pop("exclude", None)
        return copied
    return resolve_default_extractor_reasoning(
        fallback_provider,
        fallback_model,
        from_env=False,
    )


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
        raise ConfigurationError(
            "OCR_ORIENTATION_CONFIDENCE_THRESHOLD must be a float between 0.0 and 1.0"
        ) from exc
    if not math.isfinite(value) or not (0.0 <= value <= 1.0):
        raise ConfigurationError(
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

    # === Automatic Provider Fallback (optional) ===
    # When configured (e.g. OCR_FALLBACK_PROVIDER=openrouter), failed ProviderError
    # calls automatically fall back per call without hiding layout/validation errors.
    fallback_provider: ProviderType | None = field(default_factory=lambda: cast(Any, _UNSET_VALUE))
    fallback_cropper_provider: ProviderType | None = field(
        default_factory=lambda: cast(Any, _UNSET_VALUE)
    )
    fallback_cropper_model: str | None = field(default_factory=lambda: cast(Any, _UNSET_VALUE))
    fallback_extractor_provider: ProviderType | None = field(
        default_factory=lambda: cast(Any, _UNSET_VALUE)
    )
    fallback_extractor_model: str | None = field(default_factory=lambda: cast(Any, _UNSET_VALUE))
    fallback_extractor_reasoning: dict[str, Any] | None = field(
        default_factory=lambda: cast(Any, _UNSET_REASONING)
    )

    # === Orientation Phase ===
    # Automatic EXIF normalization + on-demand 0/90/180/270 orientation correction.
    # Defaults honor OCR_ORIENTATION_ENABLED, OCR_ORIENTATION_MODE,
    # OCR_ORIENTATION_PROVIDER, OCR_ORIENTATION_MODEL,
    # OCR_ORIENTATION_CONFIDENCE_THRESHOLD, OCR_ORIENTATION_FALLBACK_PROVIDER,
    # and OCR_ORIENTATION_FALLBACK_MODEL.
    orientation_enabled: bool = field(default_factory=resolve_orientation_enabled)
    orientation_mode: OrientationMode = field(default_factory=resolve_orientation_mode)
    orientation_provider: OrientationProvider = field(
        default_factory=resolve_orientation_provider
    )
    orientation_model: str = field(default_factory=lambda: cast(str, _UNSET_VALUE))
    orientation_confidence_threshold: float = field(
        default_factory=resolve_orientation_confidence_threshold
    )
    orientation_fallback_provider: OrientationProvider | None = field(
        default_factory=lambda: cast(Any, _UNSET_VALUE)
    )
    orientation_fallback_model: str | None = field(
        default_factory=lambda: cast(Any, _UNSET_VALUE)
    )
    orientation_fallback_to_cropper: bool = True

    # === Validation Phase ===
    # List of plugin names to run. None = core plugins only (default).
    # Use "all" to run every registered plugin.
    # Examples: ["core_quarter_sums", "fiba_player_fouls", "referee_player_points_sum"]
    validation_plugins: list[str] | str | None = None

    # === Correction Phase ===
    # Cross-section inference of missing/misread fields (correction/ package):
    #   "apply"   — write high-confidence corrections, keeping originals in result.corrections,
    #               and list medium/low ones as suggestions (default)
    #   "suggest" — only list proposed corrections; extracted data is left untouched
    #   "off"     — skip the correction phase
    # Default honors OCR_CORRECTION_MODE.
    correction_mode: CorrectionMode = field(default_factory=resolve_correction_mode)
    # Settle progressive-score alternatives with one extra extractor call that
    # re-reads only the doubtful cells (made only when such alternatives exist).
    # Default honors OCR_CORRECTION_VERIFY (true).
    correction_verify: bool = field(default_factory=resolve_correction_verify)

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

        if isinstance(self.orientation_provider, str) and self.orientation_provider.strip().lower() == "google":
            self.orientation_provider = "gemini"

        if self.orientation_mode not in _ORIENTATION_MODES:
            raise ConfigurationError(
                f"orientation_mode inválido: {self.orientation_mode!r}. "
                "Valores permitidos: on_demand, always, off"
            )
        if self.correction_mode not in _CORRECTION_MODES:
            raise ConfigurationError(
                f"correction_mode inválido: {self.correction_mode!r}. "
                "Valores permitidos: off, suggest, apply"
            )
        if self.orientation_provider not in _ORIENTATION_PROVIDERS:
            raise ConfigurationError(
                f"orientation_provider inválido: {self.orientation_provider!r}. "
                "Valores permitidos: openrouter, gemini, cropper"
            )
        if self.orientation_model is _UNSET_VALUE or not str(self.orientation_model).strip():
            self.orientation_model = resolve_orientation_model(provider=self.orientation_provider)
        if (
            isinstance(self.orientation_confidence_threshold, bool)
            or not math.isfinite(float(self.orientation_confidence_threshold))
            or not (0.0 <= float(self.orientation_confidence_threshold) <= 1.0)
        ):
            raise ConfigurationError(
                "orientation_confidence_threshold debe ser un número entre 0.0 y 1.0"
            )
        self.orientation_confidence_threshold = float(self.orientation_confidence_threshold)

        if self.extractor_reasoning is _UNSET_REASONING:
            self.extractor_reasoning = resolve_default_extractor_reasoning(
                self.extractor_provider,
                self.extractor_model,
            )

        self._resolve_fallback_settings()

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
            raise ConfigurationError(
                f"Falta API key para cropper ({self.cropper_provider})",
                code=ErrorCode.CONFIG_MISSING_API_KEY,
            )
        return key

    def get_extractor_api_key(self) -> str:
        """Get the API key for the extractor provider."""
        key = self._resolve_api_key(self.extractor_provider)
        if not key:
            raise ConfigurationError(
                f"Falta API key para extractor ({self.extractor_provider})",
                code=ErrorCode.CONFIG_MISSING_API_KEY,
            )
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
            raise ConfigurationError(
                f"Falta API key para override ({override.provider})",
                code=ErrorCode.CONFIG_MISSING_API_KEY,
            )
        return key

    def _resolve_fallback_settings(self) -> None:
        """Normalize and resolve provider/model/reasoning fallback settings."""
        if self.fallback_provider is _UNSET_VALUE:
            self.fallback_provider = resolve_optional_provider("OCR_FALLBACK_PROVIDER")
        elif isinstance(self.fallback_provider, str):
            self.fallback_provider = resolve_optional_provider(
                "OCR_FALLBACK_PROVIDER",
                self.fallback_provider,
            )

        self.fallback_cropper_provider, self.fallback_cropper_model = self._resolve_phase_fallback(
            provider_value=self.fallback_cropper_provider,
            model_value=self.fallback_cropper_model,
            provider_env="OCR_FALLBACK_CROPPER_PROVIDER",
            model_env="OCR_FALLBACK_CROPPER_MODEL",
            primary_model=self.cropper_model,
            phase="cropper",
        )
        self.fallback_extractor_provider, self.fallback_extractor_model = (
            self._resolve_phase_fallback(
                provider_value=self.fallback_extractor_provider,
                model_value=self.fallback_extractor_model,
                provider_env="OCR_FALLBACK_EXTRACTOR_PROVIDER",
                model_env="OCR_FALLBACK_EXTRACTOR_MODEL",
                primary_model=self.extractor_model,
                phase="extractor",
            )
        )

        if self.fallback_extractor_reasoning is _UNSET_REASONING:
            is_set, parsed = parse_reasoning_config(
                os.environ.get("OCR_FALLBACK_EXTRACTOR_REASONING")
            )
            if self.fallback_extractor_provider is None or self.fallback_extractor_model is None:
                self.fallback_extractor_reasoning = None
            elif is_set:
                self.fallback_extractor_reasoning = parsed
            else:
                self.fallback_extractor_reasoning = _derive_fallback_extractor_reasoning(
                    self.extractor_provider,
                    self.extractor_reasoning,
                    self.fallback_extractor_provider,
                    self.fallback_extractor_model,
                )
        elif self.fallback_extractor_provider is None:
            self.fallback_extractor_reasoning = None

        self._resolve_orientation_fallback()

    def _resolve_phase_fallback(
        self,
        *,
        provider_value: Any,
        model_value: Any,
        provider_env: str,
        model_env: str,
        primary_model: str,
        phase: Literal["cropper", "extractor"],
    ) -> tuple[ProviderType | None, str | None]:
        if provider_value is _UNSET_VALUE:
            resolved_provider = resolve_optional_provider(provider_env) or self.fallback_provider
        elif isinstance(provider_value, str):
            resolved_provider = resolve_optional_provider(provider_env, provider_value)
        else:
            resolved_provider = provider_value

        if resolved_provider is None:
            return None, None

        if model_value is _UNSET_VALUE:
            env_model = os.environ.get(model_env, "").strip()
            resolved_model = env_model or map_model_for_provider(
                primary_model,
                resolved_provider,
                phase=phase,
            )
        elif isinstance(model_value, str):
            cleaned = model_value.strip()
            resolved_model = cleaned or map_model_for_provider(
                primary_model,
                resolved_provider,
                phase=phase,
            )
        else:
            resolved_model = model_value or map_model_for_provider(
                primary_model,
                resolved_provider,
                phase=phase,
            )

        return resolved_provider, resolved_model

    def _resolve_orientation_fallback(self) -> None:
        if self.orientation_fallback_provider is _UNSET_VALUE:
            is_set, env_provider = resolve_optional_orientation_provider()
            if is_set:
                resolved_provider = env_provider
            elif (
                self.orientation_provider in _ORIENTATION_DECISION_PROVIDERS
                and self.fallback_provider in _ORIENTATION_DECISION_PROVIDERS
                and self.fallback_provider != self.orientation_provider
            ):
                resolved_provider = cast(OrientationProvider, self.fallback_provider)
            else:
                resolved_provider = None
        elif isinstance(self.orientation_fallback_provider, str):
            _, resolved_provider = resolve_optional_orientation_provider(
                self.orientation_fallback_provider
            )
        else:
            resolved_provider = self.orientation_fallback_provider

        if resolved_provider is None:
            self.orientation_fallback_provider = None
            self.orientation_fallback_model = None
            return

        if resolved_provider not in _ORIENTATION_DECISION_PROVIDERS:
            raise ConfigurationError(
                "orientation_fallback_provider inválido: "
                f"{resolved_provider!r}. Valores permitidos: openrouter, gemini"
            )

        self.orientation_fallback_provider = resolved_provider
        if self.orientation_fallback_model is _UNSET_VALUE or self.orientation_fallback_model is None:
            env_model = os.environ.get("OCR_ORIENTATION_FALLBACK_MODEL", "").strip()
            self.orientation_fallback_model = (
                env_model or default_orientation_model_for_provider(resolved_provider)
            )
        elif isinstance(self.orientation_fallback_model, str):
            cleaned = self.orientation_fallback_model.strip()
            self.orientation_fallback_model = cleaned or default_orientation_model_for_provider(
                resolved_provider
            )

    def get_cropper_fallback(self) -> tuple[ProviderType, str, str] | None:
        """Return ``(provider, model, api_key)`` for cropper fallback when usable."""
        if not self.fallback_cropper_provider or not self.fallback_cropper_model:
            return None
        if (self.fallback_cropper_provider, self.fallback_cropper_model) == (
            self.cropper_provider,
            self.cropper_model,
        ):
            return None
        key = self._resolve_api_key(self.fallback_cropper_provider)
        if not key:
            return None
        return self.fallback_cropper_provider, self.fallback_cropper_model, key

    def get_extractor_fallback(
        self,
        *,
        section_name: str | None = None,
    ) -> tuple[ProviderType, str, str, dict[str, Any] | None] | None:
        """Return ``(provider, model, api_key, reasoning)`` for extractor fallback."""
        if not self.fallback_extractor_provider or not self.fallback_extractor_model:
            return None
        primary_provider = self.extractor_provider
        primary_model = self.extractor_model
        if section_name:
            override = self.get_section_override(section_name)
            if override is not None:
                primary_provider = override.provider
                primary_model = override.model
        if (self.fallback_extractor_provider, self.fallback_extractor_model) == (
            primary_provider,
            primary_model,
        ):
            return None
        key = self._resolve_api_key(self.fallback_extractor_provider)
        if not key:
            return None
        return (
            self.fallback_extractor_provider,
            self.fallback_extractor_model,
            key,
            self.fallback_extractor_reasoning,
        )

    def get_orientation_fallback(self) -> tuple[OrientationProvider, str, str | None] | None:
        """Return ``(provider, model, api_key)`` for orientation decision fallback."""
        if not self.orientation_fallback_provider or not self.orientation_fallback_model:
            return None
        if (self.orientation_fallback_provider, self.orientation_fallback_model) == (
            self.orientation_provider,
            self.orientation_model,
        ):
            return None
        return (
            self.orientation_fallback_provider,
            self.orientation_fallback_model,
            self._resolve_api_key(self.orientation_fallback_provider),
        )
