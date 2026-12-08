from __future__ import annotations

import os
import re
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
IGNORED_PARTS = {
    ".agents",
    ".claude",
    ".codex",
    ".devin",
    ".engram",
    ".git",
    ".graphify-venv",
    ".next",
    ".pi",
    ".pytest_cache",
    ".server",
    ".venv",
    "__pycache__",
    "dataset",
    "graphify-out",
    "node_modules",
    "outputs",
    "runs",
}
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "data:", "javascript:")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*$")
LINK_RE = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(([^)\n]+)\)")
FENCE_RE = re.compile(r"^\s*([`~]{3,})")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
BRACE_RE = re.compile(r"\{([^{}]+)\}")
REPO_PATH_PREFIXES = ("packages/", "supabase/", "evaluation/", "scripts/", "tests/", "docs/")
REPO_ROOT_FILES = {
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "Dockerfile",
    ".dockerignore",
    "cloudbuild.yaml",
    "pyproject.toml",
    "mcp_server.py",
    ".env.example",
    ".graphifyignore",
    "requirements-graphify.lock",
}
SKIP_PATH_CHARS = ("<", ">", "*", "?", "$", "|")


def iter_markdown_files(root: Path = REPO_ROOT) -> list[Path]:
    """Return tracked/source Markdown files outside ignored/generated directories."""
    markdown_files: list[Path] = []
    for current_dir, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name not in IGNORED_PARTS)
        for filename in sorted(filenames):
            if filename.endswith(".md"):
                markdown_files.append(Path(current_dir) / filename)
    return markdown_files


def strip_fenced_code_blocks(text: str) -> list[str]:
    """Return lines outside fenced code blocks."""
    visible_lines: list[str] = []
    fence_char: str | None = None
    fence_len = 0

    for line in text.splitlines():
        match = FENCE_RE.match(line)
        if fence_char is None:
            if match:
                fence_char = match.group(1)[0]
                fence_len = len(match.group(1))
                continue
            visible_lines.append(line)
        else:
            if match and match.group(1)[0] == fence_char and len(match.group(1)) >= fence_len:
                fence_char = None
                fence_len = 0

    return visible_lines


def github_slug(heading: str) -> str:
    """Approximate GitHub Flavored Markdown heading anchor generation."""
    without_links = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
    normalized = without_links.replace("`", "").strip().lower()
    cleaned = "".join(ch for ch in normalized if ch.isalnum() or ch in {" ", "-", "_"})
    return cleaned.replace(" ", "-")


def extract_heading_anchors(path: Path) -> set[str]:
    """Extract all GFM heading anchors from a Markdown file."""
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    lines = strip_fenced_code_blocks(path.read_text(encoding="utf-8"))

    for line in lines:
        match = HEADING_RE.match(line)
        if not match:
            continue
        base = github_slug(match.group(1).rstrip("#").strip())
        if not base:
            continue
        seen = counts.get(base, 0)
        anchors.add(base if seen == 0 else f"{base}-{seen}")
        counts[base] = seen + 1

    return anchors


def extract_relative_targets(path: Path) -> list[str]:
    """Extract non-external link/image targets outside code fences and inline code."""
    lines = strip_fenced_code_blocks(path.read_text(encoding="utf-8"))
    targets: list[str] = []

    for line in lines:
        scrubbed = INLINE_CODE_RE.sub("", line)
        for match in LINK_RE.finditer(scrubbed):
            raw_target = match.group(1).strip()
            if not raw_target:
                continue
            if raw_target.startswith("<") and ">" in raw_target:
                target = raw_target[1 : raw_target.index(">")].strip()
            else:
                target = re.split(r'\s+(?=["\'])', raw_target, maxsplit=1)[0].strip()
            if not target or target.lower().startswith(EXTERNAL_PREFIXES):
                continue
            targets.append(target)

    return targets


def expand_brace_path(raw: str) -> list[str]:
    """Expand bash-style {a,b} comma brace groups; return [] if non-comma placeholders remain."""
    results = [raw]
    while True:
        next_results: list[str] = []
        changed = False
        for item in results:
            match = BRACE_RE.search(item)
            if not match:
                next_results.append(item)
                continue
            body = match.group(1)
            if "," not in body:
                return []
            changed = True
            prefix, suffix = item[: match.start()], item[match.end() :]
            for part in body.split(","):
                next_results.append(f"{prefix}{part.strip()}{suffix}")
        results = next_results
        if not changed:
            break
    if any("{" in item or "}" in item for item in results):
        return []
    return results


