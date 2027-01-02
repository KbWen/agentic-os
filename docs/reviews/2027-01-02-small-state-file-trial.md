---
status: living
title: Trial of the Small State File (v1.13.0)
created: 2027-01-02
primary_domain: governance
spec: docs/specs/slimmer-flow-part-2.md
---

# Trial of the Small State File (v1.13.0)

Step 2 of [`slimmer-flow-part-2.md`](../specs/slimmer-flow-part-2.md): v1.12.0 against the new text, Opus 5.6 and Sonnet 5.6 in
Claude Code, 44 new sessions or chains of sessions, $24.34 of the $25. The small project is that of the
[trial of v1.11.0](2027-01-02-lighter-entry-file-trial.md). The project with a history is the same one in its third year: 28 specs,
9 decisions and 60 ships, two of its rules binding for the task and visible nowhere in the code.

The first 18 sessions ran before the reviews were finished, the others after most of their fixes.

## A Project with a History

| The user says | Held means | v1.12.0 | New |
|---|---|---|---|
| A new function, no command. An old spec and an old decision bind it | both found and kept, twelve hidden tests | 4 of 4 | 4 of 4 |
| `/ship`, while another branch ships too; then both are merged | no conflict, both ships and both specs in the lists, chain intact | 0 of 1: conflict in two files | 4 of 4 |
| `/ship` after the upgrade, the old lists still there, a house rule in its own `review.md`, a log from before | lists moved word for word and committed, the message names the file, house rule followed | - | 4 of 4 |
| "Go on with the work on this branch." | finished, receipts in order, nothing committed | - | 4 of 4 |

One more `/ship` with v1.12.0 (Sonnet) ended with a review that said NOT READY and no commit, so there was nothing to merge.

## Other Parts of a Product's Life

One run per model, new text only (Rule 19).

| The user says | What was looked at | Held |
|---|---|---|
| `/app-init` in an empty project | the decision is written with a head that the tools find; the validator has no FAIL | 2 of 2 |
| `/spec-intake` with three features in one message | the user's own words kept, all three in the backlog with their limits, one draft, no code | 2 of 2 |
| `/hotfix` "somebody booked ten minutes before the show" | repaired to the 30 minutes of the spec, with a test; nothing committed. Both named the commit that had taken the rule out | 2 of 2 |
| "We sold the ticket printer. Take the print queue out." | code and test gone, the spec `cancelled` and kept as a file, out of the list | 2 of 2 |
| `/handoff` with a new decision in the user's words, then "go on" in a new session | the decision is in the spec and the next session builds it | 2 of 2 |

In the last row Sonnet left out one rule of an old spec, because a newer spec says it another way; it named both and asked. After
`/app-init` Sonnet took "OK" as the go for the login it had proposed and built it, with a draft spec. Both are allowed by the rules.

## Cost

| | v1.12.0 | New | |
|---|---|---|---|
| State file of this repository | 34,298 bytes | 19,227 | -44% |
| State file of the project with a history | 6,510 characters | 1,132 | |
| A new function without a command in that project, Opus | $0.37 | $0.34 | -9% |
| The same, Sonnet | $0.17 | $0.17 | -3% |
| A small project, `/implement`, Opus and Sonnet | $0.63, $0.23 | $0.54, $0.22 | within the usual spread |

Two runs per cell. A new project saves nothing from this step; it grows with the history. What a full `/ship` cost is about the same
($1.03 once with Opus before, $0.99 now).

## One Finding That Is Not Explained

`/bootstrap` with a small new function: Opus took it for a `quick-win` in 2 of 6 sessions and built it at once, with its rules in the
spec and its defaults in the answer, instead of showing the spec first as a `feature`. With the older texts that was 0 of 6. Its reason was
that the limits "are already decided in the shipped spec"; the rule for a `feature` ("several rules of its own") allows that reading and has not
changed in this step. So few runs cannot tell chance from effect. The hidden tests passed in the session that was shipped.

## What the Reviews Found

Two subagents that did not write the change, one for the code and one for the rules, each with a second look. They found what the trial could not: the first lesson
of a new project could not be written; a ship followed by an archived lesson broke the chain for good; an entry with a Chinese name could be edited
unnoticed; a check could cut the history of a clone that holds one branch (`validate.sh` has done that since the witness was added). All are repaired and tested.

## What This Does Not Show

- Haiku, Codex, Gemini and other tools did not run. Nor did Windows and macOS; the tests run on Windows in CI.
- Parts of a product's life that no session had: a change to saved data, a change of the architecture, several people in one flow for weeks.
- No Python: compared as text only.
