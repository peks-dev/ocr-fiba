[← Codebase Guide](../CODEBASE-GUIDE.md) | [← Previous: Repository Map](repository-map.md) | [Next: API, Auth & Supabase →](api-and-auth.md)

# Core Pipeline

**`packages/core-engine` (`ocr_engine_core`) is the pure OCR domain library.** It owns sheet preprocessing, section cropping, enhancement, provider extraction, output normalization, deterministic validation, confidence scoring, run tracing, and filesystem artifact layout.

## Orchestrator split: `OcrToolbox` vs `FibaOcrPipeline`

`OcrToolbox` (`toolbox.py`) and `FibaOcrPipeline` (`pipeline.py`) share the same underlying steps, with distinct responsibilities:

| Entry point | Primary caller | Behavior |
|---|---|---|
| `OcrToolbox(config)` | `packages/api` (`RunExecutor`) and atomic/agent callers | Exposes each phase as an independent method returning `ToolResult`, plus `run_full_pipeline(...)` with optional `progress_callback` and `RunTracer`. |
| `FibaOcrPipeline(config)` | `packages/cli` (`ocr-run`, `ocr-dataset`) | Wraps `OcrToolbox.run_full_pipeline`, prints `_PIPELINE_STEPS` progress (`[i/7]`) to `stderr`, exposes `last_context` and `total_usage`, and provides `save_result`. |

**Placement rule:** Do not invoke `Cropper`, `Extractor`, or `ValidationEngine` ad hoc from downstream callers. Route through `OcrToolbox` (or `FibaOcrPipeline` for CLI progress) so tracing, artifact layout, and `ToolResult` contracts stay consistent.

---

## Eight-phase execution flow

`OcrToolbox.run_full_pipeline` executes eight ordered steps:

```text
1. preprocess_sheet    -> image_utils.normalize_exif_orientation() + preprocessor.preprocess_sheet()
                          + orientation.detect_and_fix_orientation()
                          Normalizes EXIF into real pixels, isolates & perspective-corrects portrait
                          or landscape sheets to <stem>-recortada.jpg (or falls back to <stem>-exif.jpg
                          with meta.preprocess_fallback = True on ValueError), and runs on-demand
                          0/90/180/270 rotation when width > height (or orientation_mode="always").

2. detect_sections     -> Cropper.detect_and_crop_sections()
                          Detects 5 regions (header, team_a, team_b, progressive_score, footer)
                          with CROPPING_PROMPT + "cropping" schema; enforces MIN_CROP_DIM_PX = 16;
                          writes boxes.json + <section>.png. In on_demand mode, recovers from
                          180° upside-down sheets via a single orientation check + retry on
                          CROP_LAYOUT_INVALID (writing outside-dir inputs to <stem>-oriented.jpg).

3. crop_team_fouls     -> Cropper.detect_and_crop_team_fouls()
                          Sub-crops team_a_fouls.png and team_b_fouls.png using
                          TEAM_FOULS_CROPPING_PROMPT + "team_fouls_cropping" schema;
                          writes fouls_boxes.json.

4. enhance_sections    -> enhancer.enhance_sections()
                          Applies gamma correction (default 0.7) + CLAHE, optional progressive_score
                          grid removal (False/"off", "inpaint", "handwriting"), and dense upscaling.

5. extract_sections    -> Extractor.extract_all_sections()
                          Extracts 7 TARGETS in parallel (extractor_max_workers=7) using default
                          or per-section SectionOverride providers; tracks TokenUsage.

6. build_final_output  -> output_builder.build_final_output()
                          Normalizes strings/diacritics, judge names, foul/entry flags, canonical
                          three_point counts, running-score points, independent per-team periods,
                          per-player points_by_quarter & quarter_scoring_summary (quarter_breakdown.py),
                          and attaches meta (cropper, extractor, total_tokens, fallback).

7. correct_result      -> CorrectionEngine.correct()
                          Infers missing/misread fields from sections that agree with each other
                          (correction_mode: apply | suggest | off), records result.corrections,
                          and in apply mode recomputes periods and quarter scoring
                          (output_builder.refresh_derived_scoring). With correction_verify, one
                          Extractor.read_progressive_cells call may settle progressive alternatives.

8. validate_result     -> ValidationEngine.validate()
                          Runs selected plugins on the corrected result, attaches plugin-tagged
                          validation_warnings, computes match_status and weighted confidence.
```

