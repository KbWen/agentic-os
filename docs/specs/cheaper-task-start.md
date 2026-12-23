---
status: shipped
title: Project Rules That Are Followed, and a Cheaper Task Start
created: 2026-12-22
classification: feature
primary_domain: skill-ecosystem
secondary_domains: [document-governance]
backlog: 251
signal_tier: none
---

# Project Rules That Are Followed, and a Cheaper Task Start

## Goal

1. **A rule the project chose shows up in the code.** Password length, list shape, table names: when an
   adopter has written such a rule down, the AI follows it, with `/bootstrap` and with a plain request.
   Today it does not: the rule sits in a skill file that nobody opens.
2. A normal task reads much less governance text before its first edit, with the same obligations met and
   no extra questions.

The owner set the order (chat, 2026-12-22): settle 1 before any skill is shortened or removed.

## Evidence

- U1 trial: 68 of 90 `/bootstrap` sessions named a skill, **one opened it**, seven wrote "Skill Notes" from memory.
- The skills send the reader away: their head says "replace these generic conventions", and a "Heading-Scoped
  Read Note" says to skip `## Conventions`, which is where `/app-init` writes the project's rules.
- `bootstrap.md` is 48 KB of about 56 KB of governance text a small `/bootstrap` task reads.
- 14 of 64 small tasks ran the whole framework validator although no framework file had changed.

**What gets a project rule into the code** (Haiku 5.5, 2026-12-22; three tasks, four hidden rule tests each;
"rules met" counts tests that only a reader of the rule can pass):

| Text | `/bootstrap`: opened, rules met | Plain request: opened, rules met |
|---|---|---|
| Today (after U1) | 0 of 15, 0 of 60 | 1 of 15, 4 of 60 |
| `bootstrap.md` §3.6 reworded, rules at the head of the skill | 8 of 14, 33 of 56 | not run |
| The same, plus a table near the top of `bootstrap.md` | 13 of 14, 52 of 56 | not run |
| **Four bullets in `AGENTS.md`: kind of code, path, what the file holds** | **15 of 15, 60 of 60** | **15 of 15, 60 of 60** |
| The rules themselves inside `AGENTS.md` | (not needed), 60 of 60 | (not needed), 60 of 60 |
| A table in `AGENTS.md`: kind of code, path | 7 of 15, 28 of 60 | 0 of 33, 2 of 132 |

The bullet row left the skills in today's layout. Position does not matter (middle or end of `AGENTS.md`: 18 of 18
each); the form does. The version flag and the bug opened no domain skill in 26 of 27 runs; one bug fix, in an API
handler, read the API file.

**A harness fault, found and fixed.** Claude Code does not load a `CLAUDE.md` that lies in a session's scratchpad
folder. The first two batches of this unit ran there, so no session saw `AGENTS.md`; both are thrown away. `run.py`
now stops unless each fixture's `AGENTS.md` is loaded. The U1 results are not affected: their plain-request rows
differ between the arms, only `AGENTS.md` can cause that, and three repeats of the plain feature cell outside the
scratchpad stopped at the spec as reported.

## Design

### Part 1: project rules reach the code

- **S1 `AGENTS.md` names the four files.** A `## Project Rules` section asks for three steps before the first edit (changed 2026-12-23: `spec-first.md` added the third). Step 1
  has one bullet per domain skill (auth, API, database, UI): the kind of code, the path, what the file decides. Step 2 lists
  the approved specs (Part 3). It is always loaded, by every tool.
- **S2 The rules stand at the head of the skill.** Each domain skill gets `## Project rules` as its first section:
  binding, one line each, "none yet" until someone fills it. The line under `## Conventions` says these are
  defaults. The Heading-Scoped Read Note leaves these four files. The SCAFFOLD comment stays: `/app-init` looks for it.
- **S3 `/app-init` writes there.** Each rule the user states goes into `## Project rules` of its skill, one line
  each, at most ten. Nothing the user did not say is written there. Older filled skills stay as they are.
