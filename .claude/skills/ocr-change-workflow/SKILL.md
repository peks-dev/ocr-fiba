---
name: ocr-change-workflow
description: Use at the start and end of every code, config, migration, script, or docs change in ocr-engine. Covers branching, placement, the single verification gate, doc sync, Graphify, and the commit/push protocol.
---

# Change workflow (every task)

AGENTS.md is the authority; this is the order of operations that satisfies it.

## Before editing

1. Branch from `development` (never work on `main`/`development`): `git switch -c <prefix>/<area>-<slug> development`. Prefixes and areas are in `CONTRIBUTING.md` section 1; `scripts/check_git_conventions.py` validates them.
2. Orient with `graphify query "<question>"` / `graphify path` / `graphify explain`, then confirm in source (AGENTS.md rule 9).
3. Find the owning package and doc in `docs/CODEBASE-GUIDE.md` ("If You Need X, Open Y" and "Documentation Authority"). Place code inward-out per "Golden Placement Rule".
4. If the task matches a recipe skill, follow it: `add-model-provider`, `add-validation-plugin`, `add-correction-rule`, `add-pipeline-option`, `add-api-endpoint`, `add-mcp-tool`, `add-supabase-migration`, `add-web-route`.

## While editing

- Iterate with focused tests from the `CONTRIBUTING.md` verification matrix. Unit tests mock `ModelProvider` and HTTP; never call paid APIs.
- `tests/test_guardrails.py` encodes the non-negotiable rules. If it fails, fix the code or the owning doc. Change the test only when AGENTS.md changes in the same commit.

## Before reporting done (pre-completion gate)

1. Update the owning `docs/*.md` for any contract, route, MCP tool, CLI flag, env var, `PipelineConfig` field, provider, plugin, rule, or migration change. The doc-sync tests in `tests/test_guardrails.py` catch most omissions.
2. Run `./scripts/check` (ruff, mypy ratchet, full pytest, web lint/test/build when `packages/web` changed, graphify-check when installed). Report only commands you ran after the last edit.
3. Run `./scripts/graphify-update` then `./scripts/graphify-check`, and inspect `git diff -- graphify-out/`. Never edit `graphify-out/` by hand.

## Committing and pushing

- Commit only when the user authorized it. Stage by path (`git add <paths>`), inspect `git diff --staged`, one logical change per commit, subject `<type>(<scope>): <imperative description>`.
- Never use `--no-verify`, `git add -A`/`.`, `git commit -a`, force pushes, or pushes to `main`/`development`. The Claude Code hooks in `.claude/hooks/` and the git hooks in `.githooks/` (enable with `./scripts/install-git-hooks`) block these.
- Pushing and opening a PR publish work: ask the user first. CI (`.github/workflows/ci.yml`) re-runs every check on the PR.
