#!/usr/bin/env python3
"""Stop: before Claude reports work as done, run the quick gate if the tree has changes."""

from __future__ import annotations

import subprocess

from _common import REPO_ROOT, feedback, read_event


def main() -> None:
    event = read_event()
    if event.get("stop_hook_active"):
        return  # already continued once because of this hook; do not loop
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=REPO_ROOT, capture_output=True, text=True
    ).stdout
    changed = [line[3:] for line in status.splitlines()]
    if not any(path.endswith((".py", ".md", ".toml", ".sql", ".ts", ".tsx")) for path in changed):
        return
    try:
        completed = subprocess.run(
            ["./scripts/check", "--quick"], cwd=REPO_ROOT, capture_output=True, text=True, timeout=300
        )
    except (OSError, subprocess.TimeoutExpired):
        return
    if completed.returncode != 0:
        tail = "\n".join((completed.stdout + completed.stderr).strip().splitlines()[-40:])
        feedback(
            "The quick gate (./scripts/check --quick) fails on your uncommitted changes. Fix it before reporting "
            "done, then run the full pre-completion gate (./scripts/check) as AGENTS.md requires.\n\n" + tail
        )


if __name__ == "__main__":
    main()
