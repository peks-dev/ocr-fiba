## Summary

- What changed and why:

## Verification

- [ ] Relevant tests pass (`uv run pytest -q` and/or `npm --prefix packages/web run lint && npm --prefix packages/web test && npm --prefix packages/web run build`)
- [ ] Package boundaries preserved (`core-engine` pure; `ocr_engine_mcp` HTTP-only)
- [ ] Owning `docs/*.md` updated per [Documentation Authority](../docs/CODEBASE-GUIDE.md#documentation-authority) when contracts, routes, CLI, MCP, env vars, plugins, or migrations change
- [ ] Graphify updated and validated (`./scripts/graphify-update && ./scripts/graphify-check`)