---

## Orientation normalization and on-demand rotation (`orientation.py`)

To support rotated phone/camera photos without adding latency or token cost to already upright portrait sheets, orientation handling runs in three deterministic-first layers:

1. **EXIF pixel normalization (`utils/image_utils.py`):** `normalize_exif_orientation` applies `PIL.ImageOps.exif_transpose` and writes a clean EXIF-free JPEG before sheet isolation so OpenCV and downstream VLMs always share the same coordinate space (including on `preprocess_fallback`).
2. **Orientation-agnostic sheet isolation (`preprocessor.py`):** `_score_sheet_candidate` scores both portrait (`1.32`) and landscape (`1 / 1.32`) aspect ratios and evaluates margins along the sheet's long axis (`left`/`right` for landscape, `top`/`bottom` for portrait).
3. **On-demand 0°/90°/180°/270° classification + deterministic rotation (`orientation.py`):**
   - Triggered in `preprocess_sheet` when `width > height` (or `orientation_mode="always"`), or once inside `detect_sections` when `CROP_LAYOUT_INVALID` is raised and orientation was not yet checked (covering 180° upside-down portrait photos).
   - Creates a temporary JPEG thumbnail (`max_side=768`) and queries the configured Decisions API primary: Google `gemini-decision-1` (`POST https://generativelanguage.googleapis.com/v1beta/decisions`) when `orientation_provider="gemini"`, or `typesafe/jev-1.13` (`POST https://openrouter.ai/api/alpha/decisions`) when `orientation_provider="openrouter"`.
   - Cascades cleanly when a decision provider is missing its key, errors/times out, returns confidence below `orientation_confidence_threshold` (`0.80`), or contradicts geometry (`0`/`180` on a landscape sheet): first tries `orientation_fallback_provider` (if configured with an API key), then escalates to `cropper.provider.structured_completion` (`prompts/orientation.py` + `resources/schemas/orientation.json`, wrapped with `run_with_provider_fallback` for automatic fallback to `cropper.fallback_provider` on `ProviderError`).
   - Applies physical rotation deterministically with `cv2.rotate` (`rotate_image_cw`), records structured `provider_fallback` warnings when fallback runs, and attributes orientation provider/model usage into step traces and `total_usage`.

---

## Extraction targets and section schemas

`Extractor` (`extractor.py`) runs over seven `TARGETS` defined in `TARGETS`:

| Target | Image file | Schema (`resources/schemas/`) | Default `max_tokens` | Notes |
|---|---|---|---|---|
| `header` | `header.png` | `header.json` | `1200` | Competition, teams, date, game info. |
| `team_a` | `team_a.png` | `team.json` | `4000` | Markdown parsed via `team_markdown_parser` (JSON for `docstrange`). |
| `team_b` | `team_b.png` | `team.json` | `4000` | Markdown parsed via `team_markdown_parser` (JSON for `docstrange`). |
| `team_a_fouls` | `team_a_fouls.png` | `team_fouls.json` | `1200` | Team A per-quarter fouls. |
| `team_b_fouls` | `team_b_fouls.png` | `team_fouls.json` | `1200` | Team B per-quarter fouls. |
| `progressive_score` | `progressive_score.png` | `progressive_score.json` | `6000` | Running score timeline and shooter numbers. |
| `footer` | `footer.png` | `footer.json` | `1500` | Referees, scorer, final score, signatures. |

Special `Extractor` rules:
- **Reasoning token headroom:** If the resolved provider has a truthy `reasoning` setting, `_extract_section` enforces `max_tokens >= 16000` so reasoning tokens do not truncate output.
- **Agentic mode:** `AGENTIC_MODE_SECTIONS` enables `agentic_mode` on `docstrange` for `team_a`, `team_b`, and `progressive_score` when the provider supports it.
- **Schema adaptation:** `resources/schemas/__init__.py` (`load_schema(name, provider=...)`) adapts canonical schemas when provider-specific formatting is required (for example, `interfaze` or `gemini`).

---

## Configuration (`PipelineConfig` and `SectionOverride`)

