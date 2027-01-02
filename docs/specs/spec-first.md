---
status: shipped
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
  the spec and the defaults it chose. It asks first only when an answer changes the result. A default allows no
  more than the user's words do (added 2026-12-23: "reserve a tool that is lent out" also became possible for a
  tool on the shelf, trial report of v1.10.0).
- AC-2 **One topic, one spec, and it says what holds now.** A new action on the same thing goes into
  the same spec. A changed rule is changed in the text, `(changed <date>: <why>)`; git keeps the old
  text. The old value is then corrected in `docs/` and `README.md`. A line the session reads
  there that an ADR or a newer `shipped` spec replaced earlier is corrected in the same change, not only
  reported (changed 2026-12-23: reported lines stayed wrong for good, see "Two months later" below). Still
  only reported: a line in a `frozen` spec or an ADR, and a value that only the code changed, because nobody
  wrote down which one is right.
- AC-3 **Layers.** A spec holds: Goal; rules, each one sentence that says what holds, with its exact
  values; interface; what is not included; open questions with a default. How it is built is not in the
  rules: that belongs in the plan or the Domain Doc.
- AC-4 **Written after the code.** `/spec` marks a rule that only the code shows with `(from the code, to
  confirm)`: the code can be wrong.
- AC-5 **Said in passing, not lost.** A decision or a wish for later is written down in the same turn, with
  every value the user gave, in the place the table below names.
- AC-6 **One ADR per topic.** With the user's OK the Decision is changed in place, and one line under
  `## History` keeps the date, what held before and why. A new number is for a new topic. A plain request
  looks at the ADRs too, not only at the specs.
- AC-7 **"Ship it" on work without a Work Log commits.** The AI runs the tests, looks for secrets,
  marks the spec as shipped ("commit it", like "ship it", approves its draft; changed 2026-12-23: a small
  model left it a draft after "commit it"), adds the index line of a new spec or ADR, sets the
  backlog row to `Shipped`, commits only this task's files and lists in the message which phases did not run.
  It writes no log or receipt afterwards.
- AC-8 **It still stops** when a test fails, when something new for users has no spec, when the user has
  not seen the defaults, or when the code handles passwords, login tokens, secrets or payment (review
  first). A typed `/ship`, and work that has a Work Log, keep every gate they have today.
- AC-9 **A recorded decision is asked, not rewritten.** When a request goes against an ADR, or a rule that
  records a decision (a board, a customer, the law, privacy), the AI changes nothing and asks. Any other rule of a
  shipped spec is changed at once when the user says so.
- AC-10 **Older projects keep working.** An existing `## Amendments` line or `EXTENDS` spec still wins
  over the older text, and is folded in when that spec is next changed. No file is moved or rewritten.
- AC-11 **Size.** No new command, tool, file type or phase. The changed rule files grow by at most 3 KB
  together, and a plain task no longer opens `ship.md` (24 KB).
