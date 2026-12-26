# Contributing

**Trunk-based Git workflow, coding conventions, verification commands, Graphify sync, and PR review checks for `ocr-engine`.**

## 1. Git Workflow

| Branch | Purpose | Direct commits |
|---|---|---|
| `main` | Production snapshots (triggers Cloud Build CD via `cloudbuild.yaml`). | Prohibited |
| `development` | Active integration branch (default merge target). | Prohibited |
| `<prefix>/<area>-<short-slug>` | Short-lived branches created from `development`. | Allowed |

- **Branch prefixes:** `feat`, `fix`, `chore`, `docs`, `refactor`, `test` · **Areas:** `core`, `api`, `cli`, `mcp`, `web`, `supabase`, `repo`.
- **Commit format:** `<type>(<scope>[,<scope>...]): <imperative description>` (`feat|fix|refactor|docs|test|chore|perf|style|ci`; scopes match areas).
- **Atomicity:** One logical change per commit. Stage explicitly by path (`git add <paths>`) or `git add -p`, inspect `git diff --staged`, and commit only with explicit user authorization.
- **Hooks:** Run `./scripts/install-git-hooks` once per clone. `pre-commit` blocks `main`/`development` and bad branch names and runs `./scripts/check --quick`; `commit-msg` validates the subject; `pre-push` blocks pushes to protected branches, checks every commit in the range and runs `./scripts/check`. The same rules run in CI via `scripts/check_git_conventions.py`.

```bash
git switch -c feat/api-my-change development
# ... atomic commits, tests, docs, Graphify ...
git rebase development                     # if development moved ahead; never rewrite published history
git switch development && git merge --ff-only feat/api-my-change && git branch -d feat/api-my-change
```

## 2. Never-Commit Artifacts

Exclude runtime state, secrets, caches, and local agent state: `runs/`, `outputs/`, `dataset/results*`, `.env`, `.env.local`, `.server/`, `.server-token`, `.cloud-token`, `.cloud-image`, `.venv/`, `.graphify-venv/`, `__pycache__/`, `.pytest_cache/`, `node_modules/`, `.next/`, `.codex/`, `.devin/`, `.agents/`, and `~/.engram/engram.db` (version only `.engram/` sync artifacts).

## 3. Coding & Documentation Conventions

