---
status: accepted
date: 2027-01-02
classification: architecture-change
primary_domain: governance
deciders: "@kbwen (approved docs/specs/lighter-entry-file.md on 2027-01-02) + drafting agent"
applies_to:
  - "AGENTS.md"
  - ".agent/rules/workflow-rules.md"
lifecycle:
  owner: "/adr"
  review_cadence: on-event
  review_trigger: "When a session in a workflow breaks a rule because it did not read workflow-rules.md, or when AGENTS.md reaches its limit again"
  supersedes: none
  superseded_by: none
---

# ADR-013: `AGENTS.md` Holds What Every Conversation Needs

## Status

Accepted 2027-01-02.

## Context

`AGENTS.md` is read at the start of every session of every project that installed the framework. Since v1.10.0 a request
in the user's own words needs no workflow, but it still read the rules for Work Logs, gates, locks and skills: 2,004 of
6,188 tokens (characters / 4), on every step of the conversation.

## Decision

`AGENTS.md` holds what every conversation needs, and how to tell that a request needs a workflow. What only a workflow
needs is in one file, `.agent/rules/workflow-rules.md`, with the same rank. A workflow reads it once per conversation,
whichever command comes first. A test limits `AGENTS.md` to about 4,300 tokens and both files together to 100 tokens
more than before.

A new rule goes into `AGENTS.md` only if a session without a command can break it.

The fenced safety block and everything else that protects the user without a command stays in `AGENTS.md`.

## Alternatives

- **Move the rules into `shared-contracts.md`.** Every phase reads that file again; the full flow would pay up to six times.
- **Spread them over the workflow files that use them.** Most of them hold in several phases, and would be there several times.
- **Shorten the words instead.** Possible on top of this, with a trial of its own, so that a loss can be traced.

## Consequences

- A session without a command starts with 3,176 tokens less (measured in Claude Code, `docs/reviews/2027-01-02-lighter-entry-file-trial.md`). The full flow reads the same rules.
- A session that enters a workflow and skips the file misses the moved rules. Five files name it, and the trial looked for it.
- A project that keeps its own older `AGENTS.md` still has all the rules in it, and reads the moved ones twice in a workflow.
- To undo it: revert the pull request; the text moves back word for word.
