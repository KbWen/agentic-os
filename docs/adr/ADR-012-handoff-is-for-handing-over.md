---
status: accepted
date: 2026-12-23
classification: architecture-change
primary_domain: governance
deciders: "@kbwen (approved docs/specs/slimmer-flow.md Part 1 on 2026-12-23) + drafting agent"
applies_to:
  - "AGENTS.md"
  - ".agent/rules/state_machine.md"
  - ".agent/rules/engineering_guardrails.md"
  - ".agent/workflows/handoff.md"
  - ".agent/workflows/ship.md"
  - ".agentcortex/tools/check_gate_progression.py"
lifecycle:
  owner: "/adr"
  review_cadence: on-event
  review_trigger: "When shipped work turns out to miss something that only the handoff step asked for, or when a step is added to the order before /ship"
  supersedes: none
  superseded_by: none
---

# ADR-012: A Handoff Is for Handing Over

## Status

Accepted 2026-12-23.

## Context

`feature` and `architecture-change` had to run `/handoff` before `/ship`. In five measured features on v1.9.1
the first `/ship` was refused every time because of it, and the user had to ask again. What the step wrote for
the next reader (read map, skip list, snapshot) went into the archive minutes later; nobody picks up a task
that has shipped.

The step also did three useful things for a ship: it checked that a document, the code and the Work Log were
named, it left nothing uncommitted, and it summed the change up for a reviewer.

## Decision

`/handoff` is for handing over: when the user asks, or when unfinished work goes to another session or person.
No kind of work needs it before `/ship`. The states run `TESTED -> SHIPPED` for all of them.

`/ship` does the three useful things itself (`ship.md`, Entry Conditions 2 and 3 and closure option "Open PR").
A log with a handoff receipt stays valid; one without is valid too.

## Alternatives

- **Keep it and run it from `/ship` unasked.** Saves the refused message, not the writing nobody reads.
- **Drop `/handoff`.** Then a real change of hands, the case it is good at, has no form any more.
- **Only advise it for `feature`.** Advice that is always given is a step again.

## Consequences

- One message less from the user for every feature, and the tokens of one phase.
- The archived log of a shipped task has no `Resume` block. What lasts is in the spec, the Ship History, the
  backlog and the log's Phase Summary.
- Every other duty of the step is listed with its place in
  `docs/reviews/2026-12-23-slimmer-flow-duties.md`.
- To undo it: revert the pull request. Logs written in between stay valid.
