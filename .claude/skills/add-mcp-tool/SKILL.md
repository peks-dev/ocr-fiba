---
name: add-mcp-tool
description: Use when adding or changing an MCP tool, resource, or prompt in packages/mcp.
---

# Add an MCP tool

Registered surface and transport/auth: `docs/MCP.md`. The MCP package is a pure HTTP client of the API (AGENTS.md rule 1).

## Steps

1. **API first:** if the data is not reachable over HTTP yet, add the endpoint with `add-api-endpoint`. Never import `ocr_engine_core`, `ocr_engine_api`, or `ocr_engine_cli`, and never read `runs/` from disk.
2. **Client method:** add a typed method to `OcrApiClient` in `packages/mcp/src/ocr_engine_mcp/client.py` that calls the endpoint and lets `_raise_for_error` produce `OcrApiError`.
3. **Tool body:** simple pass-throughs use `_call_with_client(lambda client: ...)` in `packages/mcp/src/ocr_engine_mcp/server.py`. Logic that shapes responses goes in `packages/mcp/src/ocr_engine_mcp/tools.py` as `def <tool>(client, ...)` with `except OcrApiError as exc: return handle_api_error(exc)`. A guardrail test rejects tools that do neither.
4. **Register** it inside `create_mcp()` with `@mcp.tool` (or `@mcp.resource` / `@mcp.prompt`) and a one-line docstring that tells the calling agent when to use it. Anything that reads host paths must stay behind `path_input_allowed()`.
5. **Tests:** client and tool behavior with the fake session/response doubles in `tests/test_mcp_client.py`; auth behavior in `tests/test_mcp_auth.py`.
6. **Docs:** add it to "Registered Surface" in `docs/MCP.md` and bump "Tools (N)" (guardrail test).
7. Finish with the `ocr-change-workflow` gate. Commit scope: `feat(mcp)` (plus `api` if step 1 applied).
