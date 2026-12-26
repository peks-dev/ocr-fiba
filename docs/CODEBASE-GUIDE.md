# Codebase Guide

> **Organizing rule:** `packages/core-engine` (`ocr_engine_core`) is pure OCR domain logic; `api`, `cli`, `mcp`, and `web` are thin delivery adapters around the canonical run layout (`runs/<run_id>/`).

## 90-Second Mental Model

```text
  Web App (packages/web)     MCP Server (packages/mcp)     CLI (packages/cli)
    Next.js 15 + Supabase      FastMCP (pure HTTP client)    ocr-run / ocr-dataset
           │                              │                          │
           └──────────── HTTPS ───────────┘                          │
                           │ (Bearer: ocr_live_ / JWT / static)      │
                           ▼                                         │
                   HTTP API (packages/api) ◄──► Supabase (supabase/) │
                     create_app() · Auth · Rate limit                │
                     Sanitization · RunExecutor · RunRepository      │
                           │                                         │
                           └──────────────────┬──────────────────────┘
                                              ▼
                               Core Engine (packages/core-engine)
                                 OcrToolbox · FibaOcrPipeline · Providers
                                 CorrectionEngine · ValidationEngine (14 plugins)
                                              │
                                              ▼
                               runs/<run_id>/ (canonical run layout)
```

- **Strict dependency direction:** `core-engine` never imports `api`/`cli`/`mcp`/FastAPI/Supabase; `mcp` never imports `core-engine`/`api`/`cli`; `api` never imports `cli`/`mcp`.
- **State ownership:** Run artifacts live on the API/CLI host filesystem (`OCR_RUNS_DIR`); Supabase stores identity (`accounts`, hashed `api_keys`, `admin_invitations`) and rate-limit counters (`private.rate_limit_events`), never artifact blobs.
- **Security model:** Roles, active account status, demo assignment, and quotas are always enforced server-side (`packages/api`, Next.js server layouts/routes, Supabase RLS).

## Canonical Run Layout (`runs/<run_id>/`)

Shared across `core-engine` (`RunContext.create_run`, `use_run_layout=True`), `api` (`RunRepository`), `cli` (`--run-layout`), and `mcp` (`run://`, `result://`, `trace://`, `artifact://`):

```text
runs/<run_id>/
├── input/         # Source/uploaded image
├── artifacts/     # Preprocessed sheet, boxes*.json, cropped & enhanced PNGs
├── raw/           # Optional raw response directory
├── status.json    # Atomic API state: queued | running | completed | failed | cancelled
├── trace.json     # RunTracer step timings, token usage, artifacts, summary
└── result.json    # Final normalized, corrected, validated FIBA scoresheet JSON
```

`run_id` must match `^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$` (no `..`). Direct local CLI runs with `use_run_layout=False` write into a caller-supplied `--output-dir` without `artifacts/` nesting.

## Documentation Authority

Code and tests win when prose diverges. Every package/area has **one canonical doc** — update it in the same change and never duplicate its tables elsewhere:

| Area / Contract | Canonical Doc | Code Authority |
|---|---|---|
| Core pipeline, providers, `PipelineConfig`, correction, tracing | [docs/CORE.md](CORE.md) | `packages/core-engine/src/ocr_engine_core/` |
| Validation plugins (14), `match_status`, `confidence` | [docs/PLUGINS.md](PLUGINS.md) | `packages/core-engine/src/ocr_engine_core/validation/` |
| HTTP endpoints, API env vars, auth, rate limit, error envelopes, `RunRepository` | [docs/API.md](API.md) | `packages/api/src/ocr_engine_api/` |
| CLI console scripts & flags | [docs/CLI.md](CLI.md) | `packages/cli/pyproject.toml`, `packages/cli/src/ocr_engine_cli/` |
| MCP tools, resources, prompts, transports & auth | [docs/MCP.md](MCP.md) | `packages/mcp/src/ocr_engine_mcp/` |
| Next.js 15 routes, Web env vars, auth gates & UI conventions | [docs/WEB.md](WEB.md) | `packages/web/src/` |
| Postgres tables, RLS, triggers & rate-limit RPC | [docs/SUPABASE.md](SUPABASE.md) | `supabase/migrations/` |
| Local `serve.sh`, Cloud Run, Cloud Build, Vercel & ops scripts | [docs/DEPLOYMENT.md](DEPLOYMENT.md) | `Dockerfile`, `cloudbuild.yaml`, `scripts/` |
| Ground-truth dataset benchmarks | [docs/EVALUATION.md](EVALUATION.md) | `evaluation/` |
| Git workflow, verification matrix, guard rails, Graphify & PR review | [CONTRIBUTING.md](../CONTRIBUTING.md) | `scripts/check`, `tests/test_guardrails.py`, `.githooks/`, `.github/workflows/ci.yml`, `.claude/`, `scripts/graphify-update`, `scripts/graphify-check`, `pyproject.toml` |

