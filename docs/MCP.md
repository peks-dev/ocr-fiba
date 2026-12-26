# MCP Server (`packages/mcp`)

**`FastMCP` (`fastmcp==3.2.4`) server (`ocr_engine_mcp`) exposing OCR tools, JSON resources, and prompts strictly as an HTTP client of `ocr-engine-api`.**

HTTP endpoints and error contracts live in [docs/API.md](API.md). Cloud Run deployment lives in [docs/DEPLOYMENT.md](DEPLOYMENT.md).

## Architecture & Transports

```text
Agent Client ──(stdio or Streamable HTTP /mcp)──► FastMCP (packages/mcp/src/ocr_engine_mcp/server.py)
                                                       ├─ auth.py (McpTokenVerifier when MCP_AUTH_TOKEN set)
                                                       ├─ tools.py (response shaping + handle_api_error)
                                                       └─ client.py (OcrApiClient -> HTTP to OCR_API_BASE_URL)
```

- **Local stdio (default):** `python mcp_server.py` (repo-root wrapper) or `uv run ocr-mcp` (`MCP_TRANSPORT=stdio`). Ignores `MCP_AUTH_TOKEN` and sends `OCR_API_KEY` upstream.
- **Streamable HTTP:** `MCP_TRANSPORT=http MCP_HOST=127.0.0.1 MCP_PORT=8001 uv run ocr-mcp` (endpoint `/mcp`; `FASTMCP_STATELESS_HTTP=true` on Cloud Run).
- **HTTP bearer auth (`packages/mcp/src/ocr_engine_mcp/auth.py`):** Enabled when `MCP_AUTH_TOKEN` is set. Accepts:
  1. Static `MCP_AUTH_TOKEN` (constant-time compare; forwards `OCR_API_KEY` upstream).
  2. Per-client `ocr_live_<64 hex>` keys (probed via `GET /v1/runs?limit=1`; `2xx`/`429` accepted, `401`/`403`/network failure rejected fail-closed; cached 60s / 1024 entries and forwarded directly upstream so per-account quotas apply).

## Environment Variables

| Variable | Default | Notes |
|---|---|---|
| `OCR_API_BASE_URL` | `http://127.0.0.1:8000` | Base URL of `ocr-engine-api`. |
| `OCR_API_KEY` | `None` | Upstream bearer token on stdio and when static `MCP_AUTH_TOKEN` is used. |
| `OCR_API_TIMEOUT_SECONDS` | `300` | HTTP request timeout for `OcrApiClient`. |
| `MCP_TRANSPORT` | `stdio` | `stdio` or `http`. |
| `MCP_HOST` / `MCP_PORT` (`PORT`) | `127.0.0.1` / `8001` | HTTP bind host/port (`8080` in Docker). |
| `MCP_AUTH_TOKEN` | `None` (off) | Enables `McpTokenVerifier` on HTTP. |
| `MCP_ALLOW_PATH_INPUT` | `OCR_ENV != "production"` | Registers or hides `submit_scoresheet_from_path`. |
| `FASTMCP_STATELESS_HTTP` | — (`true` on Cloud Run) | Stateless Streamable HTTP mode. |

## Registered Surface (`create_mcp()` in `server.py`)

- **Tools (10):**
  - `submit_scoresheet_from_path(image_path, run_id?, options?)` *(only registered when `path_input_allowed()` is true)*
  - `submit_scoresheet_base64(image_base64, filename="scoresheet.jpg", run_id?, options?)` *(validates base64 + non-empty bytes before upload)*
  - `poll_run(run_id)`, `wait_for_run(run_id, timeout_seconds=300, poll_interval_seconds=2)`
  - `list_runs(limit=20)`, `inspect_run(run_id)`, `get_run_result(run_id)`, `get_run_trace(run_id)`
  - `list_run_artifacts(run_id, limit=200)`, `get_artifact(run_id, artifact_name)` *(returns base64 + content-type)*
- **Resources (4, `application/json`):** `run://{run_id}`, `result://{run_id}`, `trace://{run_id}`, `artifact://{run_id}/{artifact_name}`.
- **Prompts (3):** `review_extraction(run_id)`, `suggest_retry_strategy(run_id)`, `explain_validation_warnings(run_id)`.
- **Error mapping (`tools.py`, `client.py`):** Every tool/resource wraps `OcrApiError` via `tools.handle_api_error` (`OcrApiClient._raise_for_error` parses both top-level `error` and FastAPI `detail.error`). Errors keep the API's `retryable`, and `next_actions` holds one step chosen from the error code. `poll_run` and `wait_for_run` return terminal `failed` runs as `success: false` with `error`, `resources`, and `next_actions`; `wait_for_run` also shapes `RUN_TIMEOUT`.

## Invariants

- Never import `ocr_engine_core`, `ocr_engine_api`, or `ocr_engine_cli`, and never read `runs/` directly from disk.
- Never let `OcrApiError` leak unhandled; never enable `submit_scoresheet_from_path` in production; never weaken `McpTokenVerifier`.
- Verify with `uv run pytest tests/test_mcp_client.py tests/test_mcp_auth.py tests/test_phase3_api_mcp_hardening.py`.