`config/pipeline_config.py` is the dataclass source of truth for model selection, enhancement, validation, and API key resolution:

| Field / Concept | Default / Resolution | Relevant env vars |
|---|---|---|
| `cropper_provider` / `cropper_model` | `resolve_default_cropper()` → `"openrouter"` / `"google/gemini-3-flash-preview"` (or `"gemini-3-flash-preview"` when `"gemini"`) | `OCR_DEFAULT_CROPPER_PROVIDER`, `OCR_DEFAULT_CROPPER_MODEL` |
| `extractor_provider` / `extractor_model` | `resolve_default_extractor()` → `"openrouter"` / `"google/gemini-4-carbon"` (or `"nanonets-ocr-3"` when `docstrange`) | `OCR_DEFAULT_EXTRACTOR_PROVIDER`, `OCR_DEFAULT_EXTRACTOR_MODEL` |
| `extractor_reasoning` | `resolve_default_extractor_reasoning()` → `{"effort": "low", "exclude": True}` for `openrouter` + `google/gemini-4-carbon`, `{"effort": "low"}` for `gemini` + Gemini 3/4, else `None` | `OCR_DEFAULT_EXTRACTOR_REASONING` (JSON object, effort level `max`..`none`, or `off`/`false`/`disabled`) |
| `extractor_max_workers` | `7` | Configured via `PipelineConfig` |
| `section_overrides` | `{}` (`dict[str, SectionOverride]`) | Per-section `provider`, `model`, `reasoning`, `max_tokens` |
| `grid_removal` | `False` (`False`/`"off"`, `"inpaint"`, `"handwriting"`) | Configured via `PipelineConfig` |
| `gamma` | `0.7` (`None` or `1.0` disables) | Configured via `PipelineConfig` |
| `orientation_enabled` / `orientation_mode` | `True` / `"on_demand"` (`"on_demand"`, `"always"`, `"off"`) | `OCR_ORIENTATION_ENABLED`, `OCR_ORIENTATION_MODE` |
| `orientation_provider` / `orientation_model` | `"openrouter"` (`"openrouter"` \| `"gemini"` \| `"cropper"`) / `"typesafe/jev-1.13"` (`"gemini-decision-1"` when `"gemini"`) | `OCR_ORIENTATION_PROVIDER`, `OCR_ORIENTATION_MODEL` |
| `orientation_fallback_provider` / `orientation_fallback_model` | Inherits `fallback_provider` when decision provider differs | `OCR_ORIENTATION_FALLBACK_PROVIDER`, `OCR_ORIENTATION_FALLBACK_MODEL` |
| `orientation_confidence_threshold` / `orientation_fallback_to_cropper` | `0.80` (`[0.0, 1.0]`) / `True` | `OCR_ORIENTATION_CONFIDENCE_THRESHOLD` |
| `fallback_provider` | `None` (`"openrouter"` \| `"gemini"` \| ... or `None`) | `OCR_FALLBACK_PROVIDER` |
| `fallback_cropper_provider` / `fallback_cropper_model` | Inherits `fallback_provider` / auto-mapped slug | `OCR_FALLBACK_CROPPER_PROVIDER`, `OCR_FALLBACK_CROPPER_MODEL` |
| `fallback_extractor_provider` / `fallback_extractor_model` / `fallback_extractor_reasoning` | Inherits `fallback_provider` / auto-mapped slug / auto-derived | `OCR_FALLBACK_EXTRACTOR_PROVIDER`, `OCR_FALLBACK_EXTRACTOR_MODEL`, `OCR_FALLBACK_EXTRACTOR_REASONING` |
| `validation_plugins` | `None` (core category default) or `"all"` or `list[str]` | Configured via `PipelineConfig` |
| `correction_mode` | `resolve_correction_mode()` → `"apply"` (`"apply"`, `"suggest"`, `"off"`) | `OCR_CORRECTION_MODE` |
| `correction_verify` | `resolve_correction_verify()` → `True` | `OCR_CORRECTION_VERIFY` |

**To add a new pipeline option:**
1. Add a typed field (with default and env-var comment) to `PipelineConfig` or `SectionOverride`.
2. Update env resolution helpers in `config/pipeline_config.py` if configurable via environment.
3. Wire API option parsing (`packages/api/src/ocr_engine_api/pipeline_options.py`) and `.env.example` if exposed externally.

