# CLI (`packages/cli`)

**Thin stdlib `argparse` console wrappers (`ocr_engine_cli`) that invoke `ocr_engine_core` directly for local single-sheet runs, batch dataset execution, and CV helpers.**

Core pipeline options and env vars live in [docs/CORE.md](CORE.md). Canonical run layout lives in [docs/CODEBASE-GUIDE.md](CODEBASE-GUIDE.md#canonical-run-layout-runsrun_id).

## Console Scripts (`packages/cli/pyproject.toml`)

| Command | Entry point (`packages/cli/src/ocr_engine_cli/`) | Signature & Key Flags |
|---|---|---|
| `ocr-run` | `run_pipeline.py` (`main`) | `ocr-run <image> [--output-dir DIR \| --run-layout --runs-dir DIR --run-id ID] [--cropper ...] [--cropper-model ...] [--extractor ...] [--extractor-model ...] [--extractor-reasoning-effort ...] [--extractor-max-workers N] [--validation all\|NAMES...] [--override-section SECTION:PROVIDER:MODEL] [--override-reasoning-effort ...] [--grid-removal inpaint\|handwriting] [--correction-mode off\|suggest\|apply] [--[no-]correction-verify] [--json]` |
| `ocr-dataset` | `run_dataset.py` (`main`) | `ocr-dataset [--only SHEETS...] [--skip SHEETS...] [--output-dir DIR \| --run-layout --runs-dir DIR] [--grid-removal ...] [--gamma FLOAT] [--cropper ...] [--cropper-model ...] [--extractor ...] [--extractor-model ...] [--extractor-reasoning-effort ...] [--correction-mode off\|suggest\|apply] [--[no-]correction-verify]` |
| `ocr-binarize` | `binarize_image.py` (`main`) | `ocr-binarize <input> [output] [--method adaptive\|otsu\|both] [--block-size 15] [--c 10]` |
| `ocr-progressive-score` | `cv_progressive_score.py` (`main`) | `ocr-progressive-score <image> [--gt GROUND_TRUTH_JSON]` |

## Conventions

- **Positional `<image>` argument (not `--image`):** `ocr-run path/to/scoresheet.jpg --run-layout`.
- **Layout selection:** `--run-layout` writes canonical `<runs_dir>/<run_id>/` (default `runs` in `ocr-run`, `dataset/runs` in `ocr-dataset`) and is mutually exclusive with `--output-dir`.
- **Batch sheets (`ocr-dataset`):** Iterates `ALL_SHEETS` (`sheet-001`..`sheet-010`) under `dataset/`.
- **Machine output (`--json`):** Emits structured JSON on `ocr-run` and exits non-zero (`1`) on `OcrEngineError` (human errors print to `stderr`, with provider `details` when present).
- **Lazy heavy imports:** Heavy pipeline imports happen inside `main()` so `--help` stays fast.

## Invariants

- Never import `ocr_engine_api` or `ocr_engine_mcp`, and never make network calls to `ocr-api` (CLI is local-only).
- Never embed CV/extraction/validation logic in `packages/cli`; delegate to `FibaOcrPipeline` / `OcrToolbox`.
- Never write runtime artifacts inside `packages/`; register new scripts under `[project.scripts]` in `packages/cli/pyproject.toml`.
- Verify with `uv run ocr-run --help`, `uv run ocr-dataset --help`, and `uv run pytest tests/test_core_contracts.py`.
