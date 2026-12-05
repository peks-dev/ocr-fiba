"""
Shared per-call provider fallback execution and warning tracking.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

from ocr_engine_core.exceptions import ProviderError

from .base import ModelProvider, TokenUsage

logger = logging.getLogger(__name__)

T = TypeVar("T")


@dataclass(frozen=True)
class FallbackWarning:
    """Structured warning recorded when a provider call falls back cleanly."""

    phase: str
    step: str
    primary_provider: str
    primary_model: str
    fallback_provider: str
    fallback_model: str
    error_code: str
    error_message: str
    section: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize into the trace/result warning envelope."""
        payload: dict[str, Any] = {
            "type": "provider_fallback",
            "phase": self.phase,
            "step": self.step,
            "primary_provider": self.primary_provider,
            "primary_model": self.primary_model,
            "fallback_provider": self.fallback_provider,
            "fallback_model": self.fallback_model,
            "error_code": self.error_code,
            "message": self.error_message,
        }
        if self.section is not None:
            payload["section"] = self.section
        return payload


@dataclass(frozen=True)
class FallbackCallResult(Generic[T]):
    """Result returned by ``run_with_provider_fallback``."""

    value: T
    usage: TokenUsage
    provider: str
    model: str
    used_fallback: bool = False
    warning: FallbackWarning | None = None


def build_dual_provider_error(
    *,
    primary_provider: str,
    primary_model: str,
    fallback_provider: str,
    fallback_model: str,
    primary_err: ProviderError,
    fallback_err: ProviderError,
) -> ProviderError:
    """Build a ``ProviderError`` preserving both primary and fallback failures."""
    return ProviderError(
        f"Primary ({primary_provider}:{primary_model}) failed [{primary_err.code}: "
        f"{primary_err.message}]; fallback ({fallback_provider}:{fallback_model}) "
        f"failed [{fallback_err.code}: {fallback_err.message}]",
        code=primary_err.code,
        provider=primary_err.provider or primary_provider,
        retryable=primary_err.retryable or fallback_err.retryable,
        details={
            "primary_error": {
                **primary_err.to_dict(),
                "model": primary_model,
            },
            "fallback_error": {
                **fallback_err.to_dict(),
                "model": fallback_model,
            },
        },
    )


def run_with_provider_fallback(
    primary: ModelProvider,
    fallback: ModelProvider | None,
    fn: Callable[[ModelProvider], tuple[T, TokenUsage]],
    *,
    phase: str,
    step: str,
    section: str | None = None,
) -> FallbackCallResult[T]:
    """Execute ``fn(primary)`` and fall back to ``fn(fallback)`` on ``ProviderError``.

    Domain/layout/input exceptions (anything other than ``ProviderError``) are never
    caught and propagate directly without invoking the fallback provider.
    """
    try:
        value, usage = fn(primary)
        return FallbackCallResult(
            value=value,
            usage=TokenUsage.from_usage(usage),
            provider=primary.name,
            model=primary.model_name,
            used_fallback=False,
            warning=None,
        )
    except ProviderError as primary_err:
        if fallback is None:
            raise
        logger.warning(
            "Provider fallback triggered",
            extra={
                "phase": phase,
                "step": step,
                "section": section,
                "primary_provider": primary.name,
                "primary_model": primary.model_name,
                "fallback_provider": fallback.name,
                "fallback_model": fallback.model_name,
                "error_code": primary_err.code,
            },
        )
        try:
            value, usage = fn(fallback)
        except ProviderError as fallback_err:
            raise build_dual_provider_error(
                primary_provider=primary.name,
                primary_model=primary.model_name,
                fallback_provider=fallback.name,
                fallback_model=fallback.model_name,
                primary_err=primary_err,
                fallback_err=fallback_err,
            ) from fallback_err

        warning = FallbackWarning(
            phase=phase,
            step=step,
            section=section,
            primary_provider=primary.name,
            primary_model=primary.model_name,
            fallback_provider=fallback.name,
            fallback_model=fallback.model_name,
            error_code=primary_err.code,
            error_message=primary_err.message,
        )
        return FallbackCallResult(
            value=value,
            usage=TokenUsage.from_usage(usage),
            provider=fallback.name,
            model=fallback.model_name,
            used_fallback=True,
            warning=warning,
        )
