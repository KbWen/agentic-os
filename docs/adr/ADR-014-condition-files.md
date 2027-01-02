---
status: accepted
date: 2027-01-02
classification: architecture-change
primary_domain: governance
deciders: "@kbwen (approved docs/specs/slimmer-flow-part-2.md on 2027-01-02) + drafting agent"
applies_to:
  - ".agent/when/**"
  - ".agent/workflows/*.md"
  - ".agent/rules/engineering_guardrails.md"
lifecycle:
  owner: "/adr"
  review_cadence: on-event
  review_trigger: "When a session breaks a rule because it did not open the condition file, or when the limit for one small feature is reached again"
  supersedes: none
  superseded_by: none
---

# ADR-014: What Holds Under a Condition Has a File of Its Own

## Status

Accepted 2027-01-02.

## Context

One small feature from `/bootstrap` to `/ship` read about 200,000 characters of rules. A large part of them held only under a
condition: no Python, a resumed log, UI work, a declared knowledge base. Notes of the kind "read only these sections" stood at
the end of some phase files. In the recorded sessions the files were read whole all the same.

## Decision

A phase file holds what every task in that phase needs. What holds only under a condition is in `.agent/when/<condition>.md`.
The phase file keeps one line: the condition, what happens if it is missed, and the name of the file.

- One file per condition, not per phase: login rules for `/implement`, `/review` and `/test` are in `login.md`, a section each.
- Every file says in its first lines when to open it.
- What protects the user stays in the phase file: the stops, the OK on the spec, the security checks, what blocks a review.
- The folder is not `.agent/rules/`: some tools load every file there at the start.
- `check_when_files.py` (in both validators) fails on a name without a file and warns about a file nobody names; in this
  repository a test makes that a failure too. A test limits what one small feature reads to 130,000 characters.

## Alternatives

- **One file per kind of work, with the whole flow in it.** A command typed in a new session would read all of it, and projects that changed a phase file would lose their change.
- **Keep the section notes.** Measured: they are not followed.
- **Only shorten the words.** Done as well, where a duty stood in several places; by itself it saves much less.

## Consequences

- A session that misses a condition misses its rules. The trial has tasks for conditions that can do harm (`docs/reviews/2027-01-02-read-less-trial.md`).
- The limit is for a small feature without special conditions. One that also touches the UI, a new library or 4 and more files reads 1,000 to 7,000 characters more, as it did before.
- A new rule needs a decision first: does every task need it?
- A project that changed a phase file finds its version beside the new one, as with every update (`<file>.acx-local`). If it puts it back, old and new files work together: the old file contains the rules itself.
- To undo it: revert the pull request.