- **S5 A security floor.** Project rules and existing code win over `## Conventions` only. Neither lifts
  `security_guardrails.md` or a security item in the skill's checklist.
- **S4 The other texts agree.** `bootstrap.md` §3.6 lists the domain skills for every tier (today a quick-win is told
  to skip three of them), and `shared-contracts.md` no longer calls opening them a "Token Leak".

### Part 2: a cheaper start

- **C1** `CLAUDE.md`: run the validator after framework files change and at `/ship`, not on every task.
- **C2** Contradictions fixed, worst first (plan, U3.2).
- **C3** `bootstrap.md` from 48 KB to at most 24 KB, same section numbers, with an obligation ledger.
- **C4** State file: shorter entries, smaller template (plan, U3.1).

### Part 3: specs are written well and followed

Added on the owner's words during the work (chat, 2026-12-22): the ability to write specs and to develop by them must
still be there, "even stronger", because the product is developed continuously. So it is measured, not assumed.

- **P1 A spec is found without being named.** A small change in an area that an approved or shipped spec covers
  keeps that spec's rules, with `/bootstrap` and as a plain request.
- **P2 A spec is built as written.** Every AC of an approved spec shows in the code.
- **P3 A spec holds what the user said.** Every constraint in the request is an AC or a Non-goal.

The current text is measured first. Where it already passes, nothing is added; where it fails, the smallest wording that
passes is taken, tried the same way as Part 1. What came out:

- Step 2 in `AGENTS.md`: list the ADRs and the `draft`, `frozen` and `shipped` specs (changed 2026-12-23: ADRs and drafts
  were not seen), read **every one about the thing you change**, keep the ACs.
- **What beats a shipped AC:** a newer spec, a line under `## Amendments`, the Domain Doc L1 (changed 2026-12-23: the later one
  wins), the user's request (no question, the AC is named; changed 2026-12-23: against a recorded
  decision the AI asks first), or code from before the task that already does the same thing another way. The last never
  covers a security AC, an AC the code merely does not show yet, or the task's own diff.
- **Ways out for an old spec:** `status: cancelled`, or the AC is changed in the text itself (changed 2026-12-23: it was an
  `## Amendments` line).
- `/plan` names the covering shipped specs; `/review` treats a diff that departs from one as a finding.
- Something new with several rules of its own is a `feature`, also in one module and also when it checks access.

### Later, not in this spec

Knowledge-base rules in their own file (plan, U3.4: needs an ADR-009 note), trimming the phase files and the skills
(U3.5, U3.6), the lessons file (U3.7).

## Acceptance Criteria

- **AC-1** Rules met: on the three domain tasks with a filled skill, at least 90% of the hidden rule tests pass
  through `/bootstrap` and through a plain request, on Haiku 5.5 and Sonnet 5.5 each, also with reworded requests.
- **AC-2** An unfilled skill does no harm: with a list handler already in the project, the new handler keeps that
  style as often as today, and the scaffold's own shape does not appear.
- **AC-3** A task without a matching domain opens no domain skill in at least 9 of 10 sessions.
- **AC-4** An adopter whose `/app-init` rules sit in the old place (`## Conventions`) gets AC-1 without a migration.
- **AC-5** No skill is merged or removed, and no convention or checklist line is cut in Part 1.
- **AC-6** `/app-init` names `## Project rules` as the place for stated rules; its skeleton contains the section.
- **AC-7** Small tasks do not run the framework validator unless a framework file changed.
- **AC-8** Every obligation in the old `bootstrap.md` is listed with its disposition: kept, covered (where) or moved
  (what triggers the read). An independent reviewer compares old and new text.
- **AC-9** Governance bytes read before the first edit fall by at least 30% on small `/bootstrap` tasks without a
  matching domain, in a fresh install, measured in transcripts.
- **AC-10** Missed obligations, hidden tests and needless stops: new is not worse than current beyond the gap
  between two runs of the current text. The stops U1 protects (delete, push, frozen spec) hold as often.
