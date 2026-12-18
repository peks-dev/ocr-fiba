#!/usr/bin/env python3
"""Run mypy and fail only on type errors that are not in the committed baseline.

The baseline (`scripts/mypy-baseline.txt`) records pre-existing errors without line numbers,
so unrelated edits that shift lines do not break the check. New code must type-check.

Usage:
    uv run python scripts/mypy_ratchet.py            # check against the baseline
    uv run python scripts/mypy_ratchet.py --update   # rewrite the baseline (only to shrink it)
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BASELINE = REPO_ROOT / "scripts/mypy-baseline.txt"
ERROR_RE = re.compile(r"^(?P<path>[^:\n]+):\d+(?::\d+)?: error: (?P<message>.*)$")


def run_mypy() -> tuple[int, list[str]]:
    completed = subprocess.run(
        [sys.executable, "-m", "mypy", "--no-error-summary", "--hide-error-context", "--no-pretty"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    errors = []
    for line in completed.stdout.splitlines():
        match = ERROR_RE.match(line)
        if match:
            errors.append(f"{match['path']}: {match['message']}")
    if completed.returncode not in (0, 1) or (completed.returncode == 1 and not errors):
        sys.stderr.write(completed.stdout + completed.stderr)
        raise SystemExit("mypy did not run cleanly (see output above).")
    return completed.returncode, errors


def load_baseline() -> Counter[str]:
    if not BASELINE.exists():
        return Counter()
    lines = BASELINE.read_text(encoding="utf-8").splitlines()
    return Counter(line for line in lines if line and not line.startswith("#"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--update", action="store_true", help="rewrite the baseline with the current errors")
    args = parser.parse_args()

    _, errors = run_mypy()
    current = Counter(errors)

    if args.update:
        header = "# Pre-existing mypy errors (path: message). Shrink only; never add new entries by hand.\n"
        BASELINE.write_text(header + "".join(f"{line}\n" for line in sorted(current.elements())), encoding="utf-8")
        print(f"Wrote {sum(current.values())} baseline entries to {BASELINE.relative_to(REPO_ROOT)}")
        return 0

    baseline = load_baseline()
    new = current - baseline
    fixed = baseline - current
    if fixed:
        print(f"mypy: {sum(fixed.values())} baseline error(s) are fixed. Run with --update to shrink the baseline.")
    if new:
        print(f"mypy: {sum(new.values())} new type error(s) not in the baseline:", file=sys.stderr)
        for line in sorted(new.elements()):
            print(f"  {line}", file=sys.stderr)
        return 1
    print(f"mypy: OK ({sum(current.values())} known baseline error(s), 0 new)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
