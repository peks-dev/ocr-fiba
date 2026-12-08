# Dataset Evaluation (`evaluation/`)

**Offline ground-truth benchmarks comparing saved OCR outputs (`dataset/results*`) against labeled `ground_truth.json` files under `dataset/sheet-001`..`dataset/sheet-010`.**

Generate batch results first with `ocr-dataset` ([docs/CLI.md](CLI.md)); never commit runtime results under `dataset/results*`.

## Evaluators

All scripts accept `--sheet <sheet-XXX>`, `--results-dir <dir>` (default `dataset/results`), `--verbose` (`-v`), and `--json`:

| Script | Scope | What it measures |
|---|---|---|
| `evaluation/evaluate_dataset.py` | Full scoresheet | Per-field matches/mismatches, per-section accuracy %, and global summary. Extra keys absent from `ground_truth.json` log as `extra_in_result` without counting as mismatches. |
| `evaluation/evaluate_header.py` | `header` | Match info fields against ground truth. |
| `evaluation/evaluate_team_identity.py` | `team_a`, `team_b` | `team.name`, `captain`, `players[].name`, `players[].number`. |
| `evaluation/evaluate_entry_marks.py` | `players[]` | Player `entered` and `started` marks. |
| `evaluation/evaluate_player_points.py` | `players[]` | Per-player total points and shot breakdown. |
| `evaluation/evaluate_player_fouls.py` | `players[].fouls` | Exact code mismatches (`P` vs `P1`), family mismatches, and alignment/length mismatches. |
| `evaluation/evaluate_progressive_score.py` | `progressive_score` | Set accuracy on `running_score` and `player_number` accuracy on matched scores (avoids index-cascade noise). |

## Common Usage

```bash
python evaluation/evaluate_dataset.py
python evaluation/evaluate_dataset.py --results-dir dataset/results-experiment --sheet sheet-004 --verbose
python evaluation/evaluate_progressive_score.py --results-dir dataset/results --sheet sheet-007 --verbose
python evaluation/evaluate_player_fouls.py --results-dir dataset/results --sheet sheet-004
```

## Measuring Correction & Targeted Re-Read

Run `ocr-dataset` into separate `--output-dir` folders with `--correction-mode off` vs `--correction-mode apply`, then compare evaluations. Each `result.json` records changes in `corrections` (`applied`, `original`, `corrected`). Add `--no-correction-verify` to isolate the targeted progressive-cell re-read (`evidence.verification`).
