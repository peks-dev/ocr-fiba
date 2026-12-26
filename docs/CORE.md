# Core Engine (`packages/core-engine`)

**Pure-Python OCR domain library (`ocr_engine_core`, Pydantic-free dataclasses) owning the 8-phase FIBA scoresheet pipeline, providers, cross-section correction, tracing, and artifact storage.**

Validation plugins and confidence scoring live in [docs/PLUGINS.md](PLUGINS.md). Canonical run directory layout (`runs/<run_id>/`) lives in [docs/CODEBASE-GUIDE.md](CODEBASE-GUIDE.md#canonical-run-layout-runsrun_id).

## Orchestrators

| Entry point | Primary caller | Behavior |
|---|---|---|
| `OcrToolbox(config)` (`packages/core-engine/src/ocr_engine_core/toolbox.py`) | `packages/api` (`RunExecutor`) and atomic callers | Independent step methods returning `ToolResult`, plus `run_full_pipeline(...)` with `progress_callback` and `RunTracer`. |
| `FibaOcrPipeline(config)` (`packages/core-engine/src/ocr_engine_core/pipeline.py`) | `packages/cli` (`ocr-run`, `ocr-dataset`) | Wraps `OcrToolbox.run_full_pipeline`, prints `_PIPELINE_STEPS` (`[i/8]`) to `stderr`, exposes `last_context` / `total_usage`, and provides `save_result`. |

## Eight-Phase Pipeline

`OcrToolbox.run_full_pipeline` executes eight ordered steps (mirrored by `_PIPELINE_STEPS` in `packages/core-engine/src/ocr_engine_core/pipeline.py`):

| # | Step | Module | Behavior |
|---|---|---|---|
| 1 | `preprocess_sheet` | `preprocessor.py`, `utils/image_utils.py`, `orientation.py` | EXIF transpose (`normalize_exif_orientation`), portrait (`1.32`) / landscape (`1/1.32`) sheet warp (`<stem>-recortada.jpg`, or fallback to `<stem>-exif.jpg` with `meta.preprocess_fallback = True` on `ValueError`), and on-demand rotation when `width > height` or `orientation_mode="always"`. |
| 2 | `detect_sections` | `cropper.py` | Crops 5 main regions (`header`, `team_a`, `team_b`, `progressive_score`, `footer`; `MIN_CROP_DIM_PX = 16`) with `cropping` schema; writes `boxes.json` + PNGs. In `on_demand` mode, retries once after orientation check on `CROP_LAYOUT_INVALID` (180° recovery). |
| 3 | `crop_team_fouls` | `cropper.py` | Sub-crops `team_a_fouls.png` and `team_b_fouls.png` (`team_fouls_cropping` schema, `fouls_boxes.json`) with per-team fallback. |
| 4 | `enhance_sections` | `enhancer.py` | Gamma (`0.7`) + CLAHE + optional `grid_removal` (`False` \| `"inpaint"` \| `"handwriting"`) + dense upscaling. |
| 5 | `extract_sections` | `extractor.py` | Parallel extraction (`extractor_max_workers=7`) across 7 `TARGETS`, honoring `SectionOverride`, per-section fallback + schema adaptation, and `max_tokens >= 16000` when `reasoning` is active. |
| 6 | `build_final_output` | `output_builder.py`, `quarter_breakdown.py` | Normalizes strings/judges/fouls/`three_point` (legacy `tree_point` alias), derives per-team periods, per-player `points_by_quarter`, `quarter_scoring_summary`, and `meta` (providers/models, tokens, `provider_fallbacks`). |
| 7 | `correct_result` | `correction/engine.py` | Runs cross-section rules (`correction_mode`) + optional targeted progressive-cell re-read (`correction_verify`); refreshes derived scoring (`output_builder.refresh_derived_scoring`) in `apply` mode; sets `result.corrections` and `meta.correction_mode`. |
| 8 | `validate_result` | `validation/engine.py` | Runs selected validation plugins on the corrected result and computes `match_status` + `confidence` ([docs/PLUGINS.md](PLUGINS.md)). |

## Orientation Cascade (`orientation.py`)

Three deterministic-first layers keep upright portrait sheets free of extra latency/tokens:
1. **EXIF pixel transpose** (`normalize_exif_orientation`) writes a clean EXIF-free JPEG before isolation so OpenCV and VLMs share coordinates.
2. **Orientation-agnostic isolation** (`preprocessor.py`) scores both portrait and landscape aspect ratios along the sheet's long axis.
3. **On-demand 0°/90°/180°/270° check** (on `width > height`, `orientation_mode="always"`, or first `CROP_LAYOUT_INVALID` in `detect_sections`): sends a `max_side=768` thumbnail to the Decisions API primary (`gemini-decision-1` on `gemini` or `typesafe/jev-1.13` on `openrouter`) → escalates on missing key, error, confidence `< 0.80`, or geometry contradiction (`0`/`180` on landscape) to `orientation_fallback_provider` → then to `cropper.provider` (`prompts/orientation.py` + `resources/schemas/orientation.json` via `run_with_provider_fallback`) → rotates deterministically via `cv2.rotate`.

## Extraction Targets (`extractor.py`)

| Target | Image | Schema (`resources/schemas/`) | `max_tokens` | Notes |
|---|---|---|---|---|
| `header` | `header.png` | `header.json` | `1200` | Competition, teams, date, game info. |
| `team_a` / `team_b` | `team_a.png` / `team_b.png` | `team.json` | `4000` | Markdown parsed via `utils/team_markdown_parser.py` (JSON for `docstrange`). |
| `team_a_fouls` / `team_b_fouls` | `team_a_fouls.png` / `team_b_fouls.png` | `team_fouls.json` | `1200` | Per-quarter team fouls. |
| `progressive_score` | `progressive_score.png` | `progressive_score.json` | `6000` | Running score timeline and shooter numbers. |
| `footer` | `footer.png` | `footer.json` | `1500` | Referees, scorer, final score, signatures. |

`AGENTIC_MODE_SECTIONS` enables `agentic_mode` on `docstrange` for `team_a`, `team_b`, and `progressive_score`. `resources/schemas/__init__.py` (`load_schema(name, provider=...)`) adapts canonical schemas per provider (`interfaze`, `gemini`).

## Providers & Fallback (`providers/`)

All providers inherit from `ModelProvider` (`providers/base.py`) and are instantiated only via `create_provider` (`providers/__init__.py`):

| `ProviderType` | Class | Base | Env keys (checked in priority order, `PROVIDER_API_KEY_ENV_NAMES`) |
|---|---|---|---|
| `openrouter` | `OpenrouterProvider` | `HttpJsonProvider` | `OPENROUTER_API_KEY` |
| `gemini` | `GeminiProvider` | `HttpJsonProvider` | `GOOGLE_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_GENAI_API_KEY` |
| `glm` | `GlmProvider` | `HttpJsonProvider` | `GLM_API_KEY`, `ZAI_API_KEY` |
| `interfaze` | `InterfazeProvider` | `HttpJsonProvider` | `INTERFAZE_API_KEY`, `INTERFAZE_KEY` |
| `qubrid` | `QubridProvider` | `HttpJsonProvider` | `QUBRID_API_KEY` |
| `docstrange` | `DocstrangeProvider` | `ModelProvider` (`MAX_RETRIES = 3`) | `DOCSTRANGE_API_KEY` |

- **`HttpJsonProvider` (`providers/http_base.py`):** `TIMEOUT = 180s`, `MAX_ATTEMPTS = 4` (1 + 3 retries), exponential backoff (`1.0s` base, `20.0s` cap, `0.25` jitter) on retryable `ProviderError`s, including dropped connections (`PROVIDER_CONNECTION`) and non-JSON `2xx` bodies (`PROVIDER_SERVER_ERROR`). Provider bodies go to `details.response`, never to `message`.
- **`GeminiProvider` (`providers/gemini.py`):** strips optional `google/` prefix, maps `reasoning` to `generationConfig.thinkingConfig` (`thinkingLevel` on Gemini 3/4, `thinkingBudget` on 2.5), filters `thought` parts, raises `ProviderInvalidResponseError` on schema-constrained `MAX_TOKENS`, and adds `thoughtsTokenCount` to `completion_tokens`.
- **Fallback (`providers/fallback.py`, `run_with_provider_fallback`):** triggers only on exhausted `ProviderError` (never domain errors like `CROP_LAYOUT_INVALID`), re-adapts schema and `max_tokens >= 16000` reasoning floor, skips silently if fallback API key is missing, records `provider_fallback` warnings + actual provider/model usage, and raises `ProviderError` with both `primary_error` and `fallback_error` on dual failure.

## `PipelineConfig` & Core Env Vars (`config/pipeline_config.py`)

| Env var (or field) | Default (dev / Cloud Run) | Notes |
|---|---|---|
| `OCR_DEFAULT_CROPPER_PROVIDER` / `OCR_DEFAULT_CROPPER_MODEL` | `openrouter` / `google/gemini-3-flash-preview` (`gemini-3-flash-preview` on `gemini`) | `"google"` normalizes to `"gemini"`. |
| `OCR_DEFAULT_EXTRACTOR_PROVIDER` / `OCR_DEFAULT_EXTRACTOR_MODEL` | `openrouter` / `google/gemini-4-carbon` (`nanonets-ocr-3` on `docstrange`) | `"google"` normalizes to `"gemini"`. |
| `OCR_DEFAULT_EXTRACTOR_REASONING` | `{"effort":"low","exclude":true}` (`openrouter`+carbon) / `{"effort":"low"}` (`gemini` 3/4) | JSON object, effort (`max`..`none`), or `off`/`false`/`disabled`. |
| `OCR_FALLBACK_PROVIDER` | `None` (`openrouter` on Cloud Run) | Per-call fallback on exhausted `ProviderError` (`"off"`/`"none"` disables). |
| `OCR_FALLBACK_CROPPER_PROVIDER` / `OCR_FALLBACK_CROPPER_MODEL` | Inherits `OCR_FALLBACK_PROVIDER` / auto-mapped | Maps `gemini-*` ↔ `google/gemini-*` when model omitted. |
| `OCR_FALLBACK_EXTRACTOR_PROVIDER` / `OCR_FALLBACK_EXTRACTOR_MODEL` / `OCR_FALLBACK_EXTRACTOR_REASONING` | Inherits / auto-mapped / auto-derived | Per-section extractor fallback with schema re-adaptation. |
| `OCR_ORIENTATION_ENABLED` / `OCR_ORIENTATION_MODE` | `true` / `on_demand` | Modes: `on_demand`, `always`, `off`. |
| `OCR_ORIENTATION_PROVIDER` / `OCR_ORIENTATION_MODEL` | `openrouter` (`gemini` on Cloud Run) / `typesafe/jev-1.13` (`gemini-decision-1`) | Decisions API backend or `cropper` direct LLM fallback. |
| `OCR_ORIENTATION_FALLBACK_PROVIDER` / `OCR_ORIENTATION_FALLBACK_MODEL` | Inherits `OCR_FALLBACK_PROVIDER` when different | Secondary Decisions API tried before escalating to `cropper.provider`. |
| `OCR_ORIENTATION_CONFIDENCE_THRESHOLD` | `0.80` | Minimum confidence in `[0.0, 1.0]` before escalating. |
| `OCR_CORRECTION_MODE` / `OCR_CORRECTION_VERIFY` | `apply` / `true` | Modes: `apply`, `suggest`, `off`. Overridden per run via `options` or CLI flags. |
| Config-only fields | `extractor_max_workers=7`, `section_overrides={}`, `grid_removal=False`, `gamma=0.7`, `validation_plugins=None` | Set via `PipelineConfig` / `SectionOverride` or API `options`. |

## Cross-Section Correction (`correction/`)

`CorrectionEngine` (`correction/engine.py`) runs 9 ordered `CorrectionRule`s (`default_rules()` in `correction/rules.py` + `correction/progressive_rules.py`, helpers in `correction/evidence.py`):

| # | Rule | What it infers & confidence |
|---|---|---|
| 1 | `final_score_consensus` | Sets missing/outvoted `footer.final_score.<team>` from reading, quarter sum, last progressive mark, and player-points sum (≥ 2 sources, strict majority → `high`). |
| 2 | `quarter_from_final_score` | Fills one missing regulation quarter as final minus other periods, confirmed by progressive marks or player-points sum (`high`). |
| 3 | `winner_from_final_score` | Sets missing/wrong `footer.winner` to higher-scoring team when final scores are confirmed by another section (`high`). |
| 4 | `roster_number_from_progressive` | Links an unlisted progressive number to the unique zero-mark roster player with matching points and null/1-digit-different number (≥ 2 marks fix `players[i].number`; 1 mark fixes event `player_number`). |
| 5 | `box_score_from_progressive` | When progressive matches footer with unique roster attribution, replaces `points` for the smallest unique mismatched player set (or fills empty points table). |
| 6 | `progressive_running_score_from_neighbors` | Repairs single-mark step breaks (1–3 pts) fitting footer: `high` if one fit also matches a consistent box score, else `medium` (1 fit) or `low` (2–5 fits). |
| 7 | `progressive_player_from_box_score` | Reassigns unreadable/over-credited marks per shot value when box score and progressive agree with final (`high` if unique, else `low` alternatives). Skips teams with unlisted roster numbers. |
| 8 | `progressive_missing_mark_from_box_score` | Never written (`medium` 1 fit / `low` 2–5): suggests inserting one mark (`evidence.operation = "insert_mark"`) that reconciles steps, footer, and box score. |
| 9 | `entered_from_activity` | Sets `entered=True` for players with table points, progressive marks (unique number), or personal (`P*`) fouls (`high`). |

- **Record & modes:** `result.corrections[]` items carry `{rule, field, original, corrected, applied, confidence (high|medium|low), message, evidence}`. Only `high` findings are written (`applied: true`) in `apply` mode (and emit `low` `auto_correction` warnings via `core_applied_corrections`); `suggest` leaves data untouched; `off` skips all rules.
- **Rule isolation:** Each rule mutates a deep copy kept only when it returns normally with ≥ 1 `high` finding; exceptions become `correction_rule_error` trace warnings without partial writes.
- **Targeted re-read (`correction/verification.py`, `correction_verify=True`):** When a team's `medium`/`low` progressive alternatives (`evidence.operation` in `set_running_score`, `set_player_number`, `insert_mark`, up to 6/team) each reconcile the team alone, at most one `Extractor.read_progressive_cells` call (`progressive_cells` schema, `max_tokens=1500`) reads only the touched cells on `progressive_score.png` without hinting candidates.
  - A single agreeing alternative becomes `high` (with `evidence.verification`), drops the team's other alternatives, and triggers one follow-up `default_rules()` pass (`evidence.after_reread: true`, no extra LLM call) so dependent rules like `box_score_from_progressive` can act.
  - Zero/multiple agreements or call failures (`correction_verification_error` trace warning) leave suggestions unchanged. When called, `meta.correction_verification`, token totals, and `meta.provider_fallbacks` are updated; `correct_result` trace reports `verified_cells` and `resolved_by_reread`.

## Tracing, Artifacts & Exceptions

- **`ArtifactStore` / `RunTracer` (`artifacts.py`, `tracing.py`, `types.py`):** `OcrToolbox._step` wraps every step in `with tracer.step(...) as trace:` recording timings, artifacts, warnings, token usage, and writing `trace.json` immediately on failure.
- **Typed error hierarchy (`exceptions.py`, `.to_dict()` → HTTP `422` in API):** `OcrEngineError` → `ConfigurationError`, `InputError`, `PipelineError` (`CroppingError`, `ExtractionError`), `ProviderError` (non-retryable: `ProviderAuthError`, `ProviderInvalidResponseError`; retryable: `ProviderRateLimitError`, `ProviderTimeoutError`, `ProviderServerError`, `ProviderConnectionError`), `ValidationEngineError`.
  - `ConfigurationError` is also a `ValueError`; codes are `CONFIG_MISSING_API_KEY`, `CONFIG_INVALID_PROVIDER`, and `CONFIG_INVALID_OPTION` (default).
  - `InputError` (`INPUT_IMAGE_UNREADABLE`) reports images that cannot be decoded in `preprocess_sheet`.
- **Unreadable sections:** when a provider does not return JSON for a section (for example, output cut by a token limit), `Extractor` raises `ProviderInvalidResponseError` with `details.section` and `details.model`. The fallback provider is tried first; otherwise the run fails instead of completing with empty fields.

## Invariants & Extension Recipes

- **Invariants:** Never import `api`/`cli`/`mcp`/FastAPI/Supabase; never bypass `create_provider` or `PROVIDER_API_KEY_ENV_NAMES`; never write runtime outputs under `packages/`; keep public contracts as dataclasses (no Pydantic).
- **Add a `PipelineConfig` option:** Add typed field + env resolver in `packages/core-engine/src/ocr_engine_core/config/pipeline_config.py`, wire `packages/api/src/ocr_engine_api/pipeline_options.py` (and CLI flags if applicable), update `.env.example` and this doc.
- **Add a pipeline phase:** Implement in `ocr_engine_core`, wrap via `OcrToolbox._step` emitting `step_start`/`step_complete`, wire `run_full_pipeline` and `_PIPELINE_STEPS` (`pipeline.py`), test in `tests/test_toolbox.py`.
- **Add a provider:** Subclass `HttpJsonProvider` (or `ModelProvider`) in `providers/`, register in `providers/__init__.py` and `providers/base.py`, add keys to `PROVIDER_API_KEY_ENV_NAMES` (`utils/image_utils.py`), mirror the name in `config/pipeline_config.py` (`_PROVIDER_TYPES` and a `<provider>_api_key` field), `packages/api/src/ocr_engine_api/schemas.py` (`ProviderName`) and the CLI `--provider` choices (enforced by `tests/test_guardrails.py`; see the `add-model-provider` skill), test in `tests/test_core_contracts.py` and `tests/test_provider_http_base.py`.
- **Add a correction rule:** Subclass `CorrectionRule`, mutate only `high` findings (set `evidence.operation` on re-readable suggestions), register in `default_rules()`, cover applied/suggested/ambiguous cases in `tests/test_correction.py`.
