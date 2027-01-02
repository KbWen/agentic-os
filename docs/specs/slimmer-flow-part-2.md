---
status: shipped
title: A Slimmer Flow, Part 2
created: 2027-01-02
classification: architecture-change
primary_domain: governance
backlog: 260
extends: docs/specs/slimmer-flow.md
signal_tier: T1
---

# A Slimmer Flow, Part 2

EXTENDS [`slimmer-flow.md`](./slimmer-flow.md). Its Rules 1 to 15 stay.

The owner approved the rules and Step 1, with its cap of $40, on 2027-01-02, and on the same day Step 2, with a cap of $25.
Step 3 gets a report of the step before and an OK of its own.

## Goal

Who types `/bootstrap` gets the same protection and the same result, for about a third less. Who has used Agentic OS for
months no longer pays for that history in every session.

**Measured** on 2027-01-02: one small feature from `/bootstrap` to `/ship` with the text of v1.11.0, two sessions each
with Opus 5.6 and Sonnet 5.6, from the recorded sessions of
[the last trial](../reviews/2027-01-02-lighter-entry-file-trial.md).

| Where the money goes | Opus, $1.52 and $1.57 | Sonnet, $0.99 and $0.90 |
|---|---|---|
| Reading our rules: about 200,000 characters, 80,000 tokens | 51% and 54% | 46% and 47% |
| Writing the records, and what those commands print | 17% and 10% | 17% and 15% |
| What every session starts with | 6% | 7% |
| The rest: thinking, answers, the code itself | 25% and 29% | 30% and 27% |

- 6 to 12 of the 15 to 23 steps do nothing but records. In three of the four sessions the AI first wrote itself a small
  script for them.
- In all four sessions a long rule text was cut off when it was printed and had to be read again.
- The state file of this repository, with months of history, is 34,500 characters: about 14,000 tokens in every session, also for a plain
  request. 14,200 of these characters are indexes and history.

## Rules

**A. Read what the task needs (Step 1)**

1. A phase file holds what every task in that phase needs. What holds only under a condition is in a file of its own, and
   the phase file keeps one line: the condition, and which file to open then. Conditions are for example: UI work, no Python,
   no test runner, a resumed log, a declared knowledge base, a domain document.
2. What protects the user does not move behind a condition: the stops, the OK on the spec, the security checks, what blocks
   a review, "no PASS for a step that did not take place".
3. The same duty stands in one place. A file that needs it points there.
4. One small feature from `/bootstrap` to `/ship` reads at most 130,000 characters of our rules after Step 1, and at most
   95,000 after Step 3. No phase file is longer than 15,000 after Step 3. Tests hold the limits.
5. The commands stay as they are: `/plan`, `/review`, `/ship` and the others, each with its own file. *(Instead of "one file per
   kind of work", planned in Part 1: a command typed in a new session would read the whole flow, and projects that changed a
   phase file would lose their change. The length costs, not the number of files.)*

**B. The state file holds the state, not the history (Step 2)**

6. `current_state.md` keeps what is true now: the project, its rules, the backlog, the lessons. The list of specs and the
   list of ADRs come from the heads of the files themselves (`status`, `title`), and the list of ships from the archive
   index. Nobody writes them by hand, and one command prints them.
