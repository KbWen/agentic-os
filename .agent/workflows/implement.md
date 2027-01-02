---
description: Workflow for implement
---
# /implement

> Hard Gate: state >= `IMPLEMENTABLE` (Plan quality gate MUST be passed).

Enter and leave it per `shared-contracts.md §Every Phase` (Phase Verification): lock, `Current Phase: implement`, `Recommended Skills`; at the end the 5 gates (§Verification Before Completion), the line in `## Phase Summary` and the receipt (`- Gate: implement | Verdict: PASS | Classification: <tier> | Timestamp: <ISO>`).

## Checkpoint (before the first change)

**Resume-after-review**: If the prior phase was `review` (Work Log gate evidence shows a NOT READY verdict with `Transition: REVIEWED→IMPLEMENTING`), read Work Log `## Review Feedback` before writing any code. The resume scope is ONLY the UNPROVEN/blocking rows from the burden-of-proof table — do NOT re-implement already-passing items. Then re-run `/review` for a PASS before `/test` or `/ship` — quick-win included.

**Diff Base SHA** (AC-4, set ONCE): on first `/implement` entry (when absent/`none`), record `Diff Base SHA: <git HEAD>` — the immutable pre-implementation HEAD used as the stable review base (`lint_spec_drift.py --base <Diff Base SHA>`). Never update it on resume.

**Checkpoint SHA**: record `Checkpoint SHA: <git HEAD>` before code changes (refreshed on each new commit), for `git diff <checkpoint>..HEAD` on resume.

## Direct Execution Rule

- Then implement in the same turn. `feature` / `architecture-change`: cite the Work Log plan section (path + heading) before writing any code.
- STRICTLY restricted to modifying ONLY the listed target files. Code patterns, documents and specs were looked up in `/plan`; that proves insufficient: `/research`.
- Execute exactly ONE plan step at a time (not batched). After each step: validate immediately, record result in Work Log. If deviating from plan: update the plan BEFORE proceeding.

## Pre-Execution Check (Mandatory)

Before ANY code change, AI MUST:

1. Review active `## Global Lessons` entries from `.agentcortex/context/current_state.md`. If any HIGH-severity lesson trigger matches the current step, record the risk + mitigation in `## Known Risk` before changing code.
2. Apply the active skills (`shared-contracts.md §Phase-Entry Skill Loading`). A loaded skill **changes how you implement**, not just what you say.
3. *(feature / architecture-change)* If a step appears to conflict with a Spec Non-goal, say so and choose the step that keeps the Non-goal; ask only if none exists.
4. **Confidence Gate** (per `engineering_guardrails.md` §4.1): Re-assess confidence for THIS implementation step (not the overall plan). `<80%`: STOP and clarify. `80–90%`: state the assumption first. The line in `## Phase Summary` always carries `Confidence: <N>%`.

**IF `test-driven-development` is active:**
- Switch normal execution of the current plan step to the canonical [TDD Workflow](../../.agents/skills/test-driven-development/SKILL.md): one planned behavior per cycle, failing test before production code, minimal passing code, all tests green after refactoring; repeat until the step is complete.

## When It Applies

- **The change touches what users see**: the Design Approval Check of `.agent/when/ui.md`. UI rendering code without a verified design link in `## Design Reference` = **Gate FAIL**, back to `/plan`; `Approved: pending` there → ask the user first.
- **Login, password, token, session or role**: `.agent/when/login.md`. **Endpoint**: `.agent/when/api.md`. **Table, schema or migration**: `.agent/when/database.md`.
- **Framework, library or external API**: `.agent/when/external-library.md`.
- **Something fails that should not**: PAUSE, `.agent/when/bug.md`. 2 failed patches → STOP, defer to user.
- **The plan has 3+ independent subtasks, 4+ target files, several modules or parallel workstreams** (`feature` / `architecture-change`, advisory): `.agent/when/parallel-work.md`.

## Mid-Execution Guard

Actual changes exceed the current classification threshold (e.g., `quick-win` touching >2 modules, > 200 lines or adding new directories): AI MUST pause and follow `.agent/when/scope-grows.md` (reverse transition `IMPLEMENTING → CLASSIFIED`, stash first).

## Scope Breach Detection

After all code changes, compare `git diff --name-only` (or equivalent) with the plan's `Target Files`. A file that is not in that list goes into the `Extra:` field of the Scope Divergence line below. Advisory: the user decides.

## Security Quick-Scan (Auto — No User Action Required)

After implementation, AI MUST run `.agent/rules/security_guardrails.md` Always-On checks (§1 A01–A03) + Secret Detection (§3) on all files touched in this implementation step.

- If **CRITICAL/HIGH** findings: append to Post-Execution Report and flag: "🔒 Security issue found — MUST resolve before `/review`."
- If **MEDIUM/LOW** findings: append to Post-Execution Report as informational.

## Post-Execution Report

**Chat response is the compact block below. Do NOT re-narrate what each file changed — the diff is the evidence. Do NOT paste code that was just written.**

```
Files: <list of files touched> (planned: <N>, actual: <M>)
Tests: <command> → <pass/fail>
Checkpoint: <SHA or "(uncommitted)">
Side-effects: <1-line or "none">
⚡ ACX
```

- **Scope Divergence Check**: If actual files ≠ planned files, add: `"⚠️ Scope divergence: planned [N], touched [M]. Extra: [list]. Intentional? (yes/revert)"`
- Potential side-effects: 1 line max. Details go to Work Log `## Known Risk`.
- Run the checks that prove the change; list only the ones you could not run.

`## Phase Summary`: files changed, tests passing, any scope divergence, confidence.

**Next phase (classification-aware)** — `/ship` only when the user asks (`workflow-rules.md` Runtime v1 item 6):
- `feature` / `architecture-change`: proceed to `/review`, then `/test`.
- `quick-win`: MAY end here with inline evidence (review/test optional per `class-in-doubt.md §10.4`).
- `hotfix`: MUST proceed to `/review` then `/test`.
