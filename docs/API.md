# HTTP API (`packages/api`)

**FastAPI HTTP service and security boundary (`ocr_engine_api`) exposing async OCR runs, layered authentication, rate limiting, response sanitization, and Supabase-backed key management.**

Supabase schema & migrations live in [docs/SUPABASE.md](SUPABASE.md). Core pipeline options live in [docs/CORE.md](CORE.md).

## Composition Root (`main.py`)

`create_app()` in `packages/api/src/ocr_engine_api/main.py` assembles the service in order:
1. `_load_project_env()` loads `.env` walking up from cwd/module without overriding existing env vars.
2. Validates `ApiSettings` (`settings.py`: `get_api_settings()`, `validate_api_settings()`).
3. Registers `CORSMiddleware` if `OCR_CORS_ORIGINS` is non-empty.
4. Always mounts `GET /health` and `routes/runs.py` (`/v1/runs/*`); conditionally mounts `routes/me.py` (`/v1/me/*`) and `routes/admin.py` (`/v1/admin/*`) **only when `settings.has_supabase` is true**.
5. Initializes `RunRateLimiter` (`SupabaseRateLimitStore` if `has_supabase_service`, else `MemoryRateLimitStore`).
6. Registers `api_key_auth` middleware, the `http_exception_handler` / `validation_exception_handler` envelopes (`errors.py`), and catch-all `unexpected_error_handler` (`500 INTERNAL_SERVER_ERROR`, zero internal details).

## Environment Variables (`settings.py`, `main.py`)

