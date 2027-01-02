---
status: accepted
date: 2027-01-02
classification: architecture-change
primary_domain: document-governance
deciders: "@kbwen (approved docs/specs/slimmer-flow-part-2.md and its Step 3 on 2027-01-02) + drafting agent"
applies_to:
  - ".agentcortex/tools/work_record.py"
  - ".agent/workflows/shared-contracts.md"
  - ".agent/when/no-python.md"
lifecycle:
  owner: "/adr"
  review_cadence: on-event
  review_trigger: "When a session writes its records by hand although Python is there, when a log is lost or damaged by the command, or when a host runs it in parallel sessions without a session id"
  supersedes: none
  superseded_by: none
---

# ADR-016: One Command Writes the Records of a Workflow

## Status

Accepted 2027-01-02.

## Context

A workflow leaves records: the Work Log with its header, a receipt for each phase, the lock, the archive and the ship entry (ADR-003).
Until v1.13.0 the phase files described each of them in words, and a session wrote them by hand: about ten edits for a small feature,
each of which sends the whole conversation again. The descriptions were a good part of each phase file, and the same mistakes came back:
a receipt in the wrong order, an invented time, a field of the header that nobody brought up to date.

## Decision

`.agentcortex/tools/work_record.py` writes them. The session says what it did; the command knows where that goes.

- `start` opens or resumes the log of the branch and takes the lock. `step <phase>` ends a phase. `ship` checks, archives and writes the ship entry.
- It refuses, and then writes nothing: a phase out of order, a plan on a spec that nobody approved, a review that does not say what it looked at for
  security, a ship without a run of the tests on the code as it is now, a decision in the log without a place.
- It does not judge the work. Whether the code is right, and every question to the user, stays with the session and its phase files.
- **The form of the log does not change.** The validators and the existing tools read it as before, and it can be written by hand.
- It calls the tools that were there (`recover_worklog_lock.py`, `check_gate_progression.py`, `append_chain_entry.py`); no rule is written twice.

## Alternatives

- **Shorter descriptions, still by hand.** Saves the text and not the edits, which cost more.
- **A hook of the host.** Works in one host only; the framework serves several.
- **One file per phase instead of a log.** A new form, which every older project would have to move to.

## Consequences

- A receipt says that the phase was recorded in order, not that it was done well. That was so before; the refusals above are the part that can be checked.
- Without Python the records are written by hand, by `.agent/when/no-python.md`.
- `ship` can be stopped halfway. The next call finishes it: it finds the log or its archive by what they hold.
- Two sessions on one branch are told apart by the session id of the host. A host that gives none is told apart by the owner only.
- To undo it: revert the pull request. Every log it wrote stays readable.
