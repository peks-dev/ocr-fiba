---
name: add-validation-plugin
description: Use when adding or changing a deterministic validation plugin (validation_warnings, match_status, confidence) in core-engine.
---

# Add a validation plugin

Contract, warning shape, and confidence model: `docs/PLUGINS.md`.

## Steps

1. **Implement** a `ValidationPlugin` subclass (`name`, `description`, `category`, `validate(data) -> list[dict]`) in the matching module under `packages/core-engine/src/ocr_engine_core/validation/plugins/` (`core.py` for extraction consistency, `fiba_rules.py` for opt-in sport rules, `referee.py` for referee cross-checks). Use `CATEGORY_CORE` for default-on plugins and `CATEGORY_SPORT_RULES` for opt-in ones.
2. **Warnings:** build every warning with `create_warning(...)` from `packages/core-engine/src/ocr_engine_core/validation/base.py`. Use a dotted `field` prefix (`header.*`, `team_a.*`, `team_b.*`, `progressive_score.*`, `footer.*`) so the confidence penalty lands on the right section, and pick severity deliberately: any `critical` makes the run `error`, `high`/`medium` make it `needs_review`.
3. **Defensive input:** plugins read partially extracted data; use `.get(...)` with defaults and tolerate `None`/wrong types. Uncaught exceptions become a `plugin_error` warning, which is a bug, not a feature.
4. **Register** it in `packages/core-engine/src/ocr_engine_core/validation/plugins/__init__.py` next to its module group.
5. **Web demo:** add the same `id` to `REFEREE_PLUGINS` in `packages/web/src/components/referee-demo/plugins.ts` (a guardrail test compares both lists).
6. **Tests:** pass, warn, and malformed-input cases in `tests/test_validation_confidence.py`.
7. **Docs:** add the row and bump the count in `docs/PLUGINS.md` ("Registered Plugins (N)") and in `docs/CODEBASE-GUIDE.md` (mental model and authority table). Guardrail tests check both counts.
8. Finish with the `ocr-change-workflow` gate (it runs the web checks because `packages/web` changed). Commit scope: `feat(core,web)`.
