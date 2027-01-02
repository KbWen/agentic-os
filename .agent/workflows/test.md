---
description: Workflow for test
---
# /test

Design and run minimal necessary tests autonomously: classify depth, generate skeletons, write tests, run adversarial cases, persist evidence. Human review is optional, not a gate.

Enter and leave it per `shared-contracts.md §Every Phase` (Phase Verification): lock, `Current Phase: test`, `Recommended Skills`; at the end the 5 gates (§Verification Before Completion), the line in `## Phase Summary` and the receipt (`- Gate: test | Verdict: PASS | Classification: <tier> | Timestamp: <ISO>`).

## Step 1: Auto-Classify Test Depth

By `Classification:` in the active Work Log (none: infer it from the scope of changes):

| Class | Tests | Evidence |
|---|---|---|
| `tiny-fix` | inline assertion | diff + 1-line verification |
| `quick-win` | before/after check, skeleton recommended | diff + behavior before and after, observed in a run, or the named reason no runner exercises it |
| `feature` | unit + integration, skeleton first | test output + verifiable demo steps |
| `architecture-change` | unit + integration + migration + rollback, skeleton first | test output + migration plan + rollback verification |
| `hotfix` | a regression test that fails without the fix | root cause + fix verification + retro |

Changed API: 1 contract + 1 consumer test. Changed data model: 1 migration + 1 rollback test. Several modules: 1 integration test across them. Test ONLY changed behavior; prefer real execution to mocks. More on both: `test-classify.md`.

## Step 2: Generate Test Skeleton

Before the test code (`/test-skeleton`): name, objective, type, preconditions/mocks and verification method of each test. Reuse test names and the AC map already written (plan skeleton, TDD tests) and add only the missing cases:
- At least 1 test per Acceptance Criterion in the spec
- At least 1 regression test per Risk identified in the plan
- Name tests descriptively so failures are self-documenting

### Spec-Test Traceability (feature / architecture-change only)

When generating test skeletons for `feature` or `architecture-change` tasks:
1. Each spec AC SHOULD have a stable identifier (e.g., `AC-1`, `AC-2`). If missing, assign them.
2. Test files SHOULD include `spec_ref: docs/specs/<feature>.md` in frontmatter or a top-of-file comment.
3. Individual test functions SHOULD reference the AC they verify (e.g., in the test name or docstring: `test_ac1_user_can_login`).
4. Output an AC coverage map in the test skeleton showing which AC maps to which test(s).

`tiny-fix`, `quick-win`, and `hotfix` are exempt from this traceability requirement.

## Step 3: Skill-Aware Test Implementation (Auto-Enforced)

Load the skills of this phase, then apply each one's test-phase rules:

- **IF `test-driven-development` is active:** Verify every production piece written during `/implement` has a corresponding test; write missing tests NOW before proceeding. All tests MUST pass after completion — no known failures allowed.
- **Login, password, token, session or role**: the mandatory cases of `.agent/when/login.md`. **Endpoint**: `.agent/when/api.md`. **Table or migration**: `.agent/when/database.md`. **UI**: `.agent/when/ui.md`.
- **A test fails that should not**: PAUSE test writing, `.agent/when/bug.md`. 2 failed patches → STOP, defer to user.
- **No test runner installed?** `.agent/when/no-test-runner.md`. `feature` / `architecture-change` / `hotfix`: manual evidence is NOT permitted without explicit user sign-off.

Write test code to the project's test directory (e.g., `tests/`, `__tests__/`, or project convention). Follow naming conventions from `.agentcortex/docs/TESTING_PROTOCOL.md` if it exists; otherwise use reasonable defaults.

Run all tests (with Python, via `.agentcortex/tools/record_test_run.py run --worklog <log> -- <cmd>`). Capture pass/fail output as evidence.

## Step 4: Adversarial Test Cases (Auto-Triggered)

Not for `tiny-fix` and `quick-win`. After standard tests pass:

1. Read the auto-trigger matrix from `.agents/skills/red-team-adversarial/SKILL.md` §When to Use; `architecture-change` also activates Beast Mode (concurrency stress, resource exhaustion, fault injection).
2. Generate adversarial test cases using the table format from the skill file. Where possible, implement them as actual test code alongside standard tests.

## Step 4b: Verification Before Completion (Auto-Enforced)

The 5 gates (`shared-contracts.md §Verification Before Completion`), always. Here Scope = no untested AC; Evidence = the test output, truncated, with counts and command; Communication = "Test phase complete. [N] tests pass, [M] AC covered."

## Step 5: Persist Evidence (Hard Gate)

- Work Log MUST record: `Test Files: [list of test file paths]`
- Work Log MUST contain actual test output (pass/fail), not narrative claims — under the fallback, the manual-trace record
- `## Evidence` holds: command, counts, AC coverage (AC → test), demo steps with the expected result; `architecture-change` also migration, rollback and side-effect check; `hotfix`: root cause, fix approach, regression test, retro
- If adversarial testing ran, record results under `## Red Team Findings`
- State transition: next is `/ship`, which waits for the user to ask.
  - Reverse edge only: if tests are still red after debugging, or the fix changed product code (Step 3) even with a green rerun, go back to `/implement` (record in Drift Log). After implement completes, **`/review` MUST run again** before returning to `/test` — a test-triggered implement loop resets the REVIEWED state, so the prior review receipt is stale. Do not skip re-review.

## Output Compression Rule

**Chat response is the compact block below. NO full test log pasted in chat — the log lives in the Work Log `## Evidence` section.**

```
Commands: <comma list>
Result: <passed>/<total> passed, <failed> failed
AC coverage: <AC-N covered | delta since /implement>
Adversarial: <pass | findings recorded in Work Log | n/a>
Unresolved: <1-line or "none">
```

- Do not reprint the full test skeleton or the AC list — they are in the Work Log.
- If a test fails, 1 line per failure: `<test_id>: <1-line cause>`. Truncated traceback (most diagnostic 10 lines) goes to Work Log.

`## Phase Summary`: tests passed/failed count, AC coverage, adversarial result.
