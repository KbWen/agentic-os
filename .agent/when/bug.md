# A Bug, an Error, Unexpected Behavior

**Open when** `systematic-debugging` is active: something does not work as it should, in the task itself or on the way. Skill: `.agents/skills/systematic-debugging/SKILL.md`.

**After the second failed patch**: stop, and show only the changed code blocks, the call relationships and how the behavior differs; no story about it. The user decides how to go on.

## In `/implement`

- PAUSE implementation; apply the skill's Four-Phase Process: MFR (Minimal Reproducible Failure: at most 3 steps, expected vs. actual) before any fix, falsifiable hypotheses tested ONE variable at a time, minimal fix + regression test. Log each failed patch in the Work Log as `Patch Attempt [N]: <result>`; 2-Strike ESC (`engineering_guardrails.md` §8.1): 2 failures → STOP, defer to user.
- Resume implementation only after root cause is confirmed with evidence.

## In `/test`

- Only `/test` was asked for: find the cause, leave product code as it is, and report (`test.md`, Reverse edge).
- PAUSE test writing; apply the skill's Four-Phase Process: MFR (Minimal Reproducible Failure: exact failure message, inputs, stack trace) before any fix, falsifiable hypotheses tested ONE variable at a time, minimal fix, then re-run all tests to confirm no regression. Log each failed patch in the Work Log as `Patch Attempt [N]: <result>`; 2-Strike ESC (`engineering_guardrails.md` §8.1): 2 failures → STOP, defer to user.
- Resume test implementation only after root cause is resolved with evidence. A fix that itself edits a path outside test files, fixtures and test config is a product change (judge by the fix's own files, not the working-tree diff): take the reverse edge of `test.md` Step 5.
