## Summary

- What changed and why:

## Verification

- [ ] `./scripts/check` passes (ruff, mypy ratchet, `uv run pytest -q`, web lint/test/build when `packages/web` changed)
- [ ] Package boundaries preserved (`core-engine` pure; `ocr_engine_mcp` HTTP-only)
- [ ] Owning `docs/*.md` updated per [Documentation Authority](../docs/CODEBASE-GUIDE.md#documentation-authority) when contracts, routes, CLI, MCP, env vars, plugins, or migrations change
- [ ] Graphify updated and validated (`./scripts/graphify-update && ./scripts/graphify-check`)
