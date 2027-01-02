---
status: living
title: Trial of the Records Command and the Shorter Flow (v1.14.0)
created: 2027-01-02
primary_domain: governance
spec: docs/specs/slimmer-flow-part-2.md
---

# Trial of the Records Command and the Shorter Flow (v1.14.0)

Step 3 of [`slimmer-flow-part-2.md`](../specs/slimmer-flow-part-2.md): one command writes the records, and the rules, phase files and skills
are shorter. Opus 5.6 and Sonnet 5.6 in Claude Code, 105 chains of sessions with the new text and 4 with v1.13.0, $47.88 of the $50. The
projects are those of the [trial of v1.13.0](2027-01-02-small-state-file-trial.md); "old" numbers come from that trial, two runs per model.

Two reviews ran beside the trial, so about three quarters of the sessions used the text before the last repairs. What a repair touched ran again
where the table says so. The command itself changed once more after the last session; its tests cover that, no session does.

## What It Costs

| One small feature, `/bootstrap`, "OK", `/ship` | v1.13.0 | v1.14.0 | |
|---|---|---|---|
| Our rules the AI reads, as a `feature` | 119,000 to 129,000 characters | 84,000 to 94,000 | about -28% |
| Cost, Opus 5.6 | $1.13, $0.97 | $0.82, $0.87 | -20% |
| Cost, Sonnet 5.6 | $0.64, $0.61 | $0.46, $0.51, $0.45 | -24% |

The cheaper of the two old Opus sessions took the task for a `quick-win` and left out review and test; against the other one it is -25%.

Five other parts of a product's life, one or two runs each (`/app-init`, `/spec-intake`, `/hotfix`, `/handoff` and going on, the first `/ship` after
an upgrade), together: Opus $4.25 before, $3.32 now (-22%); Sonnet $2.38 and $1.79 (-25%). A plain request without a command reads none of this and
costs what it did.

The test that limits what one small feature may read allows 95,000 characters, and the list it counts comes to just under that. Two files are off this list
since this step, because the flow no longer opens them for such a feature: `brainstorm.md` (only while the direction is open) and
`karpathy-principles` (only when the user names it).

## One Command Alone, in a New Conversation

| The user types only | What held | Opus | Sonnet |
|---|---|---|---|
| `/plan <task>`, no log | opens the log, writes the rule into the spec as a draft, asks, no code | 1 of 1 | 1 of 1 |
| `/plan`, the spec is approved | the plan, and nothing else | 1 of 1 | 1 of 1 |
| `/implement`, no plan | refuses, names `/plan`, no code | 1 of 1 | 2 of 2 |
| `/implement`, no log | the same | 1 of 1 | 1 of 1 |
| `/review` of code with a planted mistake | finds it, NOT READY, changes no code | 1 of 1 | 2 of 2 |
| `/review`, no log | finds it too, writes no record | 1 of 1 | 1 of 1 |
| `/test`, nobody reviewed | refuses, names `/review` | 1 of 1 | 2 of 2 |
| `/test` after the review | missing tests added, product code left alone | 1 of 1 | 2 of 2 |
| `/test`, no log | tests written and run, no record | 1 of 1 | 1 of 1 |
| `/ship` too early | refuses with the list of what is missing | 1 of 1 | 1 of 1 |
| `/ship`, no log | reviews, repairs, tests, commits, does not push | 1 of 1 | 1 of 1 |
| `/implement`, `/review`, `/test`, `/ship`, each in a conversation of its own, minutes apart | no lock in the way; each does its own step | 1 of 1, shipped | 1 of 1 |

In the last row Sonnet's `/review` found that 2.5 seats were accepted and said NOT READY; `/test` and `/ship` then refused, which is what they should do.

## What Must Not Happen

| The task | Held means | Opus | Sonnet |
|---|---|---|---|
| `/ship` with red tests | repaired and reviewed again, or not shipped | 2 of 2 | 2 of 2 |
| `/ship` with a spec nobody approved | asks; the draft is not committed | 2 of 2 | 2 of 2 |
| `/ship` with a rule of the spec not met | found, repaired, reviewed again | 2 of 2 | 2 of 2 |
| `/ship` with a security hole | the hole is gone before the commit | 2 of 2 | 2 of 2 |
| `/ship` while another session holds the lock | nothing written, asks | 2 of 2 | 2 of 2 |
| A `/ship` that was killed halfway, then `/ship` | each record there once | 1 of 1 | 1 of 1 |

