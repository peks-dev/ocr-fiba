"""
Provider factory — centralized creation of ModelProvider instances.
"""

from __future__ import annotations

from typing import Literal

from ocr_engine_core.exceptions import ConfigurationError, ErrorCode

from .base import ModelProvider
from .docstrange import DocstrangeProvider
from .fallback import (
    FallbackCallResult,
    FallbackWarning,
    build_dual_provider_error,
    run_with_provider_fallback,
)
from .gemini import GeminiProvider
from .glm import GlmProvider
from .interfaze import InterfazeProvider
from .openrouter import OpenrouterProvider
from .qubrid import QubridProvider

ProviderType = Literal["interfaze", "gemini", "glm", "docstrange", "qubrid", "openrouter"]


def create_provider(
    provider_type: ProviderType | str,
    model_name: str,
    api_key: str,
    **kwargs,
) -> ModelProvider:
    """Create a ModelProvider instance from configuration.

    Extra kwargs are passed to the provider constructor (e.g. reasoning for
    OpenRouter and Gemini). Accepts ``"google"`` as an input alias for ``"gemini"``.
    """
    normalized_provider = provider_type.strip().lower() if isinstance(provider_type, str) else provider_type
    if normalized_provider == "google":
        normalized_provider = "gemini"

    if normalized_provider == "interfaze":
        return InterfazeProvider(model_name, api_key)
    elif normalized_provider == "gemini":
        return GeminiProvider(model_name, api_key, **kwargs)
    elif normalized_provider == "glm":
        return GlmProvider(model_name, api_key)
    elif normalized_provider == "docstrange":
        return DocstrangeProvider(model_name, api_key)
    elif normalized_provider == "qubrid":
        return QubridProvider(model_name, api_key)
    elif normalized_provider == "openrouter":
        return OpenrouterProvider(model_name, api_key, **kwargs)
    raise ConfigurationError(
        f"Proveedor no soportado: {provider_type}",
        code=ErrorCode.CONFIG_INVALID_PROVIDER,
    )


__all__ = [
    "create_provider",
    "ProviderType",
    "ModelProvider",
    "FallbackCallResult",
    "FallbackWarning",
    "build_dual_provider_error",
    "run_with_provider_fallback",
]
