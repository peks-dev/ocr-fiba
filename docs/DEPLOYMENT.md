# Deployment & Operations

**Production runs `ocr-api` and `ocr-mcp` from one shared Python container image on Google Cloud Run, hosts `packages/web` on Vercel, and backs identity/quotas with Supabase.**

Full environment variable tables live in [docs/CORE.md](CORE.md), [docs/API.md](API.md), [docs/MCP.md](MCP.md), and [docs/WEB.md](WEB.md).

## 1. Local Production-Like Supervisor (`scripts/serve.sh`)

Runs `ocr-api` (`127.0.0.1:8000`) and `ocr-mcp` (`127.0.0.1:8001/mcp`) locally in `OCR_ENV=production` with restart supervision:

```bash
scripts/serve.sh start     # generates gitignored .server-token (chmod 600) on first run
scripts/serve.sh status
scripts/serve.sh stop
```

- Set `OCR_SERVE_TUNNEL=1` to expose Cloudflare quick tunnels (`scripts/serve.sh urls`).
- Logs/PIDs live in `.server/` (gitignored); provider API keys come from shell env or `.env`.

## 2. Container Image (`Dockerfile` + `.dockerignore`)

One single-stage `python:3.12-slim` image (`uv:0.9` + `libglib2.0-0`, `uv sync --frozen --no-dev`) serves both Python services and selects the entrypoint via `OCR_SERVICE`:
- **Included / excluded:** packages `packages/core-engine`, `packages/api`, `packages/cli`, `packages/mcp`, and `mcp_server.py`. `.dockerignore` excludes `packages/web` (deployed on Vercel), `tests/`, `dataset/`, `evaluation/`, `supabase/`, `runs/`, and `.env`.
- **Runtime defaults:** non-root `USER app` (`uid 10001`, owns `/app/runs`), `OCR_ENV=production`, `OCR_SERVICE=api`, `OCR_API_HOST=0.0.0.0`, `MCP_TRANSPORT=http`, `MCP_HOST=0.0.0.0`, `PORT=8080`.
- **Local Docker build & run:**

```bash
docker build -t ocr-engine .

# HTTP API -> http://127.0.0.1:8000 (OCR_ENV=production requires OCR_ENGINE_API_KEY)
docker run --rm -p 8000:8080 \
  -e OCR_ENGINE_API_KEY=dev-token -e OPENROUTER_API_KEY=... \
  -v ocr-runs:/app/runs ocr-engine

# MCP Streamable HTTP -> http://127.0.0.1:8001/mcp
docker run --rm -p 8001:8080 --add-host=host.docker.internal:host-gateway \
  -e OCR_SERVICE=mcp -e OCR_API_BASE_URL=http://host.docker.internal:8000 \
  -e OCR_API_KEY=dev-token -e MCP_AUTH_TOKEN=dev-token ocr-engine
```

## 3. Google Cloud Run (`scripts/deploy_cloudrun.sh` + `cloudbuild.yaml`)

```bash
GOOGLE_API_KEY=... scripts/deploy_cloudrun.sh all   # subcommands: all | infra | build | api | mcp | urls
```

What `scripts/deploy_cloudrun.sh` provisions (idempotent):
1. **Infra (`infra`):** Cloud Run, Cloud Build, Artifact Registry (`ocr-fiba`), Secret Manager, GCS (`gs://<project>-runs`, 30-day lifecycle deletion), and `ocr-api@` + `ocr-mcp@` service accounts.
2. **Secrets:** `google-api-key` (`ROTATE_GOOGLE_KEY=1`), optional `openrouter-api-key` (`ROTATE_OPENROUTER_KEY=1`, attached to `ocr-api` whenever present), `ocr-client-token` (`ocr_pub_...` saved locally to `.cloud-token` `chmod 600`, `ROTATE_CLIENT_TOKEN=1`), and optional pre-existing `supabase-service-key` + `supabase-jwt-secret` (attached only when **both** exist).
3. **`ocr-api` (`api`):** `gen2`, `--no-cpu-throttling` (keeps background `ThreadPoolExecutor` runs alive after HTTP `200`), `cpu=1`, `memory=1Gi`, `concurrency=20`, `min=0`, `max=3`, `timeout=600`; mounts GCS at `/mnt/data` (`OCR_RUNS_DIR=/mnt/data/runs`, fallback `OCR_RATE_LIMIT_STATE_FILE=/mnt/data/quota/rate_limit.json`); configures prod defaults (`OCR_ENV=production`, `OCR_ALLOW_PATH_INPUT=false`, Gemini primary + OpenRouter fallback for cropper/extractor/orientation, `OCR_CORS_ORIGINS`, Supabase URL/publishable key).
4. **`ocr-mcp` (`mcp`):** `cpu=1`, `memory=512Mi`, `max=2`, `timeout=600`, `OCR_SERVICE=mcp`, `OCR_ENV=production`, `MCP_TRANSPORT=http`, `MCP_ALLOW_PATH_INPUT=false`, `FASTMCP_STATELESS_HTTP=true`, `OCR_API_BASE_URL=<ocr-api url>`, and secrets `MCP_AUTH_TOKEN` + `OCR_API_KEY` mapped to `ocr-client-token:latest`.

### Continuous Deployment (`cloudbuild.yaml`)

Triggered on pushes to `main` (`ocr-fiba-main-deploy`, `us-central1`, `ocr-deployer@ocr-fiba-8d0920.iam.gserviceaccount.com` without secret read access): builds (`$SHORT_SHA` + `latest`) → pushes → swaps image on `ocr-api` and `ocr-mcp` → runs smoke checks (`200 /health`, `401 /v1/runs/smoke-test`, `401 /mcp`).

```bash
gcloud builds submit --config cloudbuild.yaml --region us-central1 \
  --service-account projects/ocr-fiba-8d0920/serviceAccounts/ocr-deployer@ocr-fiba-8d0920.iam.gserviceaccount.com \
  --substitutions SHORT_SHA=$(git rev-parse --short HEAD) .
```

> Because `cloudbuild.yaml` swaps only the container image, re-run `scripts/deploy_cloudrun.sh api` (or `mcp`) whenever changing env vars, secrets, or CORS origins.

## 4. Web App on Vercel (`packages/web`)

1. Set Vercel **Root Directory** to `packages/web` (default Next.js build preset; no `vercel.json` needed).
2. Configure the Web env vars listed in [docs/WEB.md](WEB.md#environment-variables-packageswebsrclibenvts) (never add `OCR_ENGINE_API_KEY` or `ocr_live_` keys to Vercel).
3. Update `ocr-api` CORS with the deployed Vercel origin:

```bash
OCR_CORS_ORIGINS="https://<project>.vercel.app" scripts/deploy_cloudrun.sh api
```

## 5. Provisioning & Smoke Scripts (`scripts/`)

- `scripts/create_admin_user.py` — creates/promotes a Supabase Auth user to `app_metadata.role='admin'`.
- `scripts/issue_api_key.py` — provisions a tester account and writes a new `ocr_live_` key strictly to `--output` (`chmod 600`, never printed).
- `scripts/smoke_async_api.py --image <path>` / `scripts/smoke_async_mcp.py --image <path>` — live end-to-end async smoke tests.
- Check remote migration timestamp notes in [docs/SUPABASE.md](SUPABASE.md#migration-history--ops-notes) before applying `supabase/migrations/` to an existing DB.
