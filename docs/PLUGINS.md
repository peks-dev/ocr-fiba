# Validation Plugins & Confidence (`core-engine/validation/`)

**Deterministic basketball-domain checks run after cross-section correction to produce `validation_warnings`, `match_status`, and a weighted `confidence` score.**

Source directory: `packages/core-engine/src/ocr_engine_core/validation/` (`engine.py`, `base.py`, `registry.py`, `plugins/`).

## Plugin Selection & Resilience (`engine.py`, `registry.py`)

- Built-in plugins auto-register on import of `packages/core-engine/src/ocr_engine_core/validation/plugins/__init__.py`.
- `ValidationEngine(plugins=...)` accepts:
  - `None` (default): all **12 `CATEGORY_CORE`** plugins.
  - `"all"`: all **14 registered** plugins (`core` + `sport_rules`).
  - `list[str]`: explicit plugin names (raises `ValueError` on unknown names).
- **Warning contract (`base.py`):** `create_warning(warning_type, severity, message, field=None, details=None)` where `severity` ∈ `{low, medium, high, critical}`; `ValidationEngine.validate` tags every warning with `"plugin": plugin.name`.
- **Exception isolation:** Any uncaught plugin exception is caught by `ValidationEngine.validate` and recorded as a `"medium"` `"plugin_error"` warning instead of crashing the pipeline.

## Registered Plugins (14)

| Plugin `name` | Category | Default | Module (`validation/plugins/`) | What it checks |
|---|---|---|---|---|
| `core_quarter_sums` | `core` | Yes | `core.py` | Sum of quarter scores matches team final score. |
| `core_duplicate_numbers` | `core` | Yes | `core.py` | No duplicate jersey numbers within a team. |
| `core_ghost_players` | `core` | Yes | `core.py` | Scoring players in progressive score exist in the team roster. |
| `core_progressive_vs_final` | `core` | Yes | `core.py` | Last progressive score matches team final score. |
| `core_player_vs_progressive` | `core` | Yes | `core.py` | Per-player points and shot breakdown match progressive events. |
| `core_progressive_sequence` | `core` | Yes | `core.py` | Progressive score increases monotonically by 1..3 and hits quarter scores. |
| `core_entry_and_fouls_consistency` | `core` | Yes | `core.py` | Player entry marks and foul totals are consistent with activity. |
| `core_illegible_marks` | `core` | Yes | `core.py` | Reports cells explicitly classified as illegible by the extractor. |
| `core_preprocess_fallback` | `core` | Yes | `core.py` | Reports when sheet isolation fell back to the uncropped EXIF image. |
| `core_applied_corrections` | `core` | Yes | `core.py` | Emits one `low` `auto_correction` warning per applied correction (reconciled sheets can end `success`). |
| `referee_player_points_sum` | `core` | Yes | `referee.py` | Sum of player table points matches team final score. |
| `referee_winner_consistency` | `core` | Yes | `referee.py` | Declared winner matches the higher-scoring team. |
| `fiba_player_fouls` | `sport_rules` | Opt-in | `fiba_rules.py` | No player exceeds 5 personal fouls (FIBA rule). |
| `fiba_team_fouls` | `sport_rules` | Opt-in | `fiba_rules.py` | No team exceeds 4 team fouls per quarter (FIBA rule). |

## Match Status & Confidence Model (`base.py`)

- **`determine_match_status(warnings)`:** any `critical` → `"error"`; else any `high` or `medium` → `"needs_review"`; else (none or `low`-only) → `"success"`.
- **`compute_confidence(data, warnings, match_status)`** returns `{score, level, sections, warning_counts}`:
  - **Section weights:** `header` (`0.10`), `team_a` (`0.25`), `team_b` (`0.25`), `progressive_score` (`0.25`), `footer` (`0.15`), each starting at `1.0`.
  - **Severity penalties:** `critical` (`0.40`), `high` (`0.20`), `medium` (`0.10`), `low` (`0.03`), subtracted from the section matching `warning["field"]` prefix (or `0.25 * penalty` across all sections when unprefixed).
  - **Coupled half-penalties (`0.5 * penalty`):** `player_progressive_mismatch`, `player_shot_breakdown_mismatch`, and `progressive_quarter_mismatch` also penalize `progressive_score`; `ghost_player` also penalizes `details["team"]`.
  - **Clamping, caps & levels:** Each section clamps to `[0.0, 1.0]`. Global weighted score is capped at `0.49` (`error`) and `0.89` (`needs_review`). `level` is `"low"` (`error` or `score < 0.70`), `"medium"` (`needs_review` or `score < 0.90`), else `"high"`.

## Adding a Plugin

1. Subclass `ValidationPlugin` (`name`, `description`, `category`, `validate(data)`) under `packages/core-engine/src/ocr_engine_core/validation/plugins/`.
2. Emit warnings with `create_warning(...)` using dotted `field` prefixes (`header.*`, `team_a.*`, `team_b.*`, `progressive_score.*`, `footer.*`) so section confidence attributes cleanly.
3. Import and `register(...)` it in `packages/core-engine/src/ocr_engine_core/validation/plugins/__init__.py`.
4. Update the table above and add unit tests in `tests/test_validation_confidence.py`.
