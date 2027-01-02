# Somebody Else Reviews

**Open when** the task is an `architecture-change`, the user wants somebody other than you to review, or brings a review from elsewhere.

## Start the Reviewer

A subagent that did not write the code. Start a new one; one that already took part in `/implement` is not independent. Its prompt holds these lines and nothing else: no reasons why the code is as it is, nothing more from the Work Log.

```
Review a change you did not write. Read only: change no file, write no record, start no other agent.
Change: `git diff <Diff Base SHA>`, new files: <names | none>
Spec: <path | none>
The user's words: <User request (verbatim), all of it>
Classification: <tier>
Rules: `.agent/workflows/review.md` from `What Blocks` to `Self-Check Protocol`, and <the project's rule files for this kind of code | none>
Return: the Burden of Proof table; each finding with severity, file:line and what it breaks, or an input and its wrong result; the verdict.
```

Check each finding against the code; one you do not take stands with its reason in `## Review Feedback`. The records and the receipt you write yourself, with `Reviewer: subagent` there.

- **Your tool cannot start a subagent**: review it yourself, and say so.
- The external signal that an `architecture-change` needs besides: `review.md §Who Reviews`.

## The Second Round

- **Second round** with a subagent: the same one looks at the fixes and what they touch (cannot be reached again: a new one, with the findings of the first). Something new outside them blocks only with an input and its wrong result, an unproven rule of the spec, or a CRITICAL or HIGH security finding.
- Only unproven rules are left after it: write a test for each and let the same reviewer look at these tests, once. All proven: the receipt is PASS.
- Still blocked then: ask the user, naming your default. Their OK says what to change next and allows one more look at it. What it cannot do: `review.md §What Blocks`.

## A Review From Elsewhere

A review the user ran outside this phase (for example a paid cloud review) goes to `## External References`: `External Review: <tool> <run-id> — <verdict>`. It counts as evidence only if the user confirms that it applies to the current head. Its findings you check against the code like any other.
