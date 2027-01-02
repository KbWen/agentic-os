---
status: accepted
date: 2027-01-02
classification: architecture-change
primary_domain: document-governance
deciders: "@kbwen (approved docs/specs/slimmer-flow-part-2.md and its Step 2 on 2027-01-02) + drafting agent"
applies_to:
  - ".agentcortex/context/current_state.md"
  - ".agentcortex/templates/current_state.md"
  - ".agentcortex/tools/project_lists.py"
  - ".agent/workflows/ship.md"
lifecycle:
  owner: "/adr"
  review_cadence: on-event
  review_trigger: "When a session misses a spec, a decision or an earlier ship that the old lists would have shown, or when a project has so many specs that the printed list is too long"
  supersedes: "ADR-010, for the Spec Index only: that a spec of any status before `/ship` is legal stays"
  superseded_by: none
---

# ADR-015: The Lists of Specs, Decisions and Ships Come from the Files

## Status

Accepted 2027-01-02.

## Context

`current_state.md` is read at the start of every task. In this repository 15 of its 34 KB were lists: specs, ADRs, ships, commands.
Each line said again what the head of a file or the archive index already said. Somebody had to keep them, a validator failed
when a line was missing, and two branches that both added a line conflicted (#259).

## Decision

`current_state.md` holds what stands nowhere else: the project, its rules, the backlog's place, the lessons. The lists are printed
from the files by `project_lists.py`:

- specs and ADRs: `status` and `title` in the head of each file (no title: its first heading); a `cancelled` spec is left out;
- ships: the entries of the archive index (ADR-003), newest first, `--about <word>` for those that touched a file.

Nobody writes them by hand. `/ship` writes `current_state.md` only when something in it changed.

- An old state file stays valid. At the first `/ship` its lists move, word for word, to `archive/state/lists-<hash>.md` (`project_lists.py move`).
- The list of commands moves too, when every line of it is a workflow of the framework: it is what `/help` prints.
- The two validator checks "every spec and ADR is in its index" go. One that guards the files themselves takes their place: a spec or ADR that `main` has and that is gone fails, unless the document that replaces it says so. A missing `status` or a number used twice is a warning. Who works on `main` itself is told in the commit that deletes it and in the next state of the files, not later: only the last commit and the one before are compared there.

## Alternatives

- **Generate the lists into `current_state.md`.** Two branches would still conflict, and every task would still read them.
- **A generated file next to it.** The same conflict, in another file.
- **Shorter lines.** Done in v1.10.0; the file grew back with every ship.

## Consequences

- To see an old decision a session runs one command or looks with `ls` and `grep`; the workflows and `AGENTS.md` name both.
- Without Python the printed list is not there; `ls docs/adr` and `grep` on the heads are. The check for deleted files does not run then, and says so.
- The logs of a domain (`docs/architecture/<domain>.log.md`) and the backlog are still single files, where two branches can conflict.
- To undo it: revert the pull request. The lists are in `archive/state/`.
