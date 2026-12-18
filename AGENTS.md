# AGENTS.md

Guide for AI coding agents working in `ocr-engine`. Start with [`docs/CODEBASE-GUIDE.md`](docs/CODEBASE-GUIDE.md) for architecture, package ownership, and direct file maps; open the owning package doc (`docs/<AREA>.md`) before editing code. Git, testing, and Graphify rules live in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Non-Negotiable Rules

1. **Hard dependency direction:** `ocr_engine_core` never imports `ocr_engine_api`, `ocr_engine_cli`, `ocr_engine_mcp`, FastAPI, or Supabase. `ocr_engine_mcp` never imports `ocr_engine_core`, `ocr_engine_api`, or `ocr_engine_cli` (HTTP client only via `OcrApiClient`). `ocr_engine_api` never imports `ocr_engine_cli` or `ocr_engine_mcp`.
2. **Code beats docs; keep the owning doc synced:** Each package/area has one canonical doc under `docs/` (see [`docs/CODEBASE-GUIDE.md`](docs/CODEBASE-GUIDE.md#documentation-authority)). Document only verified current behavior, never duplicate contract tables across files, and update the owning doc in the same change.
3. **Server-side enforcement & secret hygiene:** Enforce admin roles (`accounts.role == 'admin'`), active status, demo assignment, and rate limits server-side (`packages/api`, Next.js server layouts/routes, Supabase RLS + `raw_app_meta_data` only — never `raw_user_meta_data`). Never store, log, or expose raw `ocr_live_` keys or server-only env vars (`SUPABASE_SERVICE_KEY`, `AIRTABLE_TOKEN`).
4. **API & MCP error/sanitization boundaries:** Never raise raw `HTTPException(detail="...")` in `packages/api`; use `error_response`/`engine_error_response` in routes and `JSONResponse` in middleware. Sanitize prod responses via `sanitize_for_public_response`, call `invalidate_api_key_cache` on key delete/revoke, and wrap MCP calls with `handle_api_error`.
5. **Pure core & canonical run layout:** Route pipeline calls through `OcrToolbox` + `RunTracer.step` and instantiate models only via `providers.create_provider`. Preserve `runs/<run_id>/` (`input/`, `artifacts/`, `raw/`, `status.json`, `trace.json`, `result.json`). Never write runtime artifacts inside `packages/`.
6. **Web App Router discipline:** `packages/web` uses App Router (`src/app/`) only; access Supabase exclusively through `packages/web/src/lib/supabase/{server,client,admin,middleware}.ts`; never persist `ocr_live_` keys in browser storage or duplicate layout auth checks inside leaf pages.
7. **Trunk-based Git workflow:** Never commit directly to `main` or `development`. Branch from `development` (`<prefix>/<area>-<slug>`), keep atomic conventional commits (`<type>(<scope>): <description>`), and merge back with `--ff-only`. Commit only with explicit user authorization.
8. **Never commit runtime state or secrets:** Exclude `runs/`, `outputs/`, `dataset/results*`, `.env*` (except `.env*.example`), `.server/`, `.server-token`, `.cloud-token`, `.cloud-image`, `.venv/`, `.graphify-venv/`, `node_modules/`, `.next/`, `.codex/`, `.devin/`, `.agents/`.
9. **Graphify (`0.9.26`):** Start architecture, dependency, or impact work with `graphify query`, `graphify path`, or `graphify explain`, then verify against source files. Never edit `graphify-out/` manually, never install Graphify Git hooks, and never auto-stage/commit.
10. **Engram (shared technical memory):** Available only via its local MCP server. Confirm `mem_current_project` is `ocr-engine` before saving decisions/bugfixes; never store secrets. Version only `.engram/` sync artifacts, never `~/.engram/engram.db`.

## Autonomous Pre-Completion Gate

Before reporting any task that modifies code, config, migrations, scripts, or docs as done — without waiting to be asked:

1. **Sync docs:** Update the canonical `docs/*.md` file(s) listed in [Documentation Authority](docs/CODEBASE-GUIDE.md#documentation-authority) when contracts, routes, MCP tools, CLI flags, env vars, `PipelineConfig`, providers, plugins, migrations, or deploy scripts changed.
2. **Verify:** Run `./scripts/check` (ruff, mypy baseline ratchet, `uv run pytest -q` including `tests/test_guardrails.py` and `tests/test_docs_links.py`, plus web lint/test/build when `packages/web` changed). Fix new findings; never add entries to `scripts/mypy-baseline.txt` to silence them.
3. **Update Graphify:** Run `./scripts/graphify-update` and `./scripts/graphify-check` (plus `$graphify . --update` when documentation semantics changed) and inspect `git diff -- graphify-out/`.

## Enforced Guard Rails

The rules above are executable; a failing check means the change is wrong, not the check. Details live in [`CONTRIBUTING.md`](CONTRIBUTING.md#4-verification-matrix).

- `tests/test_guardrails.py`: rules 1, 3–6 and 8, provider/plugin/option lists kept in sync, and doc sync for env vars, routes, CLI scripts, MCP tools, plugins, correction rules and migrations.
- `scripts/check`: single gate used by agents, git hooks and CI (`--quick` for ruff + guardrail and doc-link tests).
- `.githooks/` (enable with `./scripts/install-git-hooks`) and `.github/workflows/ci.yml`: rule 7 branch/commit conventions, protected branches and the full gate.
- `.claude/settings.json` hooks: block protected-branch commits, force pushes, bulk staging, `--no-verify`, edits to `graphify-out/`, `.env*`, lockfiles and runtime dirs; ask before every commit and push; lint edited Python; run `./scripts/check --quick` before finishing.

## Project Skills

Recurring changes have step-by-step skills in [`.claude/skills/`](.claude/skills/): start with [`ocr-change-workflow`](.claude/skills/ocr-change-workflow/SKILL.md), then `add-model-provider`, `add-validation-plugin`, `add-correction-rule`, `add-pipeline-option`, `add-api-endpoint`, `add-mcp-tool`, `add-supabase-migration`, `add-web-route`. Agents without skill support read the same `SKILL.md` files directly.

## External Stack Skills (when installed)

- **Next.js / React (`packages/web`):** `next-best-practices`, `vercel-react-best-practices`, `react-performance-optimization`, `design-tailwind-system`, `design-motion-animation` / `library-gsap-*`.
- **Python performance:** `python-codebase-optimization`.
- **Security hygiene:** `audit-security-implementation`.