---

## Providers (`providers/`)

All providers inherit from `ModelProvider` (`providers/base.py`) and are instantiated solely through `create_provider` (`providers/__init__.py`):

| `ProviderType` | Class | Transport base | Candidate key env vars (in priority order) |
|---|---|---|---|
| `"openrouter"` | `OpenrouterProvider` | `HttpJsonProvider` | `OPENROUTER_API_KEY` |
| `"gemini"` | `GeminiProvider` | `HttpJsonProvider` | `GOOGLE_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_GENAI_API_KEY` |
| `"glm"` | `GlmProvider` | `HttpJsonProvider` | `GLM_API_KEY`, `ZAI_API_KEY` |
| `"interfaze"` | `InterfazeProvider` | `HttpJsonProvider` | `INTERFAZE_API_KEY`, `INTERFAZE_KEY` |
| `"qubrid"` | `QubridProvider` | `HttpJsonProvider` | `QUBRID_API_KEY` |
| `"docstrange"` | `DocstrangeProvider` | `ModelProvider` (direct, `MAX_RETRIES = 3`) | `DOCSTRANGE_API_KEY` |

`HttpJsonProvider` (`providers/http_base.py`) standardizes `TIMEOUT = 180s`, `MAX_ATTEMPTS = 4` (1 initial attempt + up to 3 retries), and exponential backoff (`1.0s` base, `20.0s` cap, `0.25` jitter) for retryable `ProviderError`s. `GeminiProvider` (`providers/gemini.py`) also strips an optional `google/` model prefix, maps `reasoning` and model family to `generationConfig.thinkingConfig` (`thinkingLevel` on Gemini 3/4, `thinkingBudget` on Gemini 2.5) with safe `maxOutputTokens` floors, filters `thought` parts, raises `ProviderInvalidResponseError` on schema-constrained `MAX_TOKENS` truncation, and includes `thoughtsTokenCount` in `completion_tokens`.

`run_with_provider_fallback` (`providers/fallback.py`) wraps individual `ModelProvider` calls (`detect_sections`, each `crop_team_fouls` call, each section in `extract_sections`, and `orientation` LLM fallback): only exhausted `ProviderError`s trigger fallback (never domain/layout/validation errors such as `CROP_LAYOUT_INVALID`), schemas and `max_tokens >= 16000` reasoning floors are re-resolved for the fallback provider, structured `provider_fallback` warnings and actual provider/model usage are recorded on `StepTrace`, missing fallback API keys disable fallback gracefully, and dual failures raise `ProviderError` with both `primary_error` and `fallback_error` details.

**To add a new provider:**
1. Subclass `HttpJsonProvider` (or `ModelProvider` if non-standard HTTP) in `providers/<name>.py`.
2. Register the `ProviderType` literal and branch in `providers/__init__.py` (`create_provider`) and `DetectorName` in `providers/base.py`.
3. Add its canonical env var tuple to `PROVIDER_API_KEY_ENV_NAMES` in `utils/image_utils.py` and key resolution in `PipelineConfig`.
4. Add contract tests in `tests/test_core_contracts.py` (and `tests/test_provider_http_base.py` if using `HttpJsonProvider`).

---

## Cross-section correction (`correction/`)

