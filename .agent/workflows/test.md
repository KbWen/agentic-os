---
description: "Full flow, step 5: run and add tests against the spec."
---
# /test

Design and run minimal necessary tests autonomously. Human review is optional, not a gate.

Enter and leave it per `shared-contracts.md §Every Phase` (Phase Verification, `Recommended Skills`, `step test`) and `§Verification Before Completion (5-Gate Sequence)`. No Work Log, because the code came from a request without a command: write and run the tests, report, no log or receipt.

## Step 1: Test Depth

| Class | Tests | Evidence |
|---|---|---|
| `tiny-fix` | inline assertion | diff + 1-line verification |
| `quick-win` | before/after check | diff + behavior before and after, observed in a run, or the named reason no runner exercises it |
| `feature` | unit + integration | test output + verifiable demo steps |
| `architecture-change` | unit + integration + migration + rollback | test output + migration plan + rollback verification |
| `hotfix` | a regression test that fails without the fix | root cause + fix verification |

Changed API: 1 contract + 1 consumer test. Changed data model: 1 migration + 1 rollback test. Several modules: 1 integration test across them. Test ONLY changed behavior; prefer real execution to mocks. More on both: `test-classify.md`.

## Step 2: Which Tests

List them before you write them (`/test-skeleton`), reuse names and the AC map already written, and add only the missing cases:

- At least 1 test per Acceptance Criterion in the spec, 1 regression test per Risk in the plan.
- `feature` / `architecture-change`: the test name carries the AC, for example `test_ac1_user_can_login`, and the list shows which AC maps to which test. ACs without a number: count them in their order, do not edit a frozen spec for that.

## Step 3: Write and Run

Load the skills of this phase, then apply each one's test-phase rules:

- **IF `test-driven-development` is active:** every production piece written during `/implement` has a corresponding test; write missing tests NOW before proceeding. All tests MUST pass, no known failures.
- **Login, password, token, session or role**: the `/test` cases of the skill `auth-security`. **Endpoint**: those of `api-design`. All of them are mandatory where they apply. **Table or migration**: `.agent/when/database.md`. **UI**: `.agent/when/ui.md`.
- **A test fails that should not**: PAUSE test writing, `.agent/when/bug.md`. 2 failed patches → STOP, defer to user.
- **No test runner installed?** `.agent/when/no-test-runner.md`. `feature` / `architecture-change` / `hotfix`: manual evidence is NOT permitted without explicit user sign-off.

Test code goes where the project has its tests and is named as they are. Run all tests through the recorder, which keeps the result and the state of the code it tested:

```bash
python .agentcortex/tools/record_test_run.py run --worklog .agentcortex/context/work/<worklog-key>.md -- <test command>
```

## Step 4: Adversarial Test Cases (Auto-Triggered)

Not for `tiny-fix` and `quick-win`. After standard tests pass: the cases that `.agents/skills/red-team-adversarial/SKILL.md` §When to Use asks of the class (`architecture-change` also Beast Mode), where possible as actual test code alongside the others. Results: `--red-team`.

## Step 5: Persist Evidence (Hard Gate)

The log holds actual test output (pass/fail, counts, command), not narrative claims; the AC map; demo steps with the expected result. `architecture-change` also migration, rollback and side-effect check; `hotfix`: root cause, fix, regression test. An untested AC = the phase does not pass.

```bash
python .agentcortex/tools/work_record.py step test --did "<passed/failed, AC coverage, adversarial result>" --evidence "<test files; AC → test; demo steps>" --red-team "<result>"
```

Next is `/ship`, which waits for the user to ask.

**Reverse edge**: if tests are still red after debugging, or the fix changed product code, even with a green rerun, go back to `/implement`, and **`/review` MUST run again** before `/test`: the earlier review did not see this code. Record it in that order: `step test --verdict FAIL`, `step implement`, `step review`, `step test`. Only `/test` was asked for: record the FAIL with `--feedback "<test: cause, file:line>"`, report it and change no product code.

## Output

```
Commands: <comma list>
Result: <passed>/<total> passed, <failed> failed
AC coverage: <AC-N covered | delta since /implement>
Adversarial: <pass | findings recorded in Work Log | n/a>
Unresolved: <1-line or "none">
```

A failing test: 1 line each, `<test_id>: <1-line cause>`.