def extract_cited_repo_paths(path: Path) -> list[str]:
    """Extract repo-relative paths cited in inline code spans outside fenced code blocks."""
    lines = strip_fenced_code_blocks(path.read_text(encoding="utf-8"))
    cited: list[str] = []
    seen: set[str] = set()

    for line in lines:
        for span_match in INLINE_CODE_RE.finditer(line):
            for raw_token in span_match.group(1).split():
                token = raw_token.lstrip(",;:()\"'").rstrip(".,;:()\"'")
                if token.startswith("./"):
                    token = token[2:]
                token = re.sub(r":\d+(?:-\d+)?$", "", token)
                token, _, _ = token.partition("#")
                if not token or "..." in token or any(ch in token for ch in SKIP_PATH_CHARS):
                    continue
                if token not in REPO_ROOT_FILES and not token.startswith(REPO_PATH_PREFIXES):
                    continue
                for expanded in expand_brace_path(token):
                    if expanded not in seen:
                        seen.add(expanded)
                        cited.append(expanded)

    return cited


class DocsLinksTest(unittest.TestCase):
    def test_slug_and_link_extraction_ignore_code_examples(self) -> None:
        self.assertEqual(github_slug("Core Pipeline & `PipelineConfig`"), "core-pipeline--pipelineconfig")

        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "sample.md"
            doc.write_text(
                "# Intro\n"
                "# Intro\n"
                "```markdown\n"
                "[ignored](does-not-exist.md)\n"
                "# Ignored Heading\n"
                "```\n"
                "Inline `[also-ignored](missing.md)` and [real](target.md#intro-1) "
                "and [ext](https://example.com) and ![img](pic.png \"title\").\n",
                encoding="utf-8",
            )
            self.assertEqual(extract_heading_anchors(doc), {"intro", "intro-1"})
            self.assertEqual(extract_relative_targets(doc), ["target.md#intro-1", "pic.png"])

    def test_cited_repo_path_extraction_and_brace_expansion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "sample.md"
            doc.write_text(
                "```bash\n"
                "python scripts/ignored_in_fence.py\n"
                "```\n"
                "Check `packages/api/src/ocr_engine_api/{main,settings}.py`, "
                "`./scripts/graphify-update`, `uv run pytest tests/test_api.py`, `Dockerfile`, `.env.example`, "
                "and ignore `docs/*.md`, `docs/<AREA>.md`, `packages/web/{demo}/page.tsx`, "
                "`/docs/quickstart`, `runs/<run_id>/`.\n",
                encoding="utf-8",
            )
            self.assertEqual(
                extract_cited_repo_paths(doc),
                [
                    "packages/api/src/ocr_engine_api/main.py",
                    "packages/api/src/ocr_engine_api/settings.py",
                    "scripts/graphify-update",
                    "tests/test_api.py",
                    "Dockerfile",
                    ".env.example",
                ],
            )

    def test_relative_markdown_links_and_anchors_resolve(self) -> None:
        markdown_files = iter_markdown_files()
        self.assertGreater(len(markdown_files), 0)

        anchor_cache: dict[Path, set[str]] = {}
        broken: list[str] = []

        for source_file in markdown_files:
            source_rel = source_file.relative_to(REPO_ROOT).as_posix()
            for target in extract_relative_targets(source_file):
                path_part, _, fragment = target.partition("#")
                target_path = (source_file.parent / path_part).resolve() if path_part else source_file.resolve()

                if not target_path.is_relative_to(REPO_ROOT):
                    broken.append(f"{source_rel} -> {target} (escapes repository root)")
                    continue

                if not target_path.exists():
                    broken.append(f"{source_rel} -> {target} (missing target)")
                    continue

                if fragment and target_path.is_file() and target_path.suffix.lower() == ".md":
                    anchors = anchor_cache.setdefault(target_path, extract_heading_anchors(target_path))
                    if fragment not in anchors:
                        broken.append(f"{source_rel} -> {target} (missing heading #{fragment})")

        self.assertEqual(broken, [], "Broken Markdown links/anchors found:\n" + "\n".join(broken))

    def test_cited_repo_paths_exist(self) -> None:
        markdown_files = iter_markdown_files()
        self.assertGreater(len(markdown_files), 0)

        missing: list[str] = []
        total_checked = 0

        for source_file in markdown_files:
            source_rel = source_file.relative_to(REPO_ROOT).as_posix()
            for cited in extract_cited_repo_paths(source_file):
                total_checked += 1
                expects_dir = cited.endswith("/")
                target_path = (REPO_ROOT / cited).resolve()

                if not target_path.is_relative_to(REPO_ROOT):
                    missing.append(f"{source_rel} -> `{cited}` (escapes repository root)")
                    continue

                if not target_path.exists():
                    missing.append(f"{source_rel} -> `{cited}` (missing path)")
                    continue

                if expects_dir and not target_path.is_dir():
                    missing.append(f"{source_rel} -> `{cited}` (expected directory)")

        self.assertGreater(total_checked, 0)
        self.assertEqual(missing, [], "Missing cited repository paths in docs:\n" + "\n".join(missing))