- **Python (`core-engine`, `api`, `cli`, `mcp`):** `ruff check` must pass (config in `pyproject.toml`). Type errors are ratcheted by `scripts/mypy_ratchet.py` against `scripts/mypy-baseline.txt`: new errors fail; after fixing existing ones run `uv run python scripts/mypy_ratchet.py --update`. Begin public modules with `from __future__ import annotations`; type public contracts (`@dataclass` in `ocr_engine_core`, Pydantic in `ocr_engine_api.schemas`); raise `OcrEngineError` subclasses in core and translate in API via `error_response` / `engine_error_response`.
- **Next.js (`packages/web`):** App Router (`src/app/`) only; Server Components by default (`'use client'` only for state/effects/browser APIs); Supabase strictly via `packages/web/src/lib/supabase/{server,client,admin,middleware}.ts`; enforce auth in layouts and route handlers.
- **Documentation:** Keep all repo docs in concise technical English. Each package/area owns one canonical file under `docs/` (see [Documentation Authority](docs/CODEBASE-GUIDE.md#documentation-authority)). Document verified current behavior only; never duplicate tables across files. Every Markdown link and backtick-cited repo path is enforced by `tests/test_docs_links.py`.

## 4. Verification Matrix

Run focused tests while iterating and `./scripts/check` before reporting done or merging. It runs ruff, the mypy ratchet, `uv run pytest -q`, web lint/test/build when `packages/web` differs from `origin/development` (force with `--web`, skip with `--no-web`) and `./scripts/graphify-check` when Graphify is installed. `./scripts/check --quick` runs ruff plus `tests/test_guardrails.py` and `tests/test_docs_links.py`. CI (`.github/workflows/ci.yml`) runs conventions, Python, web and Graphify jobs on every push and PR. Report only commands actually executed after the final edit; unit tests must mock `ModelProvider`/HTTP transports (never call live paid APIs).

| Scope | Command |
|---|---|
| `packages/core-engine` | `uv run pytest tests/test_core_contracts.py tests/test_toolbox.py tests/test_validation_confidence.py tests/test_quarter_breakdown.py tests/test_correction.py tests/test_orientation.py tests/test_provider_fallback.py tests/test_provider_http_base.py tests/test_grid_removal.py tests/test_error_contract.py` |
| `packages/api` | `uv run pytest tests/test_api.py tests/test_auth.py tests/test_admin_api.py tests/test_run_repository.py tests/test_hardening.py tests/test_phase3_api_mcp_hardening.py tests/test_error_contract.py` |
| `packages/mcp` | `uv run pytest tests/test_mcp_client.py tests/test_mcp_auth.py tests/test_phase3_api_mcp_hardening.py tests/test_error_contract.py` |
| Repo rules (boundaries, secrets, errors, doc sync) | `uv run pytest tests/test_guardrails.py tests/test_docs_links.py` |
| Full gate | `./scripts/check` |
| Full Python workspace + doc checks | `uv run pytest -q` |
| `packages/web` | `npm --prefix packages/web run lint && npm --prefix packages/web test && npm --prefix packages/web run build` |
| Live E2E smoke (requires running services + key) | `python scripts/smoke_async_api.py --image <path>` · `python scripts/smoke_async_mcp.py --image <path>` |

## 5. Graphify Workflow (Required)

Graphify is pinned to `0.9.26` (`requirements-graphify.lock`). Install once with `./scripts/setup-graphify`.

- Start architecture, dependency, or impact analysis with `graphify query`, `graphify path`, or `graphify explain`, then verify against source files.
- After any logical change to code, tests, scripts, or docs:

```bash
./scripts/graphify-update
./scripts/graphify-check
git diff -- graphify-out/ .graphifyignore
```

Canonical outputs (`graphify-out/graph.json`, `graphify-out/graph.html`, `graphify-out/GRAPH_REPORT.md`, `graphify-out/manifest.json`) are versioned. Never edit `graphify-out/` manually, never install Graphify Git hooks, and run `$graphify . --update` after semantic documentation changes.

## 6. PR Review & Warning Signs

Verify package ownership, hard dependency boundaries, server-side auth, error envelopes, production sanitization, boundary tests, owning `docs/*.md`, and Graphify before approving.

| Warning sign | Probable problem | Expected fix |
|---|---|---|
| `from ocr_engine_api` / `ocr_engine_mcp` in `packages/core-engine` | Inverted dependency boundary | Keep domain logic in `core-engine`; adapt in `api`/`mcp`. |
| `from ocr_engine_core` in `packages/mcp` | Bypassing HTTP API boundary | Call the API through `OcrApiClient`. |
| Raw `HTTPException(status_code=..., detail="...")` in `packages/api` | Breaks client error contract | Use `error_response` or `engine_error_response`. |
| Reading `raw_user_meta_data ->> 'role'` in SQL or client claims | Privilege escalation vector | Read `role` exclusively from `raw_app_meta_data` and `public.accounts`. |
| `NEXT_PUBLIC_` on `SUPABASE_SERVICE_KEY` or `AIRTABLE_TOKEN` | Secret leaked to browser bundle | Keep server-only and proxy via Server Components or route handlers. |
| Key deletion/revocation without `invalidate_api_key_cache` | Deleted key valid up to 60s | Call `invalidate_api_key_cache(account_id=...)`. |
| `useEffect` depending on unstable `session` object in `packages/web` | Infinite re-fetch loop | Fetch once on mount; refresh explicitly after mutations. |
| Duplicating contract tables across multiple docs | Documentation drift | Keep each contract in its single owning `docs/*.md` and link to it. |
