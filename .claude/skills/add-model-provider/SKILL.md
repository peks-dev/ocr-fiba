---
name: add-model-provider
description: Use when adding a new vision/LLM model provider (a new ProviderType) to the core engine, or when changing how providers are registered or how their API keys resolve.
---

# Add a model provider

Contract and existing providers: `docs/CORE.md` ("Providers & Fallback"). Providers are created only through `create_provider` (AGENTS.md rule 5).

## Steps

1. **Implement** `packages/core-engine/src/ocr_engine_core/providers/<name>.py`. Subclass `HttpJsonProvider` (`providers/http_base.py`) for JSON-over-HTTP APIs to inherit timeout, retries, and backoff; follow `providers/qubrid.py` (set `name`, `ENDPOINT`, `_build_payload`, response parsing, `TokenUsage`). Subclass `ModelProvider` (`providers/base.py`) only for non-HTTP-JSON SDKs, like `providers/docstrange.py`.
   - Raise the typed errors from `packages/core-engine/src/ocr_engine_core/exceptions.py`: `ProviderAuthError`/`ProviderInvalidResponseError` (non-retryable) or `ProviderRateLimitError`/`ProviderTimeoutError`/`ProviderServerError`/`ProviderConnectionError` (retryable, which drives fallback).
2. **Register the name everywhere the provider list is spelled out.** `tests/test_guardrails.py` fails until every list matches:
   - `ProviderType` and a `create_provider` branch in `providers/__init__.py`
   - `DetectorName` in `providers/base.py`
   - `PROVIDER_API_KEY_ENV_NAMES` in `packages/core-engine/src/ocr_engine_core/utils/image_utils.py` (env keys in priority order)
   - `_PROVIDER_TYPES`, a `<name>_api_key` field, its `resolve_provider_api_key` call in `__post_init__`, and a `_resolve_api_key` branch in `packages/core-engine/src/ocr_engine_core/config/pipeline_config.py`
   - `ProviderName` in `packages/api/src/ocr_engine_api/schemas.py`
   - argparse `choices` in `packages/cli/src/ocr_engine_cli/run_pipeline.py` and `packages/cli/src/ocr_engine_cli/run_dataset.py`
3. **Schemas:** if the API needs a non-canonical JSON schema dialect, add the adaptation in `load_schema` (`packages/core-engine/src/ocr_engine_core/resources/schemas/__init__.py`).
4. **Tests:** payload building, response parsing, error mapping, and usage with a mocked transport in `tests/test_provider_http_base.py` (or a new `tests/test_<name>_provider.py`, like `tests/test_gemini_provider.py`); factory wiring in `tests/test_core_contracts.py`.
5. **Docs & env:** add a row to the providers table in `docs/CORE.md` and the key to `.env.example`. If Cloud Run needs the key, update `scripts/deploy_cloudrun.sh` and `docs/DEPLOYMENT.md`.
6. Finish with the `ocr-change-workflow` gate. Commit scope: `feat(core)` (add `api,cli` when those lists changed).