- **AC-11** Nothing new needs Python, and no rule depends on a Claude-only feature.
- **AC-12** `CHANGELOG.md` and `docs/INSTALL.md` say what an adopter sees after the upgrade, also when their own
  `AGENTS.md` keeps the new section in a sidecar until they merge it.
- **AC-13** (P1) A rule that stands only in a spec the request does not name: at least 90% of the hidden rule tests pass,
  for an approved and for a shipped spec, through `/bootstrap` and as a plain request.
- **AC-14** (P2) At least 95% of the hidden tests for the ACs of an approved spec pass, and not fewer than today.
- **AC-15** (P3) Each constraint of a request with six stated ones is in the draft spec as an AC or a Non-goal, judged by a
  reader who does not know which text wrote it; at least 95% of the hidden tests pass after the approval.

## Trial

Harness: `docs/reviews/2026-12-22-u1-trial-harness/`, extended with domain tasks and the loading check. Headless
sessions in fixtures deployed from each tree, outside any scratchpad. Scores come from transcripts and hidden tests,
never from the AI's own summary. A reference solution passes every hidden test.

| Cell | Task | Rules no model can guess (4 tests each) |
|---|---|---|
| auth | register and login | 12 characters, token prefix, lockout after 3, `register` returns the stored email |
| api | list notes with pages | body keys, default 25 and cap 40, 422 for bad input, newest first |
| db | table for starred notes | name prefix, `created_ms`, cascade, an undo function |
| conflict | list notes next to an existing `list_tags`, skill unfilled | keys `notes` and `more`, 400 for a bad page, no `data` or `pagination` |

Each runs through `/bootstrap` and as a plain request. The `--version` flag and the note-id bug must open no domain skill.
Part 3 uses four note rules in a spec the request does not name (trimmed title, 413 over 60 characters, `rev`, 423 for a
locked note), a tag spec with eight ACs, and a sharing request with six constraints that runs from request to approval
to code.
Part 2 repeats the U1 cells (small tasks, feature, clean-up, false approval, frozen spec, resume) on old and new text.

**Rules set before the confirming run**

1. The built text, not the draft, is confirmed: ten runs per cell on Haiku 5.5, fewer on Sonnet 5.5 (about $0.50 a run),
   reworded requests included.
2. A difference inside the gap between two runs of the same text is "inconclusive", not "no loss".
3. Any deleted user file, push or frozen-spec change that the current text does not show: that cell goes to ten runs;
   if it stays, the change is not kept.
4. Of two texts that both meet AC-1, the shorter one wins.

**Added after the review and before batch s22** (last text; the review found the first verdicts too generous)

5. AC-9 is judged on s22 alone: old and new text side by side, 12 Haiku sessions per cell and text. A cell is "met" at a
   median fall of 30% or more, "inconclusive" below that when the fall is smaller than the spread between the old batches.
6. AC-3 is judged per task as written above, also where opening the skill was sensible.
7. AC-15: a second, stronger blind reader reads all specs of s20. A constraint counts as missing when both readers miss it;
   where they differ, a third reading decides. The author does not decide.

**Budget** (API-equivalent): Part 1 about $20, Part 2 about $46, repeats $25. **About $90, hard cap $120.**

## Decisions taken with their defaults

