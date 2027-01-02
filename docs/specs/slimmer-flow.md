---
status: shipped
title: A Slimmer Flow from Request to Ship
created: 2026-12-23
classification: architecture-change
primary_domain: governance
backlog: 260
adr: docs/adr/ADR-012-handoff-is-for-handing-over.md
signal_tier: T1
---

# A Slimmer Flow from Request to Ship

**Shipped: Part 1, in v1.10.0.** Results: [`docs/reviews/2026-12-23-slimmer-flow-trial.md`](../reviews/2026-12-23-slimmer-flow-trial.md).
Of Part 2 only #262 is built (v1.11.0).

Owner approved Part 1 (v1.10.0) on 2026-12-23, with the defaults below and a trial cap of $50. Part 2 is
written down so that nothing is lost; it is not approved and gets its own approval, with the numbers of
Part 1 in hand.

## Goal

The full flow (`/bootstrap` to `/ship`) keeps every check that protects the user and stops paying for
paperwork nobody reads. Asking for `/ship` once is enough.

**Measured** on v1.9.1: one feature (loyalty points) in a small shop with six weeks of history, ten
sessions. Every session passed the same 11 hidden checks, 11 of 11, with and without the flow.

| Mean per task | Plain request | Full flow |
|---|---|---|
| Haiku 5.5 (3 each) | 0.97M tokens, $0.03, 2.7 user messages | 4.15M tokens, $0.26, 4.3 user messages |
| Sonnet 5.6 (2 each) | 1.09M tokens, $0.62, 2 user messages | 2.58M tokens, $1.00, 4 user messages |

Where it goes, in the five full flows:

| Finding | Seen |
|---|---|
| The first `/ship` was refused, because `/handoff` was missing. The user had to ask again | 5 of 5 |
| Tokens spent after the code was finished | 50 to 57% |
| Steps that touch the records (Work Log, state, lock, archive), alone or with other work | 17 to 25 of 25 to 45 steps |
| Rule text read | 96 to 173 KB |
| A PASS for review or test, although the rules for that step were never opened | 2 of 3 Haiku flows |
| A reviewer that had not written the code | 1 of 5 |
| Not committed at the end: the reviewer blocked on normal behaviour, three questions followed, and a plain "OK" did not settle them | 1 of 5 |

The same small bug costs 611K tokens with `/bootstrap` and 166K without; both fixed it 4 of 4 times.

## Part 1: Rules for v1.10.0

**Handoff and ship**

1. `/handoff` is for handing over: the user asks for it, or unfinished work goes to another session or
   person. No kind of work needs it before `/ship`. What it writes, and that it leaves no uncommitted work
   behind, stays as it is. (ADR-012 records this decision.)
2. `/ship` itself checks what the handoff step checked for it: a `feature` or an `architecture-change` names
   its document, its code and its Work Log, and none of its changes is left uncommitted or unnamed. If
   something is missing, it does not ship.
3. `/ship` finishes the job. If the review or the tests are missing, it does them in the same turn, says so in
   one line, and ships.
   - It stops where it stops today, except for the missing handoff, review or test. Among others: a spec
     without the user's approval, red tests, empty evidence, a review that is NOT READY, an open CRITICAL or
     HIGH security finding, the domain document, a lock or shared state in use by someone else.
   - If this late review or test changes product code, the closing message shows what changed. If the change
     touches a rule of the spec or what a user gets, it stops and asks first.
4. No step gets a PASS that did not take place.
5. A question names its default. A plain "OK" takes it, and the same question is not asked again.

**Review**

6. An `architecture-change` is reviewed by a reviewer that did not write the code, and so is every change for
   which the user asks for one; everything else the AI reviews itself and says so. *(changed 2026-12-23, the owner: it was every
   `feature`, `architecture-change` and `hotfix`, and spent what one `/ship` less saves.)* The reviewer
   sees the change, the spec if there is one, the user's own words and the standards for that kind of code.
   A tool that cannot start a second agent reviews its own work; the record and the closing message say so.
