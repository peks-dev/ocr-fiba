#!/usr/bin/env python3
"""PostToolUse(Edit|Write|MultiEdit): run ruff on the edited Python file and report problems back."""

from __future__ import annotations

import subprocess

from _common import REPO_ROOT, feedback, read_event, repo_relative


def main() -> None:
    event = read_event()
    relative = repo_relative(str(event.get("tool_input", {}).get("file_path", "")))
    if relative is None or not relative.endswith(".py"):
        return
    try:
        completed = subprocess.run(
            ["uv", "run", "--quiet", "ruff", "check", "--output-format", "concise", relative],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired):
        return  # never block editing on tooling problems
    if completed.returncode == 1:
        feedback(f"ruff found problems in {relative} (fix them, or run 'uv run ruff check --fix {relative}'):\n"
                 + completed.stdout.strip())


if __name__ == "__main__":
    main()
