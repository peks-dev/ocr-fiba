# FIBA OCR Engine

**Monorepo for extracting structured, validated basketball game data from FIBA scoresheet images.** A pure-Python domain engine (`ocr-engine-core`) powers an async FastAPI HTTP API, local CLI scripts, an HTTP-only MCP server, and a Next.js 15 web app.

> **AI agents:** read [`AGENTS.md`](AGENTS.md) for non-negotiable guardrails and [`docs/CODEBASE-GUIDE.md`](docs/CODEBASE-GUIDE.md) for architecture and file maps.

## Packages & Docs

| Area | Purpose | Canonical Doc |
|---|---|---|
| `packages/core-engine` | 8-phase OCR pipeline, `OcrToolbox`, 6 providers + fallback, cross-section correction, tracing | [docs/CORE.md](docs/CORE.md) |
| `packages/core-engine/src/ocr_engine_core/validation/` | 14 validation plugins (12 default core, 2 opt-in FIBA rules) + weighted `confidence` | [docs/PLUGINS.md](docs/PLUGINS.md) |
| `packages/api` | FastAPI service (`/v1/runs/*`, `/v1/me/*`, `/v1/admin/*`), layered auth, rate limits, `RunRepository` | [docs/API.md](docs/API.md) |
| `packages/cli` | Local console scripts (`ocr-run`, `ocr-dataset`, `ocr-binarize`, `ocr-progressive-score`) | [docs/CLI.md](docs/CLI.md) |
| `packages/mcp` | `FastMCP` HTTP client (stdio / Streamable HTTP) with 10 tools, 4 resources, 3 prompts | [docs/MCP.md](docs/MCP.md) |
| `packages/web` | Next.js 15 App Router UI: Supabase login/invites, `/admin`, `/test/{player,referee,club}` demos | [docs/WEB.md](docs/WEB.md) |
| `supabase/` | 9 Postgres migrations (`accounts`, `api_keys`, `admin_invitations`, RLS, `consume_rate_limit` RPC) | [docs/SUPABASE.md](docs/SUPABASE.md) |
| `evaluation/` | Full-sheet and focused ground-truth accuracy evaluators | [docs/EVALUATION.md](docs/EVALUATION.md) |

Other guides: [Codebase Guide](docs/CODEBASE-GUIDE.md) · [Deployment & Ops](docs/DEPLOYMENT.md) · [Contributing](CONTRIBUTING.md).

## Local Development

Requires Python `>= 3.12`, [`uv`](https://docs.astral.sh/uv/), and Node.js `>= 20` (for `packages/web`).

```bash
uv sync
cp .env.example .env
```

Minimal `.env` for local API/CLI (see package docs for full env tables, including Supabase keys):

```bash
OPENROUTER_API_KEY=...
OCR_ENGINE_API_KEY=dev-local-token
OCR_ENV=development
OCR_RUNS_DIR=runs
OCR_MAX_UPLOAD_MB=20
```

### Run services & tools

```bash
ocr-api                                                                      # HTTP API -> http://127.0.0.1:8000
ocr-run path/to/scoresheet.jpg --run-layout                                  # Single sheet via CLI
python mcp_server.py                                                         # MCP server (stdio)
MCP_TRANSPORT=http MCP_HOST=127.0.0.1 MCP_PORT=8001 uv run ocr-mcp           # MCP server (HTTP -> :8001/mcp)
cd packages/web && cp .env.local.example .env.local && npm install && npm run dev  # Web -> http://localhost:3000
```

### Verification

```bash
uv run pytest -q                                                             # Core, API, CLI, MCP + doc link/path checks
npm --prefix packages/web run lint && npm --prefix packages/web test && npm --prefix packages/web run build
python scripts/smoke_async_api.py --image path/to/scoresheet.jpg             # Live API smoke check
python scripts/smoke_async_mcp.py --image path/to/scoresheet.jpg             # Live MCP smoke check
```

## Contributing & License

Branch from `development`, keep atomic conventional commits, and merge back with `--ff-only` (direct commits to `main` and `development` are prohibited). See [`CONTRIBUTING.md`](CONTRIBUTING.md).

License: TBD.
