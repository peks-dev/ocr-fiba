---
name: add-pipeline-option
description: Use when adding a PipelineConfig field, a core env var (OCR_*), a per-run API option, or the matching CLI flag.
---

# Add a pipeline option

Field and env var reference: `docs/CORE.md` ("`PipelineConfig` & Core Env Vars"). Implement inward-out.

## Steps

1. **Core:** add the typed field to `PipelineConfig` in `packages/core-engine/src/ocr_engine_core/config/pipeline_config.py`. If it has an env default, add a `resolve_<field>()` helper used as `field(default_factory=...)` (follow `resolve_correction_mode` / `OCR_CORRECTION_MODE`) and validate allowed values in `__post_init__`, raising `ConfigurationError` with the allowed set.
2. **Use it** only through `self.config` inside `OcrToolbox` steps (`packages/core-engine/src/ocr_engine_core/toolbox.py`); record decisions in the step trace when they affect results.
3. **API (if per-run):** add the field to `PipelineOptions` in `packages/api/src/ocr_engine_api/schemas.py` with the same name (a guardrail test checks every option exists on `PipelineConfig`), defaulting to `None` when the engine default must win, and pass it through `build_config` in `packages/api/src/ocr_engine_api/pipeline_options.py`. Server-side env defaults go in `apply_server_defaults` and `packages/api/src/ocr_engine_api/settings.py`.
4. **CLI (if useful locally):** add the flag in `packages/cli/src/ocr_engine_cli/run_pipeline.py` (and `packages/cli/src/ocr_engine_cli/run_dataset.py` for batches), passing it only when set so env defaults still apply.
5. **Tests:** defaults, env override, invalid values in `tests/test_core_contracts.py`; API option precedence in `tests/test_hardening.py`.
6. **Docs & env:** row in `docs/CORE.md`, flag in `docs/CLI.md`, API env var in `docs/API.md` when it is server-level, and the variable in `.env.example`. The env-var guardrail test fails if code reads a variable no doc mentions.
7. Finish with the `ocr-change-workflow` gate. Commit scope: `feat(core,api,cli)` as applicable.
