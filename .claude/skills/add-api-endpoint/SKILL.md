---
name: add-api-endpoint
description: Use when adding or changing an HTTP route in packages/api (runs, me, admin), its auth, rate limiting, error codes, or response shape.
---

# Add an API endpoint

Endpoint table, error envelopes, and auth layers: `docs/API.md`. Rules 3 and 4 of AGENTS.md apply.

## Steps

1. **Route module:** add the handler to the matching `APIRouter` in `packages/api/src/ocr_engine_api/routes/` (`runs.py` for `/v1/runs`, `me.py` for the caller's account, `admin.py` for admin-only). A new router must be mounted in `create_app()` (`packages/api/src/ocr_engine_api/main.py`), gated on `settings.has_supabase` when it needs Supabase.
2. **Auth server-side:** `/v1/runs` is covered by the `api_key_auth` middleware. `me`/`admin` routes take `Depends(require_supabase_user)` and resolve the account like `_get_account_id` in `routes/me.py`; admin routes must verify an active admin as in `routes/admin.py`. Never trust client-supplied roles.
3. **Errors:** raise `error_response(status, "UPPER_SNAKE_CODE", message, retryable=...)` or `engine_error_response(exc)` from `packages/api/src/ocr_engine_api/errors.py`. Never build `HTTPException` directly (guardrail test). Never leak provider bodies, tokens, host paths, or stack traces.
4. **Responses:** `/v1/runs*` payloads must pass through `sanitize_for_public_response` (directly or via `_run_repository_call`); a guardrail test checks every runs route.
5. **Key lifecycle:** any route that deletes or revokes keys calls `invalidate_api_key_cache(account_id=...)` (guardrail test).
6. **Rate limits:** only run creation is limited (`packages/api/src/ocr_engine_api/rate_limit.py`); extend it deliberately, never by accident.
7. **Tests** with `TestClient` and mocked Supabase/pipeline: `tests/test_api.py`, `tests/test_admin_api.py`, `tests/test_auth.py`, or `tests/test_hardening.py` (production sanitization, 4xx codes).
8. **Docs:** add the `METHOD /path` row to `docs/API.md` (a guardrail test checks every route) plus new error codes and env vars. If MCP or web consume it, follow `add-mcp-tool` / `add-web-route`.
9. Finish with the `ocr-change-workflow` gate. Commit scope: `feat(api)`.
