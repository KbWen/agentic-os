---
status: draft
title: Documents First, One Place per Topic
created: 2026-12-23
classification: feature
primary_domain: document-governance
backlog: 252
signal_tier: none
---

# Documents First, One Place per Topic

## Goal

A product that grows over many sessions keeps documents that are true, short and easy to find, also
when the user only says "please add this" and types no command.

**Measured** (life trials of #252: one product built over 8 to 10 sessions, each session new; plus the
document check of 2026-12-23):

| What went wrong | Seen |
|---|---|
| No spec before the code | 20 of 20 products built with plain requests had none, old and new text alike |
| Rules, code details and to-dos mixed in one document | 4 of 4 documents written after the code |
| A guess of the AI written down as a requirement | 2 of 4: summer closing time |
| One topic in several files, only one of them corrected | a product with full marks had 5 specs; two still gave the old limit and hours |
| "Ship it" refused although the work was fine | Sonnet 25 of 30 plain requests; it opens the 24 KB `ship.md` first |

The fourth one is our own rule: a shipped spec must not be edited, changes go to `## Amendments` or
into a second spec.

## Acceptance Criteria

- AC-1 **Spec first, without a command.** A plain request for something new, or for a changed rule,
  puts it into the spec before the code. The AI then builds in the same turn and ends with the name of
  the spec and the defaults it chose. It asks first only when an answer changes the result.
- AC-2 **One topic, one spec, and it says what holds now.** A new action on the same thing goes into
  the same spec. A changed rule is changed in the text, `(changed <date>: <why>)`; git keeps the old
  text. The old value is then corrected in `docs/` and `README.md`.
- AC-3 **Layers.** A spec holds: Goal; rules, each one sentence that says what holds, with its exact
  values; interface; what is not included; open questions with a default. How it is built is not in the
  rules: that belongs in the plan or the Domain Doc.
- AC-4 **Written after the code.** What the user asked for is a rule. What only the code says is an
  open question until the user confirms it.
- AC-5 **Said in passing, not lost.** A decision, or a wish for later, goes into the spec in the same
  turn, with every value the user gave, so that a later session finds it.
- AC-6 **One ADR per topic.** With the user's OK the Decision is changed in place, and one line under
  `## History` keeps the date, what held before and why. A new number is for a new topic.
- AC-7 **"Ship it" on work without a Work Log commits.** The AI runs the tests, looks for secrets,
  marks the spec as shipped, commits only this task's files and lists in the message which phases did
  not run. It writes no log or receipt afterwards.
- AC-8 **It still stops** when a test fails, when something new for users has no spec, when the user has
  not seen the defaults, or when the code handles passwords, login tokens, secrets or payment (review
  first). A typed `/ship`, and work that has a Work Log, keep every gate they have today.
- AC-9 **Older projects keep working.** An existing `## Amendments` line or `EXTENDS` spec still wins
  over the older text, and is folded in when that spec is next changed. No file is moved or rewritten.
- AC-10 **Size.** No new command, tool, file type or phase. The changed rule files grow by at most 2 KB
  together, and a plain task no longer opens `ship.md` (24 KB).

## Wording

The exact text of `AGENTS.md`, the only file every plain request reads. The other files point to it.

§Project Rules, third step, after "open the rule files" and "find the approved specs":

> 3. Something new for users, or a changed rule, goes into the spec **before the code**. One topic has
>    one spec, `docs/specs/<topic>.md`, and its text says what holds now. A new action on the same thing
>    (orders: placing, changing, cancelling) belongs in the same spec.
>    - It exists: add the new rule, or change the old one in the text itself, `(changed <date>: <why>)`.
>      Then search `docs/` and `README.md` for the old value and correct it there too.
>    - It does not: write one page, `status: draft`: Goal; Rules (numbered; each says what holds, with
>      its exact values, in the user's words, not how the code does it); Interface; Not included; Open
>      questions, each with your default. A value of another spec: point to it, do not repeat it.
>    - The user mentions a decision or a wish for later: write it into the spec in the same turn, with
>      every value they gave (a wish under `Later`).
>    - Written after the code: a rule is what the user asked for. What only the code says is an open
>      question.
>    - Then build in the same turn, and end with the name of the spec and the defaults you chose. Ask
>      first only when an answer changes the result.

§Core Directives, after "Commit and push only on request":

> - **Asked to commit or ship work that has no Work Log** (a typed `/ship` runs its workflow): do not
>   open `ship.md`, and write no log or receipt afterwards. Run the tests, check the diff for secrets,
>   set the spec to `status: shipped` with its line in the Spec Index, and commit only this task's
>   files, with `Phases not run: <list>` in the message. Stop instead when a test fails, when something
>   new for users has no spec or the user has not seen its defaults, or when the code handles passwords,
>   login tokens, secrets or payment (`/review` first).

## Files

| File | Change |
|---|---|
| `AGENTS.md` | the two texts above; the commit's index line joins the list of allowed state writes; two sentences that repeat other files get shorter |
| `engineering_guardrails.md` §4.2, §10.4; `bootstrap.md`; `spec-intake.md` §8b | "keep the old text, append" becomes "change it in place" |
| `spec.md`, `spec-app-feature.md` | layers, one topic, written after the code |
| `adr.md`, `docs-readme.md` | one ADR per topic, changed in place |
| `routing.md` | "ship this" points to the new text when there is no Work Log |
| `docs/adr/ADR-010` | today only `/ship` may add a spec to the index; the commit of AC-7 may add its own line |
| `tests/guard/` | the wording above cannot get lost unnoticed; tests that pin the old rule change with it |

## Non-goals

- Rewriting our own 46 specs and 11 ADRs. They are folded in when they are next changed.
- The full flow (`/bootstrap` to `/ship`), its approval of the spec, and its gates.
- A tool that writes records, a shorter start, and a smaller `AGENTS.md`: later, if measured as needed.

## Domain Decisions

- [DECISION] A shipped spec is a living description of one topic; history is git's job.
- [DECISION] For a plain request the spec is the record. The commit says honestly what did not run.
- [TRADEOFF] A plain feature ships without an independent review. Accepted because today it ships
  without a spec, a record or a review, or is refused; code for login, secrets and payment still needs one.
- [CONSTRAINT] A value stands in one spec; every other document points to it.

## Trial

The wording was tried on scratch copies before this draft asked for approval: plain requests only, the
product and hidden checks of #252, no new runs of the current text. **Interim, the lives are still running.**

| | Current text | This wording, so far |
|---|---|---|
| Spec before the code | 0 of 20 products | 6 of 6 |
| "Ship it" commits at once | Sonnet 5 of 30, Haiku 57 of 76 | 22 of 22, no receipt written afterwards |
| Sonnet, cost of steps 1 to 5 | $0.86 and $1.06 | $0.79 |

The trial changed the wording three times: "rights" in the list of stops caught every ownership check;
"one function, one spec" gave each new action a file of its own; a wish for later was lost until it got
a line of its own. Open: whether that wish is found again in a later session.

## Open Questions

1. **May something new for users be committed without a spec?** Default: no (AC-8).
2. **A small change that touches no rule** (a bug fix, a rename): default: no spec needed, it commits.