| Variable | Dev default | Prod (`OCR_ENV=production`) | Notes |
|---|---|---|---|
| `OCR_ENV` | `development` | `production` | Enables response sanitization, forces `OCR_RUNS_DIR`, tightens defaults. |
| `OCR_ENGINE_API_KEY` | `None` (no check if unset) | **Required** | Static bearer fallback token. |
| `OCR_RUNS_DIR` | `runs` | `runs` (enforced; client `runs_dir` ignored) | Base directory for run folders. |
| `OCR_MAX_UPLOAD_MB` | `20` | `20` | Upload cap (`>= 1`). |
| `OCR_CORS_ORIGINS` | `http://localhost:3000,http://127.0.0.1:3000` | Explicit origins | Comma-separated CORS allowlist. |
| `OCR_ALLOW_PATH_INPUT` | `true` | `false` | Gates `POST /v1/runs {image_path}`. |
| `OCR_RATE_LIMIT_PER_MINUTE` / `OCR_RATE_LIMIT_PER_DAY` | `0` / `0` (off) | `3` / `50` | Run-creation quotas (`>= 0`). |
| `OCR_RATE_LIMIT_STATE_FILE` | `None` | `None` | Optional JSON persistence for `MemoryRateLimitStore`. |
| `OCR_STALE_RUN_SECONDS` | `900` | `900` | Active-run stall threshold (`0` disables). |
| `OCR_API_HOST` / `OCR_API_PORT` (`PORT`) | `0.0.0.0` / `8000` | `0.0.0.0` / `8080` (Docker) | Uvicorn bind settings (`ocr-api`). |
| `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `SUPABASE_JWT_SECRET` | `""` | Required for Supabase | `has_supabase` requires all three; `has_supabase_service` needs URL + service key. |
| `SUPABASE_PUBLISHABLE_KEY` | Fallback: `SUPABASE_ANON_KEY`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Publishable/anon key | Used for asymmetric JWT (`ES256`/`RS256`) verification via `/auth/v1/user`. |

## HTTP Endpoints

All `/v1/runs*` payloads pass through `responses.sanitize_for_public_response` in `OCR_ENV=production` (strips `RUN_PATH_KEYS` / `ARTIFACT_PATH_KEYS` / `TRACE_PATH_KEYS`, provider bodies in `details.response`, and raw messages of unexpected exceptions, and populates `links`).

| Method & Path | Auth | Success | Notes & Key Error Codes |
|---|---|---|---|
| `GET /health` | Exempt | `200` | `{"status": "ok"}`. |
| `POST /v1/runs` | Middleware + Rate Limit | `200` | JSON `CreateRunRequest` (`image_path`, `run_id?`, `runs_dir?`, `options?`). `403 PATH_INPUT_DISABLED`, `404 INPUT_IMAGE_NOT_FOUND`, `409 RUN_ALREADY_EXISTS`, `422 CONFIG_*`, `429 RATE_LIMITED`, `503 RATE_LIMIT_UNAVAILABLE`. |
| `POST /v1/runs/upload` | Middleware + Rate Limit | `200` | Multipart `file` (`.jpg/.jpeg/.png/.webp`, chunked size + magic-byte checked), `run_id?`, `runs_dir?`, `options_json?`. `400 EMPTY_UPLOAD` / `UNSUPPORTED_UPLOAD_TYPE` / `INVALID_IMAGE_CONTENT` / `INVALID_OPTIONS_JSON`, `413 UPLOAD_TOO_LARGE`, `409 RUN_ALREADY_EXISTS`, `422 CONFIG_*`. |
| `GET /v1/runs` | Middleware | `200` | Query `runs_dir` (`"runs"`), `limit` (`1..200`, default `50`). |
| `GET /v1/runs/{run_id}` | Middleware | `200` | Summary + up to 20 artifacts + `artifacts_count`. `404 RUN_NOT_FOUND`. |
| `DELETE /v1/runs/{run_id}` | Middleware | `200` | Recursively deletes `runs/<run_id>/`. |
| `GET /v1/runs/{run_id}/trace` | Middleware | `200` | Returns `trace.json` (`404 RUN_FILE_NOT_FOUND`). |
| `GET /v1/runs/{run_id}/result` | Middleware | `200` | Returns `result.json` (`409 RUN_NOT_COMPLETED`, `422 RUN_FAILED` with the run's error in `details.cause`, `404 RUN_FILE_NOT_FOUND`). |
| `GET /v1/runs/{run_id}/artifacts` | Middleware | `200` | Lists `artifacts/` files (`limit` `1..500`, default `200`). |
| `GET /v1/runs/{run_id}/artifacts/{name:path}` | Middleware | `200` | Streams file via `FileResponse` (`400 INVALID_ARTIFACT_PATH`, `404 ARTIFACT_NOT_FOUND`). |
| `POST /v1/me/api-keys/bootstrap` | Supabase JWT (`has_supabase`) | `200` | Issues first `ocr_live_` key once (`409 API_KEY_ALREADY_EXISTS`). |
| `GET /v1/me/api-keys` | Supabase JWT | `200` | Lists caller's keys (metadata + `key_prefix` only). |
| `POST /v1/me/api-keys` | Supabase JWT | `200` | Query `name` (`"default"`). Issues additional key once. |
| `DELETE /v1/me/api-keys/{key_id}` | Supabase JWT | `200` | Hard-deletes key + invalidates cache (`404 API_KEY_NOT_FOUND`). |
| `GET /v1/admin/accounts` | Admin JWT (`has_supabase`) | `200` | Lists `public.accounts` (`403 FORBIDDEN` if not active admin). |
| `GET /v1/admin/accounts/{account_id}/api-keys` | Admin JWT | `200` | Lists target account keys (`404 ACCOUNT_NOT_FOUND`). |
| `POST /v1/admin/accounts/{account_id}/api-keys` | Admin JWT | `200` | Query `name` (`"default"`). Issues key once (`403 FORBIDDEN` if target inactive). |
| `DELETE /v1/admin/accounts/{account_id}/api-keys/{key_id}` | Admin JWT | `200` | Hard-deletes target key + evicts cache for `account_id`. |

## Error Envelopes (`errors.py`)

Every error carries `{"success": false, "error": {"code": "UPPER_SNAKE_CASE", "message": "...", "retryable": bool, "details"?: {...}}}`:
- **Middleware / rate-limiter / 500 handler:** return `JSONResponse` with the envelope at top level (`auth.unauthorized_response`, `rate_limit.rate_limited_response`).
- **Routes & dependencies:** always raise `error_response(status_code, code, message, retryable=...)` or `engine_error_response(exc)` (HTTP `422` from `OcrEngineError.to_dict()`). `http_exception_handler` serves the envelope at top level and repeats it under `"detail"` for existing clients; unmatched routes and methods get `HTTP_404` / `HTTP_405`. Never raise raw `HTTPException(detail="...")`.
- **Request validation:** `validation_exception_handler` returns `422 INVALID_REQUEST` with the failing fields in `message` and `details.errors`.
- **Configuration:** `POST /v1/runs*` checks options, plugins, env settings, and provider keys before reserving the run, so they fail with `422 CONFIG_*` and never leave a queued run.
- `retryable=true` for transient errors (`429`, `502`, `503`, `RUN_STALLED`, retryable `ProviderError`); never leak provider bodies, tokens, host paths, or stack traces.

## Layered Auth, Caches & Troubleshooting

```text
Request
  ├─ OPTIONS or /health                        -> Allow
  ├─ /v1/me* or /v1/admin* (exact or prefix/)  -> Route Depends(require_supabase_user | require_admin_account)
  └─ /v1/runs* (api_key_auth middleware)
       ├─ has_supabase & Bearer "ocr_live_..." -> validate_api_key() [60s / 1024-entry cache, asyncio.to_thread]
       ├─ has_supabase & 3-part JWT            -> validate_supabase_session() [30s cache, active account check]
       └─ Else (incl. "ocr_pub_" shared token) -> secrets.compare_digest(token, OCR_ENGINE_API_KEY)
