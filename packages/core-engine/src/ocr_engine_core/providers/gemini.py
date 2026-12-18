"""
Gemini provider implementation via Google Generative AI.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ocr_engine_core.exceptions import ProviderInvalidResponseError

from .base import TokenUsage
from .http_base import HttpJsonProvider

_GEMINI_3_MINIMAL_PREFIXES = (
    "gemini-3-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.6-flash",
)
_GEMINI_25_EFFORT_BUDGETS = {
    "low": 1024,
    "medium": 4096,
    "high": 8192,
    "xhigh": 8192,
    "max": 8192,
}


class GeminiProvider(HttpJsonProvider):
    """
    Provider for Google Gemini models (via Google AI Studio).
    """

    name = "gemini"

    def __init__(
        self,
        model_name: str,
        api_key: str,
        reasoning: dict[str, Any] | None = None,
    ):
        normalized_model = model_name.strip().removeprefix("google/").strip()
        super().__init__(normalized_model, api_key)
        self.reasoning = reasoning
        self.endpoint = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{normalized_model}:generateContent"
        )

    @staticmethod
    def _build_thinking_config(
        model_name: str,
        reasoning: dict[str, Any] | None,
    ) -> dict[str, Any] | None:
        """Map model family + reasoning effort to Gemini ``thinkingConfig``."""
        normalized = model_name.strip().removeprefix("google/").strip().lower()
        effort_raw = reasoning.get("effort") if isinstance(reasoning, dict) else None
        effort = (
            effort_raw.strip().lower()
            if isinstance(effort_raw, str) and effort_raw.strip()
            else None
        )

        if normalized.startswith(("gemini-3", "gemini-4")):
            supports_minimal = normalized.startswith(_GEMINI_3_MINIMAL_PREFIXES)
            if effort in (None, "none", "off", "minimal"):
                level = "MINIMAL" if supports_minimal else "LOW"
            elif effort == "low":
                level = "LOW"
            elif effort == "medium":
                level = "MEDIUM"
            elif effort == "high":
                level = "HIGH"
            elif effort in ("xhigh", "max"):
                level = "XHIGH" if ("neon" in normalized or "hydrogen" in normalized) else "HIGH"
            else:
                level = "LOW"
            return {"thinkingLevel": level}

        if normalized.startswith("gemini-2.5"):
            if effort in (None, "none", "off", "minimal"):
                budget = 128 if "pro" in normalized else 0
            else:
                budget = _GEMINI_25_EFFORT_BUDGETS.get(effort, 1024)
            return {"thinkingBudget": budget}

        return None

    @staticmethod
    def _effective_max_tokens(
        max_tokens: int,
        thinking_config: dict[str, Any] | None,
    ) -> int:
        """Apply a safe output token floor when thinking tokens share ``maxOutputTokens``."""
        if not thinking_config:
            return max_tokens
        level = thinking_config.get("thinkingLevel")
        if level == "MINIMAL":
            return max(max_tokens, 512)
        if level in {"LOW", "MEDIUM", "HIGH", "XHIGH"}:
            return max(max_tokens, 2048)
        budget = thinking_config.get("thinkingBudget")
        if isinstance(budget, int) and budget > 0:
            return max(max_tokens, 2048, budget + 512)
        return max_tokens

    # Gemini authenticates via the x-goog-api-key header so the secret never leaks in URLs.
    def _auth_headers(self) -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "x-goog-api-key": self.api_key,
        }

    def _request_url(self) -> str:
        return self.endpoint

    def _extract_usage(self, response_body: dict) -> TokenUsage:
        usage = response_body.get("usageMetadata", {})
        if isinstance(usage, dict):
            prompt_tokens = int(usage.get("promptTokenCount") or 0)
            candidates_tokens = int(usage.get("candidatesTokenCount") or 0)
            thoughts_tokens = int(usage.get("thoughtsTokenCount") or 0)
            total_tokens = int(usage.get("totalTokenCount") or 0)
            return TokenUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=candidates_tokens + thoughts_tokens,
                total_tokens=total_tokens,
            )
        return TokenUsage()

    @staticmethod
    def _extract_finish_reason(response_body: dict[str, Any]) -> str | None:
        candidates = response_body.get("candidates")
        if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict):
            reason = candidates[0].get("finishReason")
            return str(reason) if reason is not None else None
        return None

    @staticmethod
    def _format_max_tokens_error(context: str, response_body: dict[str, Any]) -> str:
        usage = response_body.get("usageMetadata")
        if isinstance(usage, dict):
            thoughts = usage.get("thoughtsTokenCount")
            candidates = usage.get("candidatesTokenCount")
            counts: list[str] = []
            if thoughts is not None:
                counts.append(f"thoughtsTokenCount={thoughts}")
            if candidates is not None:
                counts.append(f"candidatesTokenCount={candidates}")
            if counts:
                return (
                    f"Gemini truncó la respuesta por MAX_TOKENS para {context} "
                    f"({', '.join(counts)})"
                )
        return f"Gemini truncó la respuesta por MAX_TOKENS para {context}"

    def _extract_text(self, response_body: dict, context: str = "") -> str:
        """Extract non-thought text content from a Gemini response."""
        candidates = response_body.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise ProviderInvalidResponseError(
                f"Gemini no devolvió candidates para {context}",
                provider="gemini",
            )
        first = candidates[0]
        if not isinstance(first, dict):
            raise ProviderInvalidResponseError(
                f"Respuesta candidate inválida para {context}",
                provider="gemini",
            )
        content = first.get("content")
        if not isinstance(content, dict):
            raise ProviderInvalidResponseError(
                f"Respuesta content inválida para {context}",
                provider="gemini",
            )
        parts = content.get("parts")
        if not isinstance(parts, list):
            raise ProviderInvalidResponseError(
                f"Respuesta parts inválida para {context}",
                provider="gemini",
            )
        texts = [
            part.get("text")
            for part in parts
            if isinstance(part, dict)
            and not part.get("thought", False)
            and isinstance(part.get("text"), str)
        ]
        if not texts:
            if first.get("finishReason") == "MAX_TOKENS":
                raise ProviderInvalidResponseError(
                    self._format_max_tokens_error(context, response_body),
                    provider="gemini",
                    details={"finish_reason": "MAX_TOKENS", "usage": response_body.get("usageMetadata")},
                )
            raise ProviderInvalidResponseError(
                f"Gemini no devolvió texto JSON para {context}",
                provider="gemini",
            )
        return "\n".join(texts)

    def _call_api(
        self,
        image_path: Path,
        prompt: str,
        schema: dict[str, Any] | None = None,
        max_tokens: int = 4000,
    ) -> tuple[dict[str, Any], TokenUsage]:
        from ocr_engine_core.utils.image_utils import guess_mime_type

        thinking_config = self._build_thinking_config(self.model_name, self.reasoning)
        effective_max_tokens = self._effective_max_tokens(max_tokens, thinking_config)

        generation_config: dict[str, Any] = {
            "temperature": 0.0,
            "maxOutputTokens": effective_max_tokens,
        }
        if thinking_config is not None:
            generation_config["thinkingConfig"] = thinking_config
        if schema is not None:
            generation_config["response_mime_type"] = "application/json"
            generation_config["response_schema"] = schema

        payload: dict[str, Any] = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": guess_mime_type(image_path),
                                "data": self._encode_base64(image_path),
                            }
                        },
                    ]
                }
            ],
            "generationConfig": generation_config,
        }

        body = self._make_request(payload, image_path.name)
        usage = self._extract_usage(body)
        text = self._extract_text(body, image_path.name)
        finish_reason = self._extract_finish_reason(body)

        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            # Try to repair truncated JSON by closing open structures
            repaired = self._try_repair_json(text)
            if repaired is not None:
                parsed = repaired
            elif schema is not None and finish_reason == "MAX_TOKENS":
                raise ProviderInvalidResponseError(
                    self._format_max_tokens_error(image_path.name, body),
                    provider="gemini",
                    details={"finish_reason": finish_reason, "usage": body.get("usageMetadata")},
                ) from exc
            else:
                parsed = {"raw_text": text}

        return parsed, usage

    @staticmethod
    def _try_repair_json(text: str) -> dict | None:
        """Attempt to repair truncated JSON by removing incomplete values and closing structures."""
        open_braces = text.count("{") - text.count("}")
        open_brackets = text.count("[") - text.count("]")
        if open_braces <= 0 and open_brackets <= 0:
            return None

        cleaned = text.rstrip()
        # Remove trailing incomplete key-value pair (e.g. '"confidence": 0.8' cut mid-value)
        cleaned = re.sub(r',\s*"[^"]*"\s*:\s*[^,}\]]*$', '', cleaned)
        # Also handle number fragment at end
        cleaned = re.sub(r',\s*"[^"]*"\s*:\s*\d*\.?\d*$', '', cleaned)

        open_braces = cleaned.count("{") - cleaned.count("}")
        open_brackets = cleaned.count("[") - cleaned.count("]")
        repaired = cleaned + "]" * max(0, open_brackets) + "}" * max(0, open_braces)
        try:
            result = json.loads(repaired)
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError:
            pass
        return None
