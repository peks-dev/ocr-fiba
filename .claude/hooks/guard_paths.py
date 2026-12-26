#!/usr/bin/env python3
"""PreToolUse(Edit|Write|MultiEdit|NotebookEdit): protect generated, secret and append-only paths."""

from __future__ import annotations

import re
from pathlib import Path

from _common import REPO_ROOT, ask, deny, read_event, repo_relative


def main() -> None:
    event = read_event()
    tool_input = event.get("tool_input", {})
    relative = repo_relative(str(tool_input.get("file_path") or tool_input.get("notebook_path") or ""))
    if relative is None:
        return
    name = Path(relative).name

    if relative.startswith("graphify-out/"):
        deny("graphify-out/ is generated. Run ./scripts/graphify-update instead (AGENTS.md rule 9).")
    if name.startswith(".env") and not name.endswith(".example"):
        deny("Never write .env files with an agent; edit .env.example and document the variable (AGENTS.md rule 3).")
    if name in {"uv.lock", "package-lock.json"}:
        deny(f"{name} is generated. Use 'uv add/uv lock' or 'npm --prefix packages/web install' instead.")
    if relative.startswith("packages/") and re.search(r"(^|/)(runs|outputs)/", relative):
        deny("Never write runtime artifacts inside packages/ (AGENTS.md rule 5).")
    if relative == "scripts/mypy-baseline.txt":
        deny("Do not edit the mypy baseline by hand; fix the error or run scripts/mypy_ratchet.py --update to shrink it.")
    if relative.startswith("supabase/migrations/") and (REPO_ROOT / relative).exists():
        ask("Applied migrations are append-only. Add a new timestamped migration instead of editing this one.")


if __name__ == "__main__":
    main()