```

- **Key format (`api_keys.py`, `auth_api_key.py`):** `ocr_live_<64 hex>` (`secrets.token_hex(32)`), prefix `ocr_live_<8 hex>...`, stored strictly as SHA-256 hex digest. Best-effort `update_last_used_at` runs on cache misses. Deleting/revoking **must** call `invalidate_api_key_cache(account_id=...)`.
- **Supabase JWTs (`auth_supabase.py`):** `HS256` verifies locally with `SUPABASE_JWT_SECRET`; `ES256`/`RS256` verifies via `GET {SUPABASE_URL}/auth/v1/user` using `SUPABASE_PUBLISHABLE_KEY` (cached `min(30s, remaining_exp)`). Sets `request.state.account_id` and `request.state.account_role`.
- **Debugging auth:** `401` on `ocr_live_` → verify prefix, active row, and all 3 `has_supabase` vars; `401` on asymmetric JWT → verify `SUPABASE_PUBLISHABLE_KEY` (not `service_role`); `403` → check `public.accounts.status == 'active'`; `502 AUTH_BACKEND_UNAVAILABLE` → Supabase `/auth/v1/user` or accounts lookup timed out / 5xx.

## Rate Limiting & Async Run Persistence

- **`RunRateLimiter` (`rate_limit.py`):** Applies only to `POST /v1/runs` and `POST /v1/runs/upload`. Keys by `acct:{account_id}` (sharing quota between web JWT and `ocr_live_` keys), falling back to `tok:{sha256[:16]}` or `ip:{client_host}`. `SupabaseRateLimitStore` calls `consume_rate_limit` RPC and **fails closed** with `503 RATE_LIMIT_UNAVAILABLE` (`Retry-After: 5`) if the RPC fails; exceeded limits return `429 RATE_LIMITED` with `Retry-After` and `details`.
- **`RunExecutor` (`services/run_executor.py`):** Runs `OcrToolbox(config).run_full_pipeline(..., use_run_layout=True)` on a module-level `ThreadPoolExecutor(max_workers=2)`, updating `status.json` on step events (`OcrEngineError` → `exc.to_dict()`, unexpected → generic `INTERNAL_SERVER_ERROR` with `details.step` and `details.exception`) and logging every failed run with its traceback.
- **`RunRepository` (`services/run_repository.py`):** Validates `run_id`, atomically reserves `runs/<run_id>/` (`409` on collision), writes `status.json` via temp file + `os.replace`, and reconciles active runs on read (`result.json` present after `> 5s` recovers to `completed`; inactivity `> OCR_STALE_RUN_SECONDS` marks `failed` with retryable `RUN_STALLED`).

## Invariants

- Never import `ocr_engine_cli` or `ocr_engine_mcp`.
- Never store or log raw `ocr_live_` keys; never skip Bearer auth on `/v1/runs/*`; always offload blocking Supabase/JWT calls in middleware with `asyncio.to_thread`.
- Verify with `uv run pytest tests/test_api.py tests/test_auth.py tests/test_admin_api.py tests/test_run_repository.py tests/test_hardening.py tests/test_phase3_api_mcp_hardening.py`.