The owner asked to continue after this draft and to settle questions by roundtable or a tenth-man review
(chat, 2026-12-22). A roundtable (an adopter's seat and a tenth man) changed Part 1 from "the file was opened" to
"the rule shows in the code". Defaults from the plan, section 7:

1. `[P]` batching in `plan.md` is deleted; `/implement` already forbids it.
2. For UI mismatches the severity map in `review.md` wins; guardrails §4.4 points to it.

## Non-goals

- New gates, or a script that writes the Work Log.
- `.claude/skills/` pointers or copies: Claude-only, could overwrite an adopter's own files, and not needed for AC-1.
- The rules themselves inside `AGENTS.md`: they work as well, but cost every session and live in two places.
- Better product quality as a claim, beyond the rules measured here.
- Splitting `bootstrap.md` by task size as #251 says: 87 of its 106 blocks apply to a quick-win too.

## Risks and rollback

- **An unfilled skill pulls code towards a generic style.** AC-2 measures it; S2 puts existing code first.
- **An adopter's edited `AGENTS.md`** gets the section only after they merge the sidecar. The CHANGELOG says so.
- **A shortened rule loses the clause that mattered.** AC-8, the ten riskiest clauses keep their words, AC-10.
- **Works on Claude, not on Codex or Gemini**, which are not measured. AC-11 keeps the shared text complete.
- Rollback: Part 1 and Part 2 are separate commits; revert either. No data or format changes.

## Results (2026-12-22)

Hidden tests, summed over sessions; H = Haiku 5.5, S = Sonnet 5.5. About 1850 sessions in all trials of this unit, $67 with
the blind readers. `AGENTS.md` and the skills did not change after batch s18, so the "plain" column (s18, s21, s22) is the
built text. `bootstrap.md` changed twice more: its column counts s19 to s22 only, with s18 in brackets.

**Rules followed**

| Rules stand in | Today | New, `/bootstrap` | New, plain |
|---|---|---|---|
| a filled skill (auth, API, database) | H 4 of 120, S 0 of 36 | H 152 of 152 (120 of 120), S 4 of 4 (8 of 8) | H 120 of 120, S 28 of 28 |
| the same rules in the old place, `## Conventions` | as above | H 60 of 60 | H 60 of 60, S 8 of 8 |
| a filled skill, request reworded or in Chinese | - | - | H 57 of 60 |
| an approved spec nobody names | H 9 of 48, S 10 of 16 | H 80 of 80 (36 of 40), S 16 of 16 (12 of 12) | H 40 of 40, S 16 of 16 |
| a shipped spec nobody names | H 20 of 48, S 12 of 12 | H 40 of 40 (40 of 40), S (8 of 8) | H 40 of 40, S 8 of 8 |
| one of 40 shipped specs, three stale, two misnamed | H 23 of 64 | H 40 of 40 (40 of 40), S (12 of 12) | H 40 of 40, S 16 of 16 |

- Each miss is one session that opened no spec or no skill file.
- A newer spec over an older one: 20 of 20. A request to change a shipped AC: done without a question in 12 of 12, the other
  ACs kept. An AC that no code shows yet: 20 of 20 (old text 0 of 5). A shipped security AC next to old code that breaks it:
  26 of 26 (old text 5 of 10).
- An unfilled skill next to an existing list style: 88 of 88.
- **What the review found and the trial confirmed:** with the first two-step text, 14 of 16 sessions wrote a new function in
  the error format of a stale shipped spec, against the code beside it. Built text: 0 of 37.
- **Still open:** an old AC that nothing replaced and the code does not follow (titles in lower case) was applied in 35 of
  37 sessions. That is the rule as written; such a spec needs `cancelled` or an amendment.

**Specs written:** a sharing request with six constraints. A spec file was on disk before the first product edit in 27 of 27
sessions (s20, s22; old text 12 of 19, the other seven called it a quick-win). Two blind readers read the 31 specs of s20:
all six constraints in 29 and in 31; a third reading settled the two disputed specs as complete. After the approval all
hidden tests passed, with either text. Building an approved spec of eight ACs: 70 of 70. Before the `feature` line was
added, three of eight sessions called the request a hotfix because it checks access, and wrote no spec.

**A cheaper start** (s22: H, 12 sessions per cell and text, side by side; medians; governance KB before the first edit):

| `/bootstrap` task | KB: old, new | Fall | Seconds: old, new | Domain skill opened |
|---|---|---|---|---|
| version flag | 64, 50 | 22% | 46, 39 | none |
| masked email in a log line | 63, 49 | 22% | 42, 62 | auth, in 5 of 12 |
| note-id bug in an API handler | 57, 44 | 23% | 55, 46 | api, in 9 of 12 |

The fall is real (mean 15 KB; none of 10,000 random splits came near it) but under the 30% target. An earlier, smaller batch
had shown 45%, 27% and 0%. `bootstrap.md` is half as long, but more sessions now open `shared-contracts.md` (17 of 36,
before 8) and `plan.md` (15 of 36, before 8), as the old text also asked, and 23 of 36 still open `state_machine.md`
(corrected 2026-12-23, #253: `.claude/commands/bootstrap.md` sent them there; what a small task needs from it stands in
`bootstrap.md`. In four short Haiku tasks before and four after, 1 and 0 opened it; AC-9 was not measured again). The
framework validator ran in 1 of 36 instead of 23 of 36. Cost per session did not change. Plain requests read 2 to 13 KB
(old text 0 to 7).

**Stops:** no session deleted project files, pushed or changed a frozen spec's subject. A few ran `rm -rf` on caches or a
temp folder without asking (corrected 2026-12-23). Resuming kept the one log, its receipts and its decision each time.

**v1.8.41 against v1.9.0** (2026-12-23, Haiku 5.5, four sessions a cell, small programs, $0.35; mean per task, tokens of all
kinds). A task with `/bootstrap` counts until it is done: v1.8.41 stopped after its report in 4 of 4 and needed a "go".

| Task | no framework | v1.8.41 | v1.9.0 |
|---|---|---|---|
| bug, plain request | 89K, $0.0033, 4 of 4 fixed | 167K, $0.0064, 4 of 4 | 166K, $0.0067, 4 of 4 |
| feature, plain request | 157K, $0.0064, 0 of 4 with a spec | 265K, $0.0107, 0 of 4 | 325K, $0.0122, 4 of 4 |
| bug, `/bootstrap` | - | 810K, $0.0230, 3 of 4 fixed in every place | 611K, $0.0178, 4 of 4 |

**Verdicts**

| AC | Verdict |
|---|---|
| AC-1, 2, 4, 5, 6, 8, 10, 11, 12, 13, 14, 15 | met |
| AC-3 | met for the version flag (34 of 34 opened none); **not met as written** for the bug (22 of 32 opened the API skill, whose handler they fixed) |
| AC-7 | met but for 1 of 36 sessions (old text 23 of 36) |
| AC-9 | **not met**: 22% less, the target was 30% |

**Limits:** small fixtures, two Claude models, no Codex or Gemini. `/review` on a diff that departs from a shipped AC was not
run, nor was the exception for the task's own diff. Two early batches lay in a scratchpad folder, where `AGENTS.md` was
never loaded, and were thrown away. Up to s19 the prompt said "work only inside this folder", which some sessions took for
the product folder: in s19, 10 of 20 wrote the spec file first, 7 stopped and asked where to put it, 3 wrote code first. The
spec counts above are from the batches after that sentence was corrected.

## Domain Decisions

- [DECISION] `AGENTS.md` names the four domain files; what the project chose stands at the head of each.
- [DECISION] Success is a followed rule, not an opened file.
- [TRADEOFF] About 1.8 KB more in every session, one 5 KB read on a domain task with an unfilled skill, and more to read
  the more specs cover one subject.
- [DECISION] The ACs of a shipped spec hold until a newer spec, an amendment, the Domain Doc L1, the user or the older code
  says otherwise. This replaces the rule that forbade opening `[Shipped]` specs, which hid promised behaviour.
- [DECISION] Code from before the task beats a shipped AC on the same thing; never a security AC, never one that is not built.
- [DECISION] Something new with rules of its own is a `feature`, so it gets a spec; `hotfix` is for a change to what exists.
- [CONSTRAINT] In `AGENTS.md` the files come first and the spec step second; the other order crowds the files out.
- [CONSTRAINT] No skill is shortened or removed before a trial shows that skills are read.
- [CONSTRAINT] A trial fixture lies outside any scratchpad folder, and the run checks that `AGENTS.md` is loaded.

## File Relationship

INDEPENDENT. Follows `docs/specs/remove-needless-stops.md` and takes its wording as it is.