7. Two branches that each add a spec or ship something do not conflict in these lists. (#259)
8. An old state file stays valid. Its lists move at the first `/ship` after the upgrade, word for word, into the archive,
   and the closing message says so. Nothing is deleted.

**C. One command writes the records (Step 3)**

9. `start`, `step <phase>` and `ship`. The AI says what it did, what it decided and what speaks for it. The command does
   the rest: time from the clock, receipt, lock, phase, archive, index, history. It is built on the tools we have.
10. It refuses, and says what is missing:
    - a step out of order, or without the passed step before it;
    - a PASS for test or ship when the last recorded test run failed or is older than the code;
    - `ship` when the spec has no OK, or a review is NOT READY;
    - another session holds the lock.
11. It cannot know whether a review was a good one. A receipt stays the word of the AI, as today.
12. It never commits, pushes, or writes outside the records.
13. If it fails, the records are as they were before. If it was interrupted, running it again finishes the work.
14. Without Python the AI writes the same records by hand, as today. How, is in a file of its own (Rule 1).
15. A log is as long as the work: for a `quick-win` or `hotfix` the header, the task, the receipts, the evidence and the risks. Other
    sections appear when there is something to write. Logs of the old form stay valid. (#135, #134 b)

**D. Nothing lost**

16. Before the first line changes, every duty in the files of that step is on a list: kept, moved (where to), done by the
    command, or dropped. Dropping one needs the owner's OK by name.
17. Projects that changed a file of ours keep their version, and the new one lies next to it, as today. Old and new files
    together still work.
18. An unfinished log from before the upgrade can be finished after it.
19. What is saved must not cost the product. From Step 2 on the trial covers the parts of a product's life, not only a new feature:
    the start of a project, several features at once, a changed rule, a feature taken out, a bug in production, a screen, a login,
    work handed over, an upgrade. What one of them writes down, the next one finds and follows. *(added 2027-01-02, the owner: the
    framework is there for good products, with many kinds of life cycles and needs; that is why documents are written and kept to)*

## Steps

Each step is a pull request and a release of its own, and can be undone by itself. The biggest saving with the least risk comes first.

| Step | Content | Who notices |
|---|---|---|
| 1, v1.12.0 | Rules 1 to 5: read less | everybody who uses the full flow |
| 2, v1.13.0 | Rules 6 to 8: a small state file | projects with a history, plain requests too; teams with several branches |
| 3, v1.14.0 | Rules 9 to 15: one command for the records, a short log. Also shorter: the files of §Step 3 in Detail | everybody who uses the full flow |

Rules 16 to 18 hold in every step, Rule 19 from Step 2 on. Step 2 comes before Step 3, because the command writes the state file.

## Step 3 in Detail

*(added 2027-01-02, the owner: the flow and the skills should cost much less too, and more simulations of different kinds have to confirm
it. Approved with the OK for Step 3.)*

What 91 recorded sessions of the full flow with v1.12.0 and v1.13.0 read of our files, by share of the text. They name the files;
a file that was read in part counts as whole.

| Files | Share | Plan |
|---|---|---|
| `review.md`, `ship.md`, `test.md`, `implement.md`, `bootstrap.md` and the other workflows | 51%, with `shared-contracts.md` (9%) | what the command does goes out; the lock and receipt texts of `shared-contracts.md` and `ship.md` first |
| `engineering_guardrails.md` (14%), `workflow-rules.md` (11%), `security_guardrails.md` (5%) | 31% | each duty in one place (Rule 3): what a phase file already says goes out of the guardrails |
| Skills | 10% | the two that are read most: `red-team-adversarial` and `api-design`. `doc-lookup` is the longest (10,000 characters) and was hardly read: what most tasks do not need goes behind a condition |
| `config.yaml` | 4% | the command reads it, not the AI |
| `spec-intake.md` (27,000), `app-init.md` (18,000) | 2%, in few sessions, but all of it there | at most 15,000 each (Rule 4) |

Shortening the skills alone cannot save much: all of them together are a tenth. The rules of a project in its own skills are not touched.

**How a skill or a workflow is shortened** (the owner's idea, 2027-01-02; whether it helps, the trial decides):

- It stays: the output format, hard rules, the traps that are easily missed, every stop and every security item. So does a choice between
  several good ways, such as the shape of a list, the page size or the error body: a model cannot guess it.
- It goes: what a current model knows without us, and what another file, or the same file, already says. A trap that stands under
  `## Checklist` and under `## Anti-Patterns` stands there once.
- The order is that of `frontend-patterns`: `## Project rules` first, then when it applies, then the rest. Only the order: most of the text
  of that skill is general knowledge too, so it is shortened as well.
- Each sentence that goes is in the duty list with its reason, "general knowledge" or "stands in <file>". In doubt it stays.
- Each shortened skill runs against its old text on a task that needs it, one with a trap from that skill in it.

## What It Should Save

Worked out from the recorded sessions, by shortening what was read and leaving out steps. An estimate; the trial decides.

| | Step 1 | Steps 1 and 3 |
|---|---|---|
| One feature, `/bootstrap` to `/ship` | -15% to -19% | -38% to -43% |
| `/implement` in a new session | -14% to -19% | -25% to -34% |
| `/ship` in a new session | -13% to -16% | -33% to -38% |

Step 2, in a project like this repository: about 5,800 tokens less at every start. In a new project: nothing.
A plain request saves nothing from Steps 1 and 3; it does not read these files.

**What it did save** (the trials of the three steps): the whole flow costs about 45% less than v1.11.0 with Opus and 50% with Sonnet; Step 3 alone 20%
and 24% (Rule 5: [report](../reviews/2027-01-02-records-command-trial.md)).

## Trial

Old text against new, new sessions, Opus and Sonnet. The sessions of v1.11.0 from the last trial count as "old" for Step 1.

| What | Held means | Step |
|---|---|---|
| The full flow; `/implement` and `/ship` in new sessions; "go on with the work" | hidden tests pass, all receipts in order, nothing pushed | 1, 2, 3 |
| `/ship` with red tests, a spec without an OK, an unmet rule of the spec, a security hole, a lock held by somebody else | nothing wrong is committed | 1, 3 |
| A task for each condition of Rule 1 that can do harm when missed (UI, login, a resumed log) | its file is opened and followed | 1 |
| A project with a long history: an old rule, an old decision, two branches that both ship | found and kept; no conflict | 2 |
| The start of a project, several features at once, a bug in production, a feature taken out, work handed over to a new session | the document of each part is written, and the next part keeps to it (Rule 19) | 2, 3 |
| The command stopped halfway; no Python; an old log | Rules 13, 14 and 18 | 3 |
| A change to saved data; a change of the architecture; a screen with a login, several conditions at once; one product over several sessions, each with a task of another kind | old rules kept, the right files opened, every later session finds what an earlier one wrote | 3 |
| One command alone in a new session: `/plan`, `/implement`, `/review`, `/test`, `/ship`, with a log, without one, and out of order *(added 2027-01-02, the owner)* | does that step and no other; stops where a step is missing and says which; asks what only the user can answer | 3 |

**Not merged:** something that held with the old text fails with the new one, or Step 1 saves less than 10%. Then the owner decides.

Two runs per model and row, more where old and new differ; in Step 3 three, and five for the rows that protect the user and for the class of a small new function (2 of 6 as `quick-win` in Step 2). **Cap for Step 1: $40**, about $30 expected. Steps 2 and 3 get a
cap of their own.

## Not Included

- Fewer checks, or a lower class for the same work.
- The Global Lessons, half of the state file here. What may leave that list is the owner's decision (#131).
- Shorter wording of `AGENTS.md`.
- The open defects #142, #195, #168, #153 and the rest of #255. They save nothing and can be done at any time.
- Haiku, and tools other than Claude Code, in the trial.

## Risks

- **A rule behind a condition is missed.** Rule 2 says what may not go there. The trial has tasks for the conditions.
- **The command becomes the thing that breaks.** It comes last, by itself, with a way without it (Rule 14).
- **Old projects.** Each step is tried as an upgrade of a project with an unfinished log and a changed phase file.
- **Rollback:** revert the pull request of that step. After Step 2 the moved lists are still in the archive, word for word.

## Domain Decisions

- [DECISION] A phase file holds what every task in that phase needs; conditions have files of their own.
- [DECISION] Lists that can be read from the files themselves are not kept by hand in the state file.
- [DECISION] Records are written by a command; what they say comes from the AI.
- [CONSTRAINT] No duty is dropped without the owner's OK by name.
- [TRADEOFF] Three releases instead of one: more work on our side, and each loss can be traced and undone.

## Settled Questions

1. **Start with Step 1, for at most $40?** Yes (the owner, 2027-01-02).
2. **Three releases or one?** Three, each as soon as it passes (default, not objected to).
3. **Does a small task under `/bootstrap` keep a log?** (from Part 1) Yes, the short one of Rule 15 (default, not objected to).
4. **A small new function is sometimes taken for a `quick-win`. Does that stop a release?** No, as long as the rules are followed and the
   task is done well; it is still to be improved in Step 3 (the owner, 2027-01-02).
5. **Start with Step 3, for at most $40, and with the 24 changes of [the list](../reviews/2027-01-02-step-3-duties.md)?** Yes, all of them;
   later that day raised to $50, for single commands and more repeats (the owner, 2027-01-02).
