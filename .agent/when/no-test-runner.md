# No Test Runner

**Open when** the project has no test runner. A failing suite is never "no runner".

- **`feature` / `architecture-change` / `hotfix`**: fallback is NOT permitted without explicit user sign-off. Output: `"⚠️ No test runner available. This task tier requires automated tests. Confirm: proceed with manual-trace-only evidence? (yes/no — record in Work Log Drift Log if yes)"`. Gate receipt may only be written after the user confirms. Record the sign-off in `## Drift Log`: `"Manual-test fallback: user confirmed no test runner available on <ISO-date>"`. Then follow steps 1–6 of the fallback procedure below. The sign-off is the user accepting manual-trace evidence in place of an automated run; `engineering_guardrails.md §12.2` still forbids shipping on a red linter, or on a red suite where one exists — a failing suite is never "no runner".
- **`quick-win`**: if the environment is provably read-only or network-isolated AND no test framework is present, use the fallback below. "Cannot be added" requires a concrete reason (read-only fs, sandboxed env) — not convenience. Record in Work Log `## Drift Log`: `"No-test-runner fallback: quick-win — <reason> — <ISO-date>"`.
- **`tiny-fix`**: `tiny-fix` has no Work Log — the Drift Log write required by the fallback procedure is not available. If no test runner is present, reclassify as `quick-win` and restart from bootstrap before proceeding (workflow-rules.md §Classification Freeze: escalation requires rollback to `CLASSIFIED`).

  Fallback procedure (all tiers — sign-off already obtained above for feature/arch-change/hotfix):
  1. State explicitly: "No test runner available — using manual verification."
  2. For each AC, manually trace through the code path and record expected vs. actual behavior.
  3. Record as evidence: `Manual trace: AC-N — input: <X>, expected: <Y>, code path: <file:line>`.
  4. Record in Work Log `## Known Risk`: `"No automated tests — manual trace only"`.
  5. Gate receipt:
     - **`quick-win`**: write `Verdict: PASS` (Gate 2 satisfied by manual-trace + Drift Log record per the Gate 2 exception below).
     - **`feature` / `architecture-change` / `hotfix`** (sign-off recorded): write `Verdict: PASS`, and record `Manual trace only — no test runner; user accepted <ISO-date>` under `## Test Gate Results`. No recorded sign-off → no receipt; STOP.
  6. Do not run tests; continue in `test.md` at **Step 4** where the tier requires it (adversarial cases as manual traces), then the 5 gates of `shared-contracts.md` and **Step 5**.

**Gate 2 exception — confirmed manual-trace fallback only**: If the no-test-runner fallback was invoked AND its Drift Log record was written (for `feature` / `architecture-change` / `hotfix` that record is the user's sign-off), Gate 2 ("ALL tests must pass") is satisfied by the recorded Drift Log entry + manual-trace evidence. Proceed to Gate 3 without requiring automated test output. (`tiny-fix` with no test runner must escalate to `quick-win` before `/test`.)
