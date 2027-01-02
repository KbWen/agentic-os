---
description: "Full flow, step 3: build what the plan says."
---
# /implement

> Hard Gate: state >= `IMPLEMENTABLE` (the log has a plan PASS). None → say that `/plan` is missing; a task that was given with the command: do `/plan` first, in the same turn.

Enter and leave it per `shared-contracts.md §Every Phase` (Phase Verification, `Recommended Skills`, `step implement`) and `§Verification Before Completion (5-Gate Sequence)`.

**Resume-after-review**: the last review is NOT READY → read Work Log `## Review Feedback` before writing any code. The scope is ONLY the UNPROVEN/blocking rows; do NOT re-implement passing items. Then `/review` again for a PASS before `/test` or `/ship`, quick-win included.

## Direct Execution Rule

- The gate passes: implement in the same turn. STRICTLY restricted to the target files of the plan. Patterns, documents and specs were looked up in `/plan`; that proves insufficient: `/research`.
- Exactly ONE plan step at a time; validate each immediately. Deviating from the plan: update the plan BEFORE proceeding (`--note`).

## Before Code

1. `## Global Lessons` in `.agentcortex/context/current_state.md`: a HIGH-severity trigger matches the step → record risk and mitigation (`--risk`) first.
2. Apply the active skills. A loaded skill **changes how you implement**, not just what you say.
3. *(feature / architecture-change)* A step appears to conflict with a Spec Non-goal: say so and choose the step that keeps the Non-goal; ask only if none exists.
4. **Confidence Gate** for THIS step (`engineering_guardrails.md` §4.1): `<80%` STOP and clarify; `80–90%` state the assumption first.

**IF `test-driven-development` is active:** Switch normal execution of the current plan step to the [TDD Workflow](../../.agents/skills/test-driven-development/SKILL.md): one planned behavior per cycle, failing test before production code, minimal passing code, all tests green after refactoring; repeat until the step is complete.

## When It Applies

- **The change touches what users see**: the Design Approval Check of `.agent/when/ui.md`. UI rendering code without a verified design link in `## Design Reference` = **Gate FAIL**, back to `/plan`; `Approved: pending` there → ask the user first.
- **Login, password, token, session or role**: the skill `auth-security`. **Endpoint**: `api-design`. **Table, schema or migration**: `database-design` and `.agent/when/database.md`.
- **A new library, an external API, or a framework call that depends on its version, that you are not sure of, or that failed**: `.agent/when/external-library.md`.
- **Something fails that should not**: PAUSE, `.agent/when/bug.md`. 2 failed patches → STOP, defer to user.
- **The plan has 3+ independent subtasks, 4+ target files, several modules or parallel workstreams** (`feature` / `architecture-change`, advisory): `.agent/when/parallel-work.md`.
- **Actual changes exceed the class** (e.g., `quick-win` touching >2 modules, > 200 lines or adding new directories): AI MUST pause and follow `.agent/when/scope-grows.md`.

## Before You Report

- **Scope**: compare `git diff --name-only` with the plan's `Target Files`. A file that is not in that list: `"⚠️ Scope divergence: planned [N], touched [M]. Extra: [list]. Intentional? (yes/revert)"`; the phase passes when the user said yes or it is reverted. Tests and the spec of this task are no divergence.
- **Security Quick-Scan**: `.agent/rules/security_guardrails.md` Always-On checks (§1 A01–A03) + Secret Detection (§3) on all files touched. **CRITICAL/HIGH**: "🔒 Security issue found — MUST resolve before `/review`." **MEDIUM/LOW**: in the report, as informational.

```bash
python .agentcortex/tools/work_record.py step implement --did "<files changed, decisions>" --confidence <N> --evidence "<command: result>"
```

## Post-Execution Report

Do NOT re-narrate what each file changed and do not paste code: the diff is the evidence.

```
Files: <list of files touched> (planned: <N>, actual: <M>)
Tests: <command> → <pass/fail>
Side-effects: <1-line or "none">
⚡ ACX
```

List only the checks you could not run.

**Next phase**: `/ship` only when the user asks. `feature`, `architecture-change`, `hotfix`: `/review`, then `/test`. `quick-win`: MAY end here with inline evidence.