`CorrectionEngine` (`correction/engine.py`) runs the ordered `CorrectionRule`s from `correction/rules.py` (`default_rules()`) between output building and validation. Rule list, conditions, and the `result.corrections[]` record shape are canonical in [DOCS.md § Core Pipeline & Validation](../../DOCS.md#core-pipeline--validation).

- **Modules:** `base.py` (`Correction`, `CorrectionRule`), `evidence.py` (read-only accessors and agreement checks such as `progressive_matches_footer`, `scores_fit_footer`, `players_match_progressive`), `rules.py` (footer and player-row rules + `default_rules()`), `progressive_rules.py` (progressive-score repairs), `verification.py` (targeted cell re-read), `engine.py`.
- **Principle and confidence:** a finding is `high` only when sections that agree with each other (footer sums, a progressive score that matches the footer, a box score that adds up to the final score) leave exactly one answer; `medium` is a single candidate those sections cannot confirm; `low` is one of up to 5 alternatives. Unresolved inconsistencies keep their validation warnings.
- **Order:** footer totals (`final_score_consensus`, `quarter_from_final_score`, `winner_from_final_score`), then roster identity and box score (`roster_number_from_progressive`, `box_score_from_progressive`), then progressive repairs (`progressive_running_score_from_neighbors`, `progressive_player_from_box_score`, `progressive_missing_mark_from_box_score`), then `entered_from_activity`.
- **Modes:** `apply` writes `high` findings (originals kept in `corrections`, `applied: true`), lists the rest with `applied: false`, and calls `output_builder.refresh_derived_scoring` when something was written; `suggest` returns the input untouched with every finding `applied: false`; `off` runs no rules. Every mode sets `corrections` and `meta.correction_mode`.
- **Rule contract and isolation:** a rule writes into the result only the findings it reports as `high`. Each rule runs on a deep copy that the engine keeps only when the rule returns normally with at least one `high` finding, so failing or suggestion-only rules leave no changes; exceptions become `correction_rule_error` trace warnings.
- **Targeted re-read:** `CorrectionEngine.correct(data, cell_reader=...)` passes the post-rule working copy to `verify_with_reread`. A team qualifies when its suggestions carry `evidence.operation` (`set_running_score`, `set_player_number`, `insert_mark`) and each one, applied alone, reconciles the team. The toolbox builds the reader (`OcrToolbox._progressive_cell_reader`) only when `correction_verify` is on and `progressive_score.png` exists, calls `Extractor.read_progressive_cells` (prompt `build_progressive_cells_prompt`, schema `progressive_cells`), and adds the call's usage to the step and to `result.meta`. When the re-read settles an alternative, `CorrectionEngine._follow_up` runs `default_rules()` once more over the repaired copy, because rules ordered before the re-read (`box_score_from_progressive`, `roster_number_from_progressive`) skip a progressive score with broken steps. Findings already listed (same `rule`, `field`, `corrected`) are dropped, a `high` repeat replaces the suggestion it confirms, new findings get `evidence.after_reread: true`, and repeated rule errors are skipped. Tests use a fake reader, so no provider is called.
- **To add a rule:** subclass `CorrectionRule`, return one `Correction` per finding (dotted `field` path matching validation warning paths) with the right `confidence`, write data only for `high` findings (give suggestions an `evidence.operation` if the re-read should be able to settle them), insert it in `default_rules()` at the right position, document it in `DOCS.md`, and cover the applied, suggested, and ambiguous cases in `tests/test_correction.py`.

---

## Validation plugins and confidence (`validation/`)

Built-in plugins auto-register on import of `validation/plugins/__init__.py`. There are **14 registered plugins** across two `ValidationPlugin.category` values:

| Category | Constant | Included when `validation_plugins=None`? | Registered plugins |
|---|---|---|---|
| Core consistency & cross-checks | `CATEGORY_CORE` (`"core"`) | **Yes (12 plugins run by default)** | `core_quarter_sums`, `core_duplicate_numbers`, `core_ghost_players`, `core_progressive_vs_final`, `core_player_vs_progressive`, `core_progressive_sequence`, `core_entry_and_fouls_consistency`, `core_illegible_marks`, `core_preprocess_fallback`, `core_applied_corrections` (`plugins/core.py`), plus `referee_player_points_sum`, `referee_winner_consistency` (`plugins/referee.py`). |
| FIBA sport rules | `CATEGORY_SPORT_RULES` (`"sport_rules"`) | No (opt-in by name or `"all"`) | `fiba_player_fouls`, `fiba_team_fouls` (`plugins/fiba_rules.py`). |

### Status and confidence computation (`validation/base.py`)

- **`determine_match_status(warnings)`:**
  - Any `"critical"` warning → `"error"`
  - Else any `"high"` or `"medium"` warning → `"needs_review"`
  - Else (no warnings or only `"low"`) → `"success"`
- **`compute_confidence(data, warnings, match_status)`:**
  - Starts each section at `1.0` with section weights: `header` (`0.10`), `team_a` (`0.25`), `team_b` (`0.25`), `progressive_score` (`0.25`), `footer` (`0.15`).
  - Subtracts per-warning severity penalties (`critical`: `0.40`, `high`: `0.20`, `medium`: `0.10`, `low`: `0.03`) from the targeted section (or `0.25 * penalty` across all sections when `field` has no section prefix), plus `0.5 * penalty` to coupled sections for `player_progressive_mismatch`, `player_shot_breakdown_mismatch`, `ghost_player`, and `progressive_quarter_mismatch`.
  - Clamps section scores to `[0.0, 1.0]`, computes weighted sum, caps global `score` at `0.49` when `match_status == "error"` and `0.89` when `match_status == "needs_review"`.
  - Assigns `level`: `"low"` (`error` or `score < 0.70`), `"medium"` (`needs_review` or `score < 0.90`), or `"high"`.
- **Exception resilience:** `ValidationEngine.validate` catches unexpected plugin exceptions and records a `"medium"` `"plugin_error"` warning rather than crashing the pipeline.

---

## Run layout, artifacts, and tracing (`types.py`, `artifacts.py`, `tracing.py`)

- **`RunContext.create_run`** (`use_run_layout=True`) creates:
  - `runs/<run_id>/input/` — copy of input image (`ArtifactStore.copy_input()`)
  - `runs/<run_id>/artifacts/` — `output_dir` and `artifacts_dir` (preprocessed sheet, `boxes.json`, `fouls_boxes.json`, section PNGs, enhanced PNGs)
  - `runs/<run_id>/raw/` — directory created for optional raw payload debugging
  - `runs/<run_id>/trace.json` — `RunTracer.write()` output (`steps`, `run_artifacts`, `total_usage`, `result_summary`, ISO timestamps, `duration_ms`)
  - `runs/<run_id>/result.json` — `ArtifactStore.write_result()` final JSON
- **`RunTracer.step`:** Context manager (`with tracer.step(name, section=..., input=...) as trace:`) that records start/finish timestamps, catches exceptions via `trace.fail(...)`, and writes `trace.json` immediately on failure.

---

## Typed error hierarchy (`exceptions.py`)

Every domain failure extends `OcrEngineError` and serializes cleanly via `.to_dict()` (`code`, `message`, `retryable`, optional `phase`, `provider`, `details`) so `packages/api` can translate it to HTTP `422` via `engine_error_response`:

- `ConfigurationError` (`phase="configuration"`, `retryable=False`)
- `InputError` (`phase="input"`, `retryable=False`)
- `PipelineError` → `CroppingError` (`phase="cropping"`), `ExtractionError` (`phase="extraction"`)
- `ProviderError` (`phase="provider"`):
  - Non-retryable: `ProviderAuthError`, `ProviderInvalidResponseError`
  - Retryable (`retryable=True`): `ProviderRateLimitError`, `ProviderTimeoutError`, `ProviderServerError`, `ProviderConnectionError`
- `ValidationEngineError` (`phase="validation"`, `retryable=False`)

---

## Core invariants and change checklist

### Invariants
- **NEVER** import `ocr_engine_api`, `ocr_engine_cli`, `ocr_engine_mcp`, or web/DB SDKs inside `ocr_engine_core`.
- **NEVER** write runtime artifacts inside `packages/` or `outputs/` when `use_run_layout=True`.
- **NEVER** bypass `create_provider` or `PROVIDER_API_KEY_ENV_NAMES` for ad hoc model calls or key lookups.
- **ALWAYS** keep public contracts typed using dataclasses in `types.py` and `config/pipeline_config.py` (no Pydantic in core).

### Core-engine change checklist
- [ ] Pure-Python boundary preserved (`ocr_engine_core` imports zero adapter packages).
- [ ] New pipeline phases exposed on `OcrToolbox` and wrapped in `RunTracer.step(...)`.
- [ ] New `PipelineConfig` options documented in field comments and `.env.example`.
- [ ] Relevant core tests pass: `uv run pytest tests/test_core_contracts.py tests/test_toolbox.py tests/test_validation_confidence.py tests/test_quarter_breakdown.py tests/test_correction.py tests/test_provider_http_base.py`.

---

[← Previous: Repository Map](repository-map.md) | [Next: API, Auth & Supabase →](api-and-auth.md)