## If You Need X, Open Y

| Task / Area | Start Here | Tests |
|---|---|---|
| Pipeline phases or `OcrToolbox` / `FibaOcrPipeline` | `packages/core-engine/src/ocr_engine_core/toolbox.py`, `packages/core-engine/src/ocr_engine_core/pipeline.py` | `tests/test_toolbox.py`, `tests/test_core_contracts.py` |
| Sheet isolation, orientation, crop, enhance, extract, build | `packages/core-engine/src/ocr_engine_core/{preprocessor,orientation,cropper,enhancer,extractor,output_builder,quarter_breakdown}.py` | `tests/test_orientation.py`, `tests/test_grid_removal.py`, `tests/test_quarter_breakdown.py` |
| `PipelineConfig` defaults or per-section overrides | `packages/core-engine/src/ocr_engine_core/config/pipeline_config.py`, `packages/api/src/ocr_engine_api/pipeline_options.py` | `tests/test_core_contracts.py` |
| Model providers, retry/backoff, or fallback | `packages/core-engine/src/ocr_engine_core/providers/{__init__,base,http_base,fallback,gemini}.py` | `tests/test_provider_http_base.py`, `tests/test_provider_fallback.py`, `tests/test_gemini_provider.py` |
| Cross-section correction rules or targeted re-read | `packages/core-engine/src/ocr_engine_core/correction/{engine,rules,progressive_rules,verification,evidence}.py` | `tests/test_correction.py` |
| Validation plugins or confidence scoring | `packages/core-engine/src/ocr_engine_core/validation/{engine,base,registry}.py`, `packages/core-engine/src/ocr_engine_core/validation/plugins/` | `tests/test_validation_confidence.py` |
| Run layout, artifacts, tracing, or typed exceptions | `packages/core-engine/src/ocr_engine_core/{types,artifacts,tracing,exceptions}.py` | `tests/test_toolbox.py`, `tests/test_core_contracts.py` |
| FastAPI composition, settings, errors, or sanitization | `packages/api/src/ocr_engine_api/{main,settings,errors,responses,schemas}.py` | `tests/test_api.py`, `tests/test_hardening.py` |
| API routes (`/v1/runs`, `/v1/me`, `/v1/admin`) | `packages/api/src/ocr_engine_api/routes/{runs,me,admin}.py` | `tests/test_api.py`, `tests/test_admin_api.py` |
| Layered auth (`ocr_live_`, JWT, static) or rate limits | `packages/api/src/ocr_engine_api/{auth_api_key,auth_supabase,auth,api_keys,rate_limit}.py` | `tests/test_auth.py`, `tests/test_phase3_api_mcp_hardening.py` |
| Async run execution or `runs/` persistence | `packages/api/src/ocr_engine_api/services/{run_executor,run_repository}.py` | `tests/test_run_repository.py` |
| CLI console scripts | `packages/cli/pyproject.toml`, `packages/cli/src/ocr_engine_cli/` | `uv run ocr-run --help`, `tests/test_core_contracts.py` |
| MCP tools, resources, prompts, HTTP client, or verifier | `packages/mcp/src/ocr_engine_mcp/{server,tools,client,auth}.py` | `tests/test_mcp_client.py`, `tests/test_mcp_auth.py` |
| Web routes, auth gates, Supabase helpers, or API client | `packages/web/src/app/`, `packages/web/src/middleware.ts`, `packages/web/src/lib/{api,env}.ts`, `packages/web/src/lib/auth/account.ts` | `packages/web/tests/web-logic.test.ts` |
| Postgres schema, RLS, triggers, or rate-limit RPC | `supabase/migrations/`, `packages/api/src/ocr_engine_api/supabase_client.py` | `tests/test_auth.py`, `tests/test_admin_api.py` |
| Benchmarks, deploys, provisioning, smoke, Graphify | `evaluation/evaluate_dataset.py`, `scripts/deploy_cloudrun.sh`, `scripts/serve.sh`, `cloudbuild.yaml`, `Dockerfile` | `tests/test_docs_links.py` |

## Golden Placement Rule

Implement cross-package features **inward-out**: `packages/core-engine` → `packages/api` / `packages/cli` → `packages/mcp` / `packages/web` → `.env.example` + owning `docs/*.md` + Graphify.

```text
Image CV, cropping, extraction, prompts, correction, validation -> packages/core-engine
HTTP route, upload/path guard, auth, rate limit, RunRepository  -> packages/api
Local terminal script or batch dataset runner                   -> packages/cli
MCP tool, resource, prompt, or bearer verifier                  -> packages/mcp
Web page, React component, Next.js layout/route                 -> packages/web
Postgres table, RLS policy, trigger, or RPC                     -> supabase/migrations
Accuracy benchmark script                                       -> evaluation
Deploy, local supervisor, provisioning, smoke, Graphify script  -> scripts
```