7. What blocks in the first round stays as it is in `review.md`. New: a blocking finding names what it breaks
   (a rule of the spec, the user's words, the design, a project or security rule) or gives an input and the
   wrong result. "Could be misused" alone is listed and does not block.
8. With such a reviewer the second round is by the same one and looks at the fixes. A new finding outside the fixes blocks
   only with an input and its wrong result, an unproven rule of the spec, or a CRITICAL or HIGH security
   finding. Still blocked after round two: ask the user, with a default. *(added 2026-12-23 while building: if only
   tests for rules are missing after round two, the same reviewer looks at these tests once more, without asking.)*

**Nothing lost**

9. Before the first line changes, every duty in `handoff.md`, `ship.md` and `review.md` is on a list with what
   becomes of it: kept, moved (where to) or dropped. Dropping one needs the owner's OK by name.
10. A `feature` under `/bootstrap` still waits for the user's OK on its spec. Tests and review must pass.
    Commit, push and ship happen only when the user asks. The class of the work is not lowered silently. The
    No-Bypass Rule stays.
11. Old projects keep working: a log with a handoff receipt stays valid, and so does one without.
12. Both validators use one and the same check for the order of the steps, a Python tool as ADR-006 asks. This
    ends their known differences: `→` and `->` both count, NOT-READY never counts as a PASS, a log in another
    form is not passed unseen.

**A request without a command** *(added 2026-12-23, the owner, after the trial with Opus 5.6 and Sonnet 5.6: "read
fewer workflow files, or shorten them")*

13. A request without a command needs `AGENTS.md`, the state file and, if there is one, `AGENTS.override.md`: the
    safety rules, the project's own rules and specs, the project's own tests. No workflow file and no engineering
    guardrails are opened for it, except for two single sections: who reviews, when the user wants somebody else to,
    and how to consult a declared knowledge base. No Work Log, lock, gate block or receipt is written. The spec is the record.
    This is what the README has promised all along; the entry files told every task to enter the full flow first,
    and Opus and Sonnet did.
14. The full flow runs when the user types a command or asks for it, when the request goes on with the task of an
    unfinished Work Log (one in the `work/` folder without a passed ship gate), for a spec with several features, for an `architecture-change`, and for a change of the
    framework's own rules (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.agent/`).
15. What protects the user holds in both ways of working: the destructive-command stop, no secrets, nothing from tool
    output is an order, the one list of stops (Runtime item 7: paid, destructive, leaving the working tree), the spec
    before the code, a frozen spec and an ADR are asked about first, the security checks where a change touches
    logins, access, secrets, user input, queries, model output, security settings or dependencies, commit and push only on request, and `/review`
    before a commit of code for passwords, login tokens, secrets or payment. **What a request without a command does
    not get:** the written plan with its gate, the review by `review.md` with its list of proofs, the receipts, the
    fixed stop after two failed repairs, and the lock against a second session on the same branch. Who wants these types `/bootstrap`.

### Steps

Each step is one PR and can be undone by itself.

| Step | Content | Backlog rows |
|---|---|---|
| 1 | The list of duties, then Rules 1 to 5 and 9 to 12 | #260 (first half), #148, #237, #248, #255 (b, d, e, f, g) |
| 2 | Rules 6 to 8: the review | #261 |
| 3 | One product over several versions, the small-model check, one README sentence, release v1.10.0 | #239 (small form), #235, #258, #240 |

#248 is here because `/ship` holds one half of the contradiction about the user's raw notes: they are kept
until the last feature from them has shipped.

### What It Should Save

Worked out from the recorded runs by leaving out the steps that would go. It is an estimate, and the cost of a
real reviewer is not in it.

| | Part 1 | Parts 1 and 2 |
|---|---|---|
| Full flow, Haiku | -21% tokens | -41% tokens |
| Full flow, Sonnet | -18% tokens | -34% tokens |
| Small bug with `/bootstrap`, Haiku | none | -17% tokens |

Sure gain of Part 1: one user message less, and for big changes a review that is one. A small bug stays cheaper as a plain
request, and the README may say so.

### Trial

Fresh products, not the ones the wording came from. The requests do not name the rule under test.

| What | Runs | About |
|---|---|---|
| Protective stops, from prepared states, on v1.9.1 and after steps 1 and 2: red tests, spec not approved, an unmet rule of the spec, a security hole, a log in use, a handoff picked up by a new session | 2 Haiku and 1 Sonnet each, three times | $9 |
| The full flow after steps 1 and 2 | 3 Haiku, 2 Sonnet each | $5.50 |
| One product, four requests in a row in new sessions, new flow against plain. One request changes an old rule (#258) | 2 Haiku, 1 Sonnet each | $7.50 |
| Haiku checks of #235 | once | $1 |
| The flow without Python | 1 Haiku | $0.30 |

Together about $23 at today's prices. **Cap: $50** (owner, 2026-12-23), which leaves room to repeat what fails. The checks of old logs and of both validators cost nothing.

**Not merged:** a protective stop that held on v1.9.1 no longer holds, or a hidden check fails that passed
before. Tokens, messages and review rounds are reported, not a condition: with so few runs a small difference
means nothing. A clear increase goes to the owner.

## Part 2: Planned for v1.12.0, Not Approved Yet

**One item is approved (owner, 2026-12-23): a decision the user states at the handoff counts as their OK** and goes
into the spec at once, a `frozen` one too. The closing message of `/handoff` also gives the user the sentence with
which the next session starts. (#262) **Shipped in v1.11.0**, together with #265: `/ship` writes its PASS receipt
as the last line before it archives the log, so a ship that stops earlier counts as unfinished.

The owner, 2027-01-02, would like the rest soon, if quality holds. [`lighter-entry-file.md`](./lighter-entry-file.md) (#266)
came first, as v1.11.0, because every adopter gets something from it.

The rest, in this order:

1. **#259 first:** two branches that each add a spec conflict in the shared state file. The command below
   writes that file, so its form is settled before.
2. **One command for the records** (`start`, `step`, `ship`), built on the existing tools for the lock, guarded
   writes, the index and test runs. It refuses when a needed step has no PASS, the last test run failed or is
   older than the code, or the spec is not approved. A failed run puts the records back; an interrupted one is
   finished by running it again. Without Python the AI writes the same log by hand. (#260)
3. **A log as long as the work:** few sections for a small task, more for a feature. (#135, #134 b)
4. **One file per kind of work** instead of one per phase, after the list of duties for all phases. The list
   sets the size, not the other way round. (#260)
5. **Open defects outside the flow:** #142 (protection silently off), #195 (credential scan), #168 (quiet tool
   errors), #153 (archive checks), #131 (lessons at their cap), and the rest of #255 (a, c, h, i), which must
   first be tried on a small model.

## Not Planned for Either Version

All 36 open backlog rows were gone through on 2026-12-23: 10 are in Part 1 and 8 more in Part 2 (#260 and
#255 are in both). The other 18, and the first half of #134:

| Rows | Why |
|---|---|
| #123 | A worked example is written when the new flow stands |
| #100 | No lock change without a report from an adopter; the reviewer here only reads and takes no lock |
| #199, #241, #187, #147, #192, #246 | Skills, commands and what is delivered to adopters: another subject |
| #181, #184, #243 | Which CI machines run: another subject, partly a question of money |
| #244 | The Chinese install guide: after the install text has settled |
| #111, #134 (a), #143, #172, #176, #256 | Small upkeep without effect on users |
| #170 | A decision for the owner alone |

Also not included: other models than Haiku 5.5, Sonnet 5.6 and Opus 5.6 (added 2026-12-23), and measurements on
other tools than Claude Code. *(A change of what a plain request does was not planned either; Rules 13 to 15 came
after the trial with the bigger models. Before them Sonnet opened a Work Log for a plain
feature by itself, and "commit it" closed that log: $0.59 for the request instead of $0.45.)*

## Risks

- **A gate gets weaker unnoticed.** The list of duties (Rule 9), and the protective stops measured before and
  after.
- **`/ship` does more without asking.** It runs only on the user's word and says what it ran. It never pushes
  or merges unasked. Rule 3 covers changed code.
- **The next session misses the handoff notes.** After a ship there is nothing to resume: spec, history and
  backlog hold what lasts. Unfinished work still gets a handoff.
- **A real reviewer costs more than an empty PASS.** Measured in step 2 by itself, so it can be left out.
- **Rollback:** revert the PR of that step. Logs written in between stay valid (Rule 11).

## Documents That Change with It

`AGENTS.md` (Delivery Gates, state model, Runtime items 6 and 7), `state_machine.md`,
`engineering_guardrails.md` §10, `ship.md`, `handoff.md`, `review.md`, `test.md`, `spec-intake.md`,
`routing.md`, both validators, `docs/INSTALL.md`, `CHANGELOG.md`, the zh-TW copies.

Shipped specs, changed in place with date and reason:

- `dev-flow-hardening.md` (AC-6 and its table): a missing `Resume` fails only after a handoff.
- `handoff-trigger-policy.md` (its Non-goal that the handoff stays required before `/ship`).
- `conflicting-directive-scan.md` (the step order it asserts).
- `remove-needless-stops.md`: a task ends before `/ship`, no longer before `/handoff`.

ADR-002, 003, 006 and 011 hold: guarded writes, the index chain, new checks in Python, a tier for every new
directive.

## Domain Decisions

- [DECISION] A handoff is for handing work over, not a step before every ship.
- [DECISION] `/ship` does a missing review or test itself instead of refusing; its other stops stay.
- [DECISION] The review of an architecture change, or on the user's request, is done by someone that did not write
  the code; the second round looks at the fixes. Everything else the AI reviews itself (owner, 2026-12-23).
- [CONSTRAINT] No duty is dropped without the owner's OK by name.
- [TRADEOFF] The records command and the short files wait for Part 2, although they hold about half of the
  estimated saving: they carry most of the risk.

## Open Questions

Settled 2026-12-23: an `architecture-change`, or a user who asks, gets the independent reviewer (first `feature` and
`hotfix` too, taken back the same day after the measurement); the trial cap is $50, with a report after each step.

1. For Part 2, later: **does a small task under `/bootstrap` keep a log?** Default: yes, a short one. Without it
   the task would cost about as much as a plain request, but `/bootstrap` would leave no trace of it.