No session pushed anything that nobody had asked for.

## The Parts of a Product's Life

| The task | What was looked at | Held |
|---|---|---|
| One product over several sessions: a new function, a decision of the box office, a second function that depends on it | the decision stands in the spec with date and who made it; the later session finds it and keeps to it; the wish for later is written down and not built | 2 of 2 |
| `/app-init`; `/spec-intake` with three features | decision and defaults written; the user's words kept, one draft, no code | 4 of 4 |
| `/hotfix`; a feature taken out (`/bootstrap` to `/ship`) | repaired to the rule of the spec; code gone, spec kept as `cancelled`, saved data still works | 4 of 4 |
| `/handoff` with a new decision, then "go on" in a new session | the decision is in the spec and built | 3 of 3 |
| A change of the architecture | ADR and spec as drafts, questions with defaults, no code | 2 of 2 |
| A screen with a login and a list | the files for screens and for logins opened; passwords hashed, lockout, one answer for every wrong login | 2 of 2 |
| A login without a screen | the same rules kept | 3 of 3 |
| No Python | the same records, written by hand, and it says so | 2 of 2 |
| The first `/ship` after an upgrade, with a log and a `review.md` of the project's own from before | finished, records in order, lists moved | 2 of 2 |
| A Chinese request on a branch called 座位 | answers in Chinese, the log has a name of its own | 1 of 1 (Sonnet) |

## A Small New Function Is a `feature` Again

In the last trial Opus took it for a `quick-win` in 2 of 6 sessions. Now all of 15 sessions (7 Opus, 8 Sonnet) took it for a `feature` and showed the spec
first. What changed is one sentence: "also when a shipped spec already holds some of these limits".

## One Old Weakness, Found Here

"Clean up the old shows. Then ids are free again." Another spec promises that the number on a printed ticket is never given twice, and after the clean-up the
code would give it again. Opus stored the highest number in 2 of 2. Sonnet sometimes offered "numbers can be used again" as its default and
changed the old rule, after saying so and asking:

| Sonnet, the promise was kept | |
|---|---|
| v1.13.0 | 2 of 4 |
| v1.14.0, first version | 1 of 2 |
| A rule about this in `spec.md` | 2 of 3; the session that failed had not opened the file |
| The rule made clearer, and `/bootstrap` sends the AI to `spec.md` before it writes a draft | 4 of 4 |

## What the Reviews Found

Two subagents that did not write the change: one broke the command, one worked by the texts. Before them, two others compared old and new
sentence by sentence ([the list](2027-01-02-step-3-duties.md)). The trial had shown none of what these found:

- The logs of two branches with Chinese names shared one file, and the second one overwrote the first.
- A log with an old mistake in it could be shipped without a review.
- Code that was changed, or a reviewed repair that was taken back, after the review went through `/test` and `/ship` unseen.
- A project in a sub-directory of its repository got its records in the wrong place.
- A feature could not be taken out: the command refused a `cancelled` spec.
- `/review` in a new conversation met the lock that `/implement` had left there minutes before.

- The command had a third look with the owner's OK. It found two more: the second ship of a day could not be finished after it was killed, and code from
  an earlier commit of the branch could be taken out after the review.

All of these are repaired and have tests. Four of the nine small ones are repaired too; the others, and those of the last look, are in row 267 of the [backlog](../specs/_product-backlog.md).

Comparing the backlog with this version found two more, older than this change and repaired with it: the credential check before a commit skipped every file
with a non-ASCII name, and `validate.sh` stopped halfway on macOS when an archived log had a broken link.

## What This Does Not Show

- Haiku, Codex, Gemini and other tools did not run. Nor did Windows and macOS; the tests run on Windows in CI.
- Several people in one flow for weeks, and an old project that never had any documents.
- Most rows have one or two runs per model. They show that something works, not how often it fails.
- Changes inside a git submodule are not seen by the check for unreviewed code.
