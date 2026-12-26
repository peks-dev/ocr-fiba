#!/usr/bin/env python3
"""Validate CONTRIBUTING.md section 1 conventions: branch names and commit subjects.

Usage:
    python3 scripts/check_git_conventions.py --message-file .git/COMMIT_EDITMSG   # commit-msg hook
    python3 scripts/check_git_conventions.py --branch feat/api-my-change
    python3 scripts/check_git_conventions.py --range origin/development..HEAD     # CI / pre-push
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

TYPES = ("feat", "fix", "refactor", "docs", "test", "chore", "perf", "style", "ci")
BRANCH_PREFIXES = ("feat", "fix", "chore", "docs", "refactor", "test")
AREAS = ("core", "api", "cli", "mcp", "web", "supabase", "repo")
PROTECTED_BRANCHES = ("main", "development")

SCOPE = "|".join(AREAS)
SUBJECT_RE = re.compile(rf"^(?:{'|'.join(TYPES)})\((?:{SCOPE})(?:,(?:{SCOPE}))*\)!?: \S.{{0,99}}$")
BRANCH_RE = re.compile(rf"^(?:{'|'.join(BRANCH_PREFIXES)})/(?:{SCOPE})-[a-z0-9][a-z0-9-]*$")
# Subjects git or GitHub generate on our behalf.
GENERATED_SUBJECT_RE = re.compile(r"^(Merge |Revert \"|fixup! |squash! )")

SUBJECT_HELP = (
    "Expected '<type>(<scope>[,<scope>...]): <imperative description>' with "
    f"type in {{{', '.join(TYPES)}}} and scope in {{{', '.join(AREAS)}}}."
)
BRANCH_HELP = f"Expected '<prefix>/<area>-<slug>' with prefix in {{{', '.join(BRANCH_PREFIXES)}}}."


def check_subject(subject: str) -> str | None:
    subject = subject.strip()
    if GENERATED_SUBJECT_RE.match(subject) or SUBJECT_RE.match(subject):
        return None
    return f"Invalid commit subject: {subject!r}. {SUBJECT_HELP}"


def check_branch(branch: str) -> str | None:
    if branch in PROTECTED_BRANCHES or branch == "HEAD" or BRANCH_RE.match(branch):
        return None
    return f"Invalid branch name: {branch!r}. {BRANCH_HELP}"


def first_line(message: str) -> str:
    for line in message.splitlines():
        if line.strip() and not line.startswith("#"):
            return line
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--message-file", type=Path)
    parser.add_argument("--branch")
    parser.add_argument("--range", dest="revision_range")
    args = parser.parse_args()

    errors: list[str] = []
    if args.message_file:
        error = check_subject(first_line(args.message_file.read_text(encoding="utf-8")))
        if error:
            errors.append(error)
    if args.branch:
        error = check_branch(args.branch)
        if error:
            errors.append(error)
    if args.revision_range:
        log = subprocess.run(
            ["git", "log", "--no-merges", "--format=%h %s", args.revision_range],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        for line in log.splitlines():
            sha, _, subject = line.partition(" ")
            error = check_subject(subject)
            if error:
                errors.append(f"{sha}: {error}")

    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