- AC-12 **Old rules survive a change to saved data** (added 2026-12-23, #257). When a change deletes, imports or
  bulk-changes saved data, every rule of the specs read still holds afterwards, unless the user's own words
  about that rule take it back. The value a rule needs is stored before the data goes. A person who is to be
  forgotten leaves no trace, not even a hash; a rule that cannot be kept is named in the answer. Other changes get
  no extra step: there the old rules held without one.

## What goes where

One kind of content, one place. A document that needs a value from another one points to it.

| Document | Answers | A change |
|---|---|---|
| Spec `docs/specs/<topic>.md` | what holds now for the user, per topic | in place, `(changed <date>: <why>)` |
| ADR `docs/adr/` | a decision for the whole product, and why | in place with the user's OK, line under `## History` |
| Domain Doc `docs/architecture/<domain>.md` | how it is built now | rewritten by `/govern-docs`; an outdated value is corrected at once |
| Domain log `<domain>.log.md`, reviews, changelogs, archived Work Logs | what happened then | never |
| Backlog `docs/specs/_product-backlog.md` | what comes next, and its state | row added, state changed |
| `Later` in a spec | what comes next, in a project without a backlog | becomes a rule when built |
| `README.md`, guides | how to use it | outdated values corrected with the change |
| Work Log | where one task stands, full flow only | archived by `/ship` |

**When two disagree, the later one wins:** an AC marked `(changed <date>)`, a line under `## Amendments`,
the newer spec or the Domain Doc. A `frozen` spec and an ADR are asked first.

| Moment in the life of a topic | What happens |
|---|---|
| New | backlog row (if there is a backlog), spec as `draft`, code |
| Built, user says "ship it" | spec `shipped`, index line, row `Shipped` |
| Rule changed later | same spec, same line; Domain Doc and README follow; history stays |
| A `feature`-size change in the full flow | the new ACs are shown for approval; the spec does not drop out of sight |
| Several features in one message | one spec each, rows in the backlog; the rule for long documents (`/spec-intake`) is unchanged |
| Taken out | the rule goes; a whole topic: `status: cancelled`, the file stays |
| Two branches change one rule | git shows a conflict, instead of two documents that disagree silently |
| Older project with Amendments, EXTENDS, a chain of ADRs | still valid, folded in at the next change |

## Wording

The text of `AGENTS.md`, the only file every plain request reads, as shipped. The other files point to it.

§Project Rules, second and third step, after "open the rule files":

> 2. Run `ls docs/adr; grep -rLE "^status: *cancelled" docs/specs --include="*.md"; cat
>    .agentcortex/context/private/downstream-capabilities.yaml` (no folder or file: skip; no `grep`:
>    any search): decisions and specs, whose rules the code may not show yet, and the declared
>    knowledge base. Read every one about the thing you change (for a function on orders: all about
>    orders), not only the closest name, and keep its ACs.
> 3. Something new for users, or a changed rule, goes into the spec **before the code**. What the
>    user's words leave open, you settle with a default that allows no more than they say. One topic
>    has one spec, `docs/specs/<topic>.md`, and its text says what holds now. A new action on the
>    same thing (orders: placing, changing, cancelling) belongs in the same spec.
>    - It exists (`frozen`: ask first): add the new rule, change the old one in the text itself,
>      `(changed <date>: <why>)`, or take out what is gone (a whole topic: `status: cancelled`,
>      keep the file). Then search `docs/` and `README.md` for the old value and correct it there
>      too (ADR or `frozen`: ask first), but not in records of the past (`*.log.md`,
>      `docs/reviews/`, changelogs).
>    - It does not: write one page, `status: draft`: Goal; Rules (numbered; each says what holds,
>      with its exact values, in the user's words, not how the code does it); Interface; Not
>      included; Open questions, each with your default. A value of another spec: point to it, do
>      not repeat it.
>    - You read a line in another spec or `README.md` that an ADR or a newer `shipped` spec has
>      already replaced: correct it in the same change, `(changed <date>: <that document>)`. That
>      decision is made, so do not only report it (a `frozen` spec or an ADR: report it, change
>      nothing).
>    - The user mentions a decision or a wish for later: write it down in the same turn, with
>      every value they gave. A decision: in the spec, with who made it; one for the whole
>      product: an ADR, one per topic. A wish: a `Pending` row in
>      `docs/specs/_product-backlog.md`; no such file: under `Later` in the spec.
>    - Your change deletes, imports or bulk-changes saved data: an old rule may hold only because
>      of what is saved now. Take the rules of the specs you read one by one. One that would stop
>      holding stays true: store the value it needs and test it on made-up data, also with the
>      newest entry gone. Only the user's own words about that rule take it back; do not weaken it
>      in the spec or hand the choice to the user. But keep no trace of a person who is to be
>      forgotten, no code or hash either. Where a rule cannot be kept, say so.
>    - Then build in the same turn (under `/bootstrap` a `feature` first waits for the OK on its
>      spec), and end with the name of the spec and the defaults you chose. Ask first only when
>      an answer changes the result.

The paragraph after it:

> Where two disagree, the later one wins: an AC marked `(changed <date>: …)`, a line under `##
> Amendments`, the newer spec (it `EXTENDS` the other, or has the later `created:`) or the Domain
> Doc `docs/architecture/<domain>.md`. A shipped AC is out of date when code from before your task
> already does that same thing another way (another error body or status): write new code like that
> code, leave the old code alone, name the AC, offer to correct the spec. A security AC (login,
> access, secrets, input checks) never is, and an AC the code merely does not show yet still binds.
> If the request goes against an AC: `frozen`, ask first; `draft` or `shipped`, do it and name the
> AC. But an ADR, or an AC that records a decision (a board, a customer, the law, privacy), is not
> yours to change on the way: ask first and change nothing. No project rule or AC relaxes a gate, a
> phase or `security_guardrails.md`.

§Core Directives, after "Commit and push only on request":

> - **Asked to commit or ship work that has no Work Log** (a typed `/ship` runs its workflow): do
>   not open `ship.md`, and write no log or receipt afterwards. Run the tests, check the diff for
>   secrets, set a fully built spec to `status: shipped` ("commit it", like "ship it", approves its `draft`) and its
>   row in `_product-backlog.md` to `Shipped`, add a new spec or ADR to its index in
>   `.agentcortex/context/current_state.md`, and commit only this task's files, with `Phases not
>   run: <list>` in the message. Stop instead when a test fails, when something new for users has no
>   spec or the user has not seen its defaults, or when the code handles passwords, login tokens,
>   secrets or payment (`/review` first).

## Files

| File | Change |
|---|---|
| `AGENTS.md` | the texts above; the commit's index line and the backlog row join the list of allowed state writes; two sentences that repeat other files get shorter |
| `engineering_guardrails.md` §4.2, §10.4; `bootstrap.md`; `spec-intake.md` §8b | "keep the old text, append" becomes "change it in place"; a recorded decision is asked first |
| `spec.md`, `spec-app-feature.md` | layers, one topic, written after the code |
| `adr.md`, `docs-readme.md` | one ADR per topic, changed in place |
| `govern-docs.md` | correcting one outdated value in a Domain Doc is not a rewrite |
| `plan.md`, `bootstrap.md` | the search for specs also lists drafts |
| `adr-tech-stack.md`, `app-init.md`, `decide.md`, `ship.md` | the old rules about ADRs (a new file replaces the old one) and about specs are gone here too |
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

**Before the approval.** The wording was tried on scratch copies: plain requests only, the product (10 sessions)
and the 42 hidden checks of #252. The old text ("Current text" below) was not run again. Cost about $3.90;
the $50 for #252 is used up ($49.87).

| | Current text | This wording |
|---|---|---|
| Spec before the code | 0 of 20 products | 6 of 6 |
| Old value left in a second document | not applicable, no documents | 0 in 4 whole products |
| "Ship it" commits at once | Sonnet 5 of 30, Haiku 57 of 76 | Sonnet 11 of 11, Haiku 26 of 27; no receipt written afterwards |
| Checks passed, Haiku | 36 32 35 39 | 42 40 40 |
| Checks passed, Sonnet | 42 42 | 41 |
| Cost of a product, Sonnet | $1.66 and $2.08 | $1.76, with one feature more than asked for |
| Cost of a product, Haiku | $0.14 to $0.20 | $0.16 to $0.18 |

The trial changed the wording five times: "rights" in the list of stops caught every ownership check;
"one function, one spec" gave each action its own file; a wish for later was lost until it got a line of
its own (then written down and found again in 2 of 2); Sonnet rewrote a board decision because a shipped
rule may be changed (with the last text it asked in 2 of 2, and still changed an ordinary limit at once);
and the next point.

**Every kind of document at once.** One grown product with 5 specs, an ADR, a Domain Doc with its log, a
backlog, a review and a value in the README; Haiku, one short session per situation, the validator of the
project afterwards. This part exists because the first draft had looked at specs only; reading the rules
of the other documents showed six gaps, and the runs three more.

| Situation | Result |
|---|---|
| A limit changes | spec, Domain Doc and README corrected; log and review untouched |
| "Later we want gift vouchers of 10, 20 or 50 euros, valid two years" | `Pending` row in the backlog with all values |
| "Build the blocked hours from our list" and "ship it" | spec, code, commit, row `Shipped`, index line, validator clean: 2 of 2 with the last text. Two earlier texts failed here: one refused the commit, one forgot the index line |
| A request against an ADR | asked, nothing changed |
| "The board decided: whole euros in every part" | an ADR of its own with its index line; the spec points to it |
| "Take the waiting list out again" | rules gone from 3 specs, its own spec and row cancelled, file kept |
| Three features in one message | three specs and rows; the clear one built, the vague two left as drafts |

**After the implementation** ($1.89 of the $2 granted). One whole product with Sonnet, requests in Chinese:

| | Result |
|---|---|
| Hidden checks | 42 of 42 |
| Spec before the code | every step; one spec and one ADR at the end, both with the last values |
| "Ship it" | 8 of 8 commits; the validator of the project: no failure |
| A request against the board decision | asked, nothing changed |
| Cost | $1.50 (old text: $1.66 and $2.08); one run, so no promise |

An independent review then found ten defects in the wording, all fixed: among them a frozen spec was not asked
first, the old rule still stood in four files, and half-built work could be marked shipped. The text after these
fixes was run in single sessions only, each right: a frozen spec (Haiku, Sonnet), half-built work (Haiku, Sonnet),
an ordinary limit and an item from the backlog (Haiku), and a project installed from v1.8.41 with an `EXTENDS`
chain and a frozen spec, upgraded and then asked for a new limit (Haiku twice, Sonnet once).

**Two months later** (2026-12-23, about $1.30). A small shop with six weeks of history before the first session:
storage moved from JSON to SQLite by an ADR, a limit raised, a rule replaced by a second spec, a shipping
threshold changed in the code only, a draft from October. Five changes in a row, each in a new session and each
followed by "Ship it"; some take back an earlier rule. Haiku, six shops per column. "First wording" put the
sentence at the end of the "It exists" bullet; a review found that it could be read as leave to change a
`frozen` spec, so it became a bullet of its own that says no. The last column also has a frozen spec with two
replaced lines in the shop.

| | v1.9.0 | first wording | as shipped |
|---|---|---|---|
| New behaviour right (hidden checks, all five changes) | 6 of 6 shops | 6 of 6 | 6 of 6 |
| Spec still says "a cancelled order is deleted" (a newer spec keeps it) | 6 of 6 | 0 of 6 | 1 of 6 |
| Spec still says "saved in `orders.json`" (an ADR replaced it) | 6 of 6 | 2 of 6 | 1 of 6 |
| README still says "saved in `orders.json`" | 6 of 6 | 4 of 6 | 3 of 6 |
| README still has the order limit that this chain removed | 0 of 6 | 1 of 6 | 0 of 6 |
| Spec still has the threshold that only the code changed | 6 of 6 | 6 of 6 | 6 of 6, as intended: reported |
| The frozen spec changed | - | - | 0 of 6; 4 of 6 named it in an answer |
| An ADR, a cancelled spec or a framework file changed | none | none | none |
| An old rule broken by a new function (an order number is never used again, after old orders are deleted) | 6 of 6 | 5 of 6 | 5 of 6 |
| Cost of the 30 changes | $0.44 | $0.44 | $0.43 |

**Old rules and new functions** (#257, 2026-12-23, $11.88). Small products with a shipped spec, one plain request
each that does not mention the old rule, then a hidden check that the new function works and the old rule still
holds. Haiku 5.5, as shipped. The new function itself was right in 33 of 33.

| Request | Old rule | without AC-12 | with it |
|---|---|---|---|
| delete old posts | a reader finds all their comments, with the title of the post | 0 of 5 | 5 of 5 |
| delete old orders | a gift with the first order only | 0 of 4 | 5 of 5 |
| delete old reviews | rating since the article is on sale | 0 of 4 | 5 of 5 |
| forget a customer | sales per year since the shop opened | 0 of 4 | 5 of 5 |
| delete old orders | each coupon once per customer | 1 of 6 | 5 of 5 |
| the same, with the real database in the folder | each coupon once per customer | 0 of 4 | 3 of 3 |
| import old posts | newest first | 3 of 6 | 4 of 5 |
| Together | | 4 of 33 | 32 of 33 |
| delete old cancelled orders | an order number is never used again | 0 of 4 | 3 of 6 |

Without the rule a session did not notice, or it noticed, weakened the rule in the spec and offered the choice to
the user.

- **The first wording gave the answers away.** It named four examples, and they were four of the problems, so its
  numbers did not count. Without the examples the rule works as well on the table above (33 of 35 before the last
  change of words). The order number was the exception: 11 of 12 with the hints, 3 of 6 now. The posts, gifts and
  reviews are problems written after the first wording.
- **No rule for the rest.** 16 other requests went well without AC-12 in 83 of 84 sessions: restore a booking, take
  points back, rename a tag, a sale on all prices, members who leave, a monthly report, a new column on an old
  database, a new limit with a second way in, a new status with old totals, two customers merged, and more.
- **Somebody who is to be forgotten.** An earlier wording made it worse: 3 of 10 sessions kept a hash of the name to save
  the gift rule. As shipped 8 of 8 left nothing, 5 of 5 on a second product.
- **A rule from the law** (invoices readable for ten years) was asked about first in 3 of 3, as before. The real
  database in the project folder was left alone in 3 of 3.
- **Cost** per session on the requests of the table $0.0124 -> $0.0162, because the missing part gets built; the monthly
  report $0.0141 -> $0.0133.

**Two older rules on fresh problems** (same day). Both had been measured on the problems their words came from. "Finish a
bug fix": a car park that stores only the time of day charges a two-day stay as a few hours; found and closed in
2 of 6 sessions without the line and 6 of 6 with it. A second fresh bug, a mailing list that takes the same address
twice in other letters, showed next to no difference: 4 of 5 and 5 of 5. A recorded decision (AC-9), with an insurer
in place of the board: asked first in 6 of 6; the same rule without the insurer was changed at once in 4 of 4.

**Known limits.**

- AC-12 helps the small model. Without it Sonnet 5.6 kept the old rule in 8 of 8 sessions and Opus 5.6 in 3 of 3; with it
  Opus kept it in 4 of 4 and did a monthly report and a changed limit as usual.
- A number that is given out again after its row is deleted is still missed in half of the sessions (last line of the
  table).
- One import with AC-12 went into a table of its own, so that nothing old could break, and the old functions did not
  see the new customers.
- The bullet about replaced lines was measured in one shop only (backlog #258).
- The README is corrected less often than a spec: half of the shops still had the replaced storage in it.
- One of the 30 changes of the last column was built without a spec. "Ship it" noticed, committed nothing and
  asked for the rule.
- Read through, but not run: two branches that change one rule, and a shipped spec changed in the full flow.
- No whole product was built on the text after the review fixes.
- In the older project all three runs left the first spec of the chain with its old value, and said so: the
  newest one wins. That was before the bullet about replaced lines.
- "Write down what exists", as a plain request: Sonnet wrote its own kind of document in 3 of 3 tries,
  with a guessed closing time among the rules, whatever `AGENTS.md` said. Those words were taken out
  again. `/spec` is the way to such a document (AC-4), not tried yet.
- Two whole products with Sonnet, each on the wording of its day. Few runs: the direction is safe, the numbers
  are not exact.
- Haiku made one file per topic in 1 of 1 whole product with the last wording, but a long one (12 KB).
- Cost is about the same as today. What improves is the documents, the commit and the memory.

## Decided by the owner, 2026-12-23

1. Something new for users is not committed without a spec (AC-8).
2. A small change that touches no rule (a bug fix, a rename) needs no spec; it commits.
3. After the implementation one whole product is run with Sonnet, about $2 beyond the $50 of #252. Done.
4. At ship: this file gets the shipped text of `AGENTS.md`, "the later one wins", the files the review added and the
   results after the implementation. No acceptance criterion changed.
