---
status: living
title: Where the Rules of the Full Flow Go in Step 3
created: 2027-01-02
primary_domain: governance
spec: docs/specs/slimmer-flow-part-2.md
---

# Where the Rules of the Full Flow Go in Step 3

Rule 16 of [`slimmer-flow-part-2.md`](../specs/slimmer-flow-part-2.md): this list was written **before** the first line changed. Every
sentence of v1.13.0 in the guardrails, the shared rules, the phase files, `spec-intake.md`, `app-init.md` and three skills is in
[`2027-01-02-step-3-duties.tsv`](2027-01-02-step-3-duties.tsv), with what becomes of it. Four subagents made it, one per group of files.

| Result | Sentences |
|---|---|
| Stays, in the same or fewer words | 1210 |
| Title, table head, example: no duty of its own | 734 |
| The same duty stands elsewhere | 473 |
| The command `work_record.py` does or checks it | 239 |
| Needed only under a condition: in `.agent/when/` | 141 |
| General knowledge | 65 |
| A duty that goes or gets weaker | 85 |

**Compared with each other**, 63 sentences were "the same elsewhere" on both sides, or the other side goes to the command; both would have been
deleted. Among them: no commit with red tests, no code in bootstrap, no PASS of a NOT READY review. They stay.

## What the Owner Agreed To

The owner approved these by number on 2027-01-02, with a cap of $40, later $50, for the trial.

| # | Rule of v1.13.0 | From now on |
|---|---|---|
| 1 | All new behavior behind a feature flag or a config key | Only what is hard to undo, or on request |
| 2 | Same input, same output; randomness controllable | Gone |
| 3 | No look-ahead bias, exact temporal order | Only for time series and backtests |
| 4 | Everything in one file first | Gone; no early abstraction stays |
| 5 | `/brainstorm` before every `feature` | Only while the direction is open |
| 6 | Official docs before every use of a framework | When the version matters, when unsure, after an error |
| 7 | Flag a diff above 100 lines | Gone; the limit of 200 lines in `scope-grows.md` stays |
| 8 | Intake: lenient on guesses early, discourage scope late | Gone |
| 9 | A skill the user names is refused because of the class | The user decides |
| 10 | 2 to 5 empty domain documents at `/app-init` | Only with content |
| 11 | Read the whole file before a change, record purpose and exports | Read what changes and what it affects; no record |
| 12 | Search every new file name in the project and log it | Never overwrite an existing file |
| 13 | Shared rules read again in every phase | Once per conversation |
| 14 | Log every re-read | Gone |
| 15 | Skill notes, "Applying ...", the skill index first | Gone; open the skill |
| 16 | Read plan with estimates, skipped advisories, a log entry per step | Gone; each step is still validated |
| 17 | Spec drift linter before the review | Gone: it looks for file names in the spec, which the spec must not have |
| 18 | `spec_ref` in every test file | Gone; the test name has the AC |
| 19 | A retro after every hotfix | Only after a repeatable lesson |
| 20 | `karpathy-principles` for every task | When the user names it |
| 21 | Suggest a new conversation at every phase boundary | When the context gets full |
| 22 | `/recap`, a guide mode that `/bootstrap` does not have | Gone |
| 23 | `/handoff`: second summary, merge advice, cost explanation, "already complete" | Shorter; a second handoff writes the resume block again |
| 24 | `/sync-docs` hint at every ship, the general test protocol, a shipped spec read for style, answers twice in the spec, list of project skills, second offer of `/test-skeleton`, the old note on Codex Web | Gone (Codex Web: after a check) |

## Repaired on the Way

Places that contradicted each other. Where one was stricter, the stricter one holds.

- `/ship` no longer changes a spec to match the code: repair the code, or ask.
- A new rule is written into the spec for every class, `quick-win` too.
- A spec that is merged into another or split becomes `cancelled`, so its old rules stop binding.
- One way to make the name of a Work Log.
- Medium security findings, test results and a missing rollback plan: one place and one consequence each.

## After the Change

Two subagents compared old and new text sentence by sentence, two others worked by the new text and tried to break the command. What they missed in the new
text, or found weaker than the list says, is back or repaired; among it: an unapproved spec stays a `draft` at `/ship`, one unproven row blocks a small task too,
a canceled task can be archived, `/brainstorm` comes before a change of the architecture, and a file that cannot be written is no held lock. The test cases
for logins and endpoints stand in the skills `auth-security` and `api-design`; `login.md` and `api.md` are for a project whose own version has none.
