#!/usr/bin/env python3
"""PreToolUse(Bash): enforce AGENTS.md rules 7-9 on shell commands."""

from __future__ import annotations

import re
import shlex

from _common import PROTECTED_BRANCHES, ask, current_branch, deny, read_event

NEVER_STAGE = re.compile(
    r"(^|/)(\.env(?!.*\.example$)[^/]*|runs|outputs|\.server|\.server-token|\.cloud-token|\.cloud-image|"
    r"\.venv|\.graphify-venv|node_modules|\.next|\.codex|\.devin|\.agents)(/|$)"
)


def segments(command: str) -> list[list[str]]:
    """Split a shell command line into simple commands (best effort)."""
    parts = re.split(r"&&|\|\||;|\||\n", command)
    result = []
    for part in parts:
        try:
            tokens = shlex.split(part, posix=True)
        except ValueError:
            tokens = part.split()
        while tokens and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tokens[0]):
            tokens = tokens[1:]  # leading VAR=value assignments
        if tokens:
            result.append(tokens)
    return result


def git_args(tokens: list[str]) -> list[str] | None:
    if not tokens or tokens[0] != "git":
        return None
    args = tokens[1:]
    while args and args[0] in {"-C", "-c", "--git-dir", "--work-tree"}:
        args = args[2:]
    while args and args[0].startswith("-"):
        args = args[1:]
    return args


def main() -> None:
    event = read_event()
    command = str(event.get("tool_input", {}).get("command", ""))
    branch = current_branch()

    if "graphify-out" in command and re.search(r"\b(rm|mv|cp|tee|truncate)\b|sed\s+-i|>\s*\S*graphify-out", command):
        deny("Never edit graphify-out/ by hand (AGENTS.md rule 9). Run ./scripts/graphify-update instead.")
    if re.search(r"\bgraphify\b.*\bhooks?\b", command):
        deny("Never install Graphify Git hooks (AGENTS.md rule 9).")

    for tokens in segments(command):
        args = git_args(tokens)
        if not args:
            continue
        sub, rest = args[0], args[1:]

        if "--no-verify" in rest or (sub == "commit" and "-n" in rest):
            deny("Do not bypass git hooks with --no-verify; fix what the hook reports.")

        if sub == "add":
            if any(flag in rest for flag in ("-A", "--all", ".", ":/", "-u", "--update")):
                deny("Stage explicitly by path (git add <paths>) or git add -p (CONTRIBUTING.md section 1).")
            for path in rest:
                if NEVER_STAGE.search(path):
                    deny(f"'{path}' is runtime state or a secret and must never be committed (AGENTS.md rule 8).")

        if sub == "commit":
            if branch in PROTECTED_BRANCHES:
                deny(f"Never commit directly to '{branch}'. Create a branch: git switch -c <prefix>/<area>-<slug> development")
            if any(flag in rest for flag in ("-a", "--all")) or any(re.fullmatch(r"-[a-zA-Z]*a[a-zA-Z]*", f) for f in rest):
                deny("Do not use 'git commit -a'; stage explicitly by path (CONTRIBUTING.md section 1).")
            ask("AGENTS.md rule 7: commit only with explicit user authorization. Confirm this commit.")

        if sub == "merge" and branch in PROTECTED_BRANCHES and "--ff-only" not in rest:
            deny(f"Merge into '{branch}' only with --ff-only (AGENTS.md rule 7).")

        if sub == "rebase" and branch in PROTECTED_BRANCHES:
            deny(f"Never rebase '{branch}'; it is shared history.")

        if sub == "push":
            if any(f in rest for f in ("-f", "--force", "--force-with-lease", "--mirror", "--delete", "-d")) or any(
                r.startswith(("+", "--force")) for r in rest
            ):
                deny("Never rewrite or delete published history (CONTRIBUTING.md section 1).")
            targets = [r.split(":")[-1].removeprefix("refs/heads/") for r in rest if not r.startswith("-")][1:]
            targets = [branch if t == "HEAD" else t for t in targets]
            if any(t in PROTECTED_BRANCHES for t in targets) or (not targets and branch in PROTECTED_BRANCHES):
                deny("Never push directly to main or development; open a PR from a feature branch.")
            ask("Pushing publishes commits to GitHub. Confirm with the user before pushing.")


if __name__ == "__main__":
    main()
