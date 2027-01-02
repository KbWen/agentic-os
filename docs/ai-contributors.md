---
title: AI Contributor Interaction Guide
created: 2026-06-04
status: living
---

# AI Contributor Interaction Guide

Use this guide to invite AI coding agents into the project without duplicating governance rules across tools. The shared contract lives in `AGENTS.md`; tool-specific files should stay short and point back to it.

## Shared Instructions

- `AGENTS.md`: shared behavior, delivery gates, and review guidelines for all agents.
- `CLAUDE.md`: Claude-specific entry point; imports `AGENTS.md`.
- `GEMINI.md`: Gemini-specific entry point; imports `AGENTS.md`.
- `.github/copilot-instructions.md`: short Copilot entry point for GitHub/VS Code contexts.
- `.github/instructions/*.instructions.md`: focused Copilot/VS Code file-based instructions.

- `docs/repo-gotchas.md`: traps of this repository (README pins, validators, installer, release steps).

## GitHub PR Interaction

| Tool | Trigger | Best Use |
|---|---|---|
| Codex | `@codex review` | Ask for a GitHub code review on a PR. |
| Codex | `@codex fix ...` | Ask Codex to address review feedback or CI failures in PR context. |
| Claude | `@claude ...` | Trigger Claude Code GitHub Actions when the repo has the workflow/app configured. |
| Copilot | `@copilot ...` in PR review comments | Ask Copilot cloud agent to make changes on an existing PR. |
| Copilot | assign an issue to Copilot | Delegate an issue so Copilot can open a PR. |

## Local Interaction

| Tool | Entry File | Notes |
|---|---|---|
| Codex | `AGENTS.md` | Reads shared repo guidance and nested instructions where available. |
| Claude Code | `CLAUDE.md` | Keep Claude-specific dispatch here; avoid duplicating `AGENTS.md`. |
| Gemini CLI | `GEMINI.md` | Use `/memory show` to inspect loaded context and `/memory refresh` after edits. |
| Copilot / VS Code | `.github/copilot-instructions.md` and `.github/instructions/*.instructions.md` | Keep repository-wide Copilot instructions short; use file-based instructions for focused guidance. |

## Review Expectations

All AI contributors should follow `AGENTS.md ## Review guidelines`. In short: focus on correctness, security, missing tests, governance evidence, and scope discipline before style.

## Measuring a Change of Wording

Before a rule text claims an effect, measure it in fresh sessions:

1. Finish the words first, then write new problems. A problem the words were tuned on proves nothing about them.
2. The request is what a user would say. Neither it nor the rule names a step, or the thing the hidden check looks for.
3. Prove every hidden check against a wrong and a right solution before the first session runs.
4. Use a project with history (shipped specs, old data), and add harmless requests: a rule can make the AI ask about everything.
5. Write down what counts as success before the run, and report every problem, also the ones without a gain.
6. Compare with the text without the rule, also on a stronger model. If that already holds, say whom the rule helps.

## Maintenance Rules

- Keep rules that every conversation needs in `AGENTS.md`; it has a size limit. Rules that only a `/command` needs go into `.agent/rules/workflow-rules.md` (ADR-013).
- Keep adapters short and tool-specific.
- Put long workflow detail in `.agent/workflows/` or `.agent/rules/`.
- Add or update guard tests when adapter structure or size matters.
