---
name: hotfix
description: Emergency patch workflow. Root cause analysis followed by minimal fix.
tasks:
  - bootstrap
  - research
  - plan
  - implement
  - review
  - test
---

# Hotfix Workflow

AI drives steps 1-5 in one go and ends with the checked fix. The goal is speed with safety — find the root cause, apply the smallest fix that leaves no gap you can name (`AGENTS.md`, "Finish a bug fix"), and verify it works. Do not expand scope.

## 1. Research & Root Cause Analysis

Start with `/research` to map what is known vs unknown. Then apply the `systematic-debugging` skill (Observe → Hypothesize → Verify → Fix) to converge on root cause.

**Escalation**: If root cause cannot be isolated after one investigation cycle (read code, check logs, form hypothesis, test it), stop and propose reclassifying to `feature` (`AGENTS.md` Runtime v1 item 7c) — the problem is bigger than a hotfix. Record the outcome via `/decide`.

## 2. Plan Minimal Fix

Run `/plan` with these constraints:
- Target: fewest files possible (ideally 1-2)
- Rollback: must be trivially reversible (revert commit, toggle flag)
- Blast radius: document every caller/consumer of changed code

**Escalation**: If the fix requires changing >3 files or modifying a public API, stop and propose `feature` the same way. Hotfixes are surgical.

## 3. Implement

Run `/implement`. Stay within the plan. No refactoring, no "while I'm here" improvements.

## 4. Review & Test

Run `/review` then `/test`. Testing must include (with no test runner, as manual traces under the `/test` fallback):
- **Reproduction test**: Prove the original bug is fixed
- **Regression tests**: Prove nothing else broke
- Lite Red Team scan applies (per classification matrix)

## 5. Evidence

Work Log must contain: root cause description, fix rationale, reproduction test output, regression test output.

**Systemic issue flag**: If root cause analysis reveals a systemic issue beyond this specific bug (e.g., a missing validation pattern, a class of unsafe API calls, an architectural gap), log it in `docs/specs/_product-backlog.md`:
- Set `Kind: hotfix-spawn`
- Set `Labels` to the affected domain
- Set `Priority: P1` (systemic issues warrant near-term attention but don't block the hotfix itself)

## 6. Ship (only when the user asks)

End after step 5: report the fix and its evidence, and name `/ship` as the next step. Being urgent is not a request to ship (`AGENTS.md §Core Directives`, commit and push only on request).

When the user asks, run `/ship`. Its Gate Receipt Audit expects PASS receipts for **bootstrap, plan, implement, review, test** — steps 1–4 write them when run canonically; if one is missing, re-run that phase (never hand-write a receipt). Ships from `TESTED` only; `/handoff` exempt (§10.2).

## 7. Optional: Cloud PR Auto-Fix (Claude Code CLI only)

When the hotfix is pushed to a PR and the user is running inside Claude Code CLI, the user MAY invoke `/autofix-pr` to enable Anthropic's cloud auto-fix loop on the PR. Claude Code on the web watches CI + review comments and pushes fixes until green.

- Trigger: user types `/autofix-pr` from the PR's branch.
- This is **opt-in and Claude-CLI-only** — agent MUST NOT auto-trigger; not part of the cross-platform `/hotfix` contract.
- Receipts: paste the `/autofix-pr` confirmation into Work Log `## External References` as `External Fix Loop: autofix-pr enabled — <PR#>`.
- The framework `/test` and `/review` gates STILL apply locally; cloud auto-fix is supplementary, not a substitute for the standard hotfix gate sequence.

Reference: <https://code.claude.com/docs/en/claude-code-on-the-web#auto-fix-pull-requests>.
