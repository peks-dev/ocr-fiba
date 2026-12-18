---
name: add-correction-rule
description: Use when adding or changing a cross-section correction rule (CorrectionEngine, default_rules, targeted re-read suggestions) in core-engine.
---

# Add a correction rule

Rule table, modes, isolation, and re-read semantics: `docs/CORE.md` ("Cross-Section Correction").

## Steps

1. **Implement** a `CorrectionRule` subclass (`name`, `description`, `apply(data) -> list[Correction]`) in `packages/core-engine/src/ocr_engine_core/correction/rules.py`, or `packages/core-engine/src/ocr_engine_core/correction/progressive_rules.py` for progressive-score rules. Reuse helpers from `packages/core-engine/src/ocr_engine_core/correction/evidence.py` (`team_players`, `team_events`, `normalize_jersey_number`) instead of re-deriving them.
2. **Honor the contract** in `packages/core-engine/src/ocr_engine_core/correction/base.py`:
   - Write into `data` only findings with `confidence="high"`; `medium`/`low` findings are proposals that leave `data` untouched.
   - Act only when the evidence points to exactly one answer; ambiguity is left to validation warnings.
   - Keep `original`, a precise dotted `field`, a human `message`, and structured `evidence`. Set `evidence["operation"]` (`set_running_score`, `set_player_number`, `insert_mark`) on progressive suggestions that the targeted re-read (`correction/verification.py`) may confirm.
3. **Order matters:** insert the rule in `default_rules()` (`correction/rules.py`) after the rules whose output it depends on.
4. **Tests** in `tests/test_correction.py`: applied (`high`), suggested (`medium`/`low`, data unchanged), ambiguous (no finding), and `suggest`/`off` modes.
5. **Docs:** add the row and update "runs N ordered" in `docs/CORE.md`; a guardrail test checks the name and the count.
6. If the rule changes what validation reports, check `core_applied_corrections` expectations in `tests/test_validation_confidence.py`.
7. Finish with the `ocr-change-workflow` gate. Commit scope: `feat(core)`.
