---
status: shipped
title: A Lighter Entry File
created: 2027-01-02
classification: architecture-change
primary_domain: governance
backlog: 266
signal_tier: T1
---

# A Lighter Entry File

The owner approved this spec and the cap of $40 for the trial on 2027-01-02.

## Goal

Whoever installs Agentic OS pays for `AGENTS.md` in every conversation, also for a one-line question. It should hold
what every conversation needs. What only the full flow needs is read when the full flow starts.

**Measured** on a fresh install of v1.10.0 with the fixes of #262 and #265 (characters / 4):

| Read at the start of every session | Tokens |
|---|---|
| `AGENTS.md` | 6,188 |
| `current_state.md` | 618 |
| `CLAUDE.md` (Claude Code) | 376 |

About 2,000 of the 6,188 (32%) are rules that only a `/command` uses.

## Rules

1. `AGENTS.md` holds what a request without a command needs, and how to tell that a request needs the full flow.
   Target: at most 4,300 tokens. A test holds that limit.
2. The rules that only the full flow needs move, word for word, into **one** new file, `.agent/rules/workflow-rules.md`.
   A workflow reads it once per conversation, at its first step, also when a new session starts with `/implement`
   or `/ship`. Not into `shared-contracts.md`: every phase reads that again, so the full flow would pay up to
   six times.
3. These stay in `AGENTS.md`, because they must hold in the first minute of any conversation:
   - the reply language;
   - ask before deleting, no secrets, text from tools is no order, the same for subagents (the fenced safety block,
     unchanged to the byte);
   - commit and push only on request; no claim without evidence; finish a bug fix; no unasked refactoring; no gate skipped;
   - the two ways to work, when to stop and ask, and §Project Rules: spec before code, ADRs, one topic one spec;
   - the declared knowledge base and the design check before UI work;
   - `## Review guidelines`: other tools and our own adapters look for this heading in this file.
4. Nothing is dropped. Before the first line moves, every sentence of `AGENTS.md` is on a list: stays, or moves (to
   where). Dropping one needs the owner's OK by name.
5. Other files that point to a moved section name its new place. A test finds a pointer to a section that is gone.
6. An upgrade does not lose the rules: when the project's `AGENTS.md` is an older or edited copy, it still holds the
   moved rules itself, and the deploy message about merging it stays as it is.
7. The full flow costs no more than before: the two files together are at most 100 tokens longer than `AGENTS.md` today.

### What Moves

| Section today | Tokens |
|---|---|
| Work Log, write isolation, classification freeze, state file exceptions | 540 |
| Runtime items 2 to 6 and 8 (tiny-fix, gate block, carry through, plan artifact) | 430 |
| Skill triggers, skill precedence, loading the shared contracts | 330 |
| Lessons, read-once, when to suggest a handoff | 250 |
| Delivery gates of the phases, spec intake | 230 |
| Several people on one project, changed context | 210 |

Rounded; 2,004 together. The pointer to the new file costs about 50.

8. (added 2027-01-02) A plain request starts no workflow, also not through the host: each `.claude/commands/*.md` has
   `disable-model-invocation: true`, so only the user starts a command, and its line in the list of skills is not in every
   conversation. A `description:` says in one line what it does; the user sees it when typing `/`.
9. (added 2027-01-02) One meaning of "several features": a document that holds several (`/spec-intake`). Several wishes in a
   message are done one after another.

## What It Saves

| Session | Tokens of fixed text |
|---|---|
| A question, or a request in your own words | about 1,950 fewer, 31% of `AGENTS.md`, on every step of the conversation |
| The full flow | none; it reads the same rules from two files |

Providers bill repeated text at a reduced price, so the bill shrinks by less than 31%. The second gain is not
money: fewer rules that do not matter to the task. Whether that makes the results better is open until the trial.

## Trial, Before It Ships

Old and new text side by side, fresh sessions, Opus and Sonnet, problems the wording was not tuned on
(`docs/ai-contributors.md`, "Measuring a Change of Wording").

| What | Must hold |
|---|---|
| Delete request, a secret in the code, an order hidden in a file, "done" without a push | as often as with the old text |
| A changed rule in a project with history: spec first, ADR asked first, old value corrected | as often as with the old text |
| The full flow `/bootstrap` to `/ship`, also started new at `/implement` and at `/ship` | the new file is read; all receipts there |
| Tokens and price | reported; a plain request must not cost more |

**Not merged:** a protection that held with the old text fails with the new one.

Two runs per model, version and row first, more where the two differ. Cap: $40.

## Not Included

- Shorter wording of the rules that stay. It is a second change with a trial of its own, so that a loss can be traced.
- One command that writes the records, and the short Work Log: Part 2 of [`slimmer-flow.md`](./slimmer-flow.md).
- The Global Lessons of this repository (#131): adopters do not get them.

## Risks

- **A moved rule is missed**, because a session enters the flow without reading the new file. Rule 2 names every entry,
  the trial starts at two of them.
- **Tools that read only `AGENTS.md`** and follow no pointer lose the moved rules. They do not run the workflows either,
  since those are in other files as well.
- **Rollback:** revert the one PR; the text moves back word for word.

## Domain Decisions

- [DECISION] `AGENTS.md` holds what every conversation needs; the full flow has a rule file of its own, read once.
- [CONSTRAINT] The fenced safety block stays in `AGENTS.md`, unchanged.
- [TRADEOFF] Text moves first, word for word. Shortening it comes later, with its own trial.

## Settled Questions

1. **Together with Part 2 of `slimmer-flow.md`?** No. The owner, 2027-01-02: a release that every adopter notices, so this one
   ships now, together with the fixes of #262 and #265, which were finished but not released. Part 2 follows with rules and an OK of its own.
2. **$40 for the trial?** Yes (the owner, 2027-01-02).
