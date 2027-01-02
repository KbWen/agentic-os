---
name: test-classify
description: Auto-select test depth and evidence format based on task classification.
tasks:
  - test-classify
---

# /test-classify

Read-only protocol. Determines what testing is required based on task classification. Companion to `/test-skeleton` (which generates the actual test blueprint).

> Ref: `.agent/rules/engineering_guardrails.md` §5, §10.2

## Test Classification Matrix

`test.md` Step 1: depth, evidence and whether a skeleton comes first, per class. There is one table, so that both commands say the same.

## What Goes Under `## Evidence`

- `tiny-fix`: `Diff`, `Verification` (one line each).
- `quick-win`: `Before`, `After`, `Verification command`.
- The other classes: `test.md` Step 5.

## Minimum Test Coverage by Scope

API, data model and several modules: `test.md` Step 1. Also:

| Change Scope | Minimum Test |
| --- | --- |
| Docs/config only (no logic) | Verify file renders / validates correctly |
| Single function change | 1 test covering the changed behavior |
| New workflow/command added | 1 structural validation (file exists, required sections present) |

## Anti-Patterns

| Anti-Pattern | Correct Behavior |
| --- | --- |
| Writing full test suites for a `tiny-fix` | Inline assertion only |
| Skipping evidence for `quick-win` because "it's small" | Before/after statement is mandatory |
| Testing unrelated code "while we're at it" | Test ONLY changed behavior (§7 Scope Discipline) |
| Using mocks when real execution is feasible and fast | Prefer real execution for evidence quality |
| Generating test skeleton for `tiny-fix` | Skip — overhead exceeds value |
