---
status: shipped
title: Install and Upgrade Results Say What Really Happened
created: 2026-12-22
classification: feature
primary_domain: document-governance
backlog: 193
adr: docs/adr/ADR-005-downstream-file-preservation-tiering.md
signal_tier: none
---

# Install and Upgrade Results Say What Really Happened

## Goal

After an install, an upgrade or a `validate` run, the user can trust what it says about one
question: do my AI tools load the framework's rules? Today the answer can be wrong in both
directions, and every upgrade asks for a merge that has nothing in it.

Owner approved this specification and the ADR-005 amendment on 2026-12-22 (chat); frozen for
execution.

## Evidence (2026-12-22, `main` at fbc383e, throwaway projects)

| # | Situation | What the user is told | Truth |
|---|---|---|---|
| E1 | Own `CLAUDE.md`, sidecar deleted without merging | `validate`: 0 FAIL, no notice | Claude Code reads `AGENTS.md` only through an import when the project has its own `CLAUDE.md` (default setting), so no rule loads |
| E2 | Own entry files, first install | "Platform Entry Points Ready: CLAUDE.md, AGENTS.md ..." | the same run says governance is not active; `validate` has 3 FAILs |
| E3 | Entry files merged correctly, then redeploy | "GOVERNANCE IS NOT ACTIVE YET" | `validate` has 0 FAIL, the rules load |
| E4 | Redeploy of the same version, one edited scaffold file | `[SKIP]` plus "merge each `*.acx-incoming`" | the framework did not change the file |
| E5 | Following the merge hint | "adopt framework updates" | `validate` still FAILs unless the `ACX:SAFETY-FLOOR` block is copied word for word |

One cause for E1-E3: both tools look for a leftover sidecar file, not at what the entry file says.

## Acceptance Criteria

**Is it active? Read the file, not the sidecar.**

- **AC-1**: An entry file counts as wired when it exists and either names
  `.agent/workflows/routing.md` (the reference `validate` already requires of `AGENTS.md`) or,
  for `CLAUDE.md` and `GEMINI.md`, imports `AGENTS.md`: `@AGENTS.md` (or `@./AGENTS.md`)
  anywhere in the text except inside a code span or fenced code block, which Claude Code does not
  parse (<https://code.claude.com/docs/en/memory>, read 2026-12-22). A symlink or full copy of `AGENTS.md` therefore counts; a
  symlink that Git checked out on Windows as a one-line text file does not. `AGENTS.md` itself
  must name the routing file.
- **AC-2**: `deploy.sh`, `validate.sh` and `validate.ps1` print the "not active" notice exactly
  when an existing entry file is not wired, naming each such file, the tool that reads it and the
  one thing to add. The presence of a sidecar does not matter. *Verify*: E1 prints it; E3 does not.
- **AC-3**: The notice stays a notice: it adds no FAIL and changes no exit code. Projects that pass
  today still pass. `AGENTS.md` keeps the FAILs it has.
- **AC-4**: "Platform Entry Points Ready" lists only wired files. The others appear under
  "Not active yet" with what to add. *Verify*: a clean install lists all; E2 lists none of the
  user's own files as ready.
- **AC-5**: The merge hint and the notice say that the `ACX:SAFETY-FLOOR` block is copied word for
  word. *Verify*: following the printed hint on an own `AGENTS.md` ends with 0 FAIL.

**A sidecar means there is something to merge** (ports the reviewed 2026-09-27 proposal, #201)

- **AC-6**: The manifest baseline of a scaffold file is the framework version last offered. An
  edited file whose framework version has not changed since, and which has no unmerged sidecar, is
  left alone: no sidecar, no `[SKIP]`, counted as kept.
- **AC-7**: When the framework did change the file, the sidecar is written and becomes the new
  baseline. An offer whose sidecar still exists when the run starts is offered again; once the user
  deletes it, it returns only on the next framework change.
- **AC-8**: The "merge each `*.acx-incoming`" block prints only when this run wrote a sidecar.
- **AC-9**: `updated` counts files this run wrote. A redeploy that changes nothing reports 0 updated
  and leaves `.agentcortex-manifest` byte-identical.
- **AC-10**: The `CP_FLAG` kept count (#221) keeps its own wording and meaning; edits the user keeps
  are counted separately from files `CP_FLAG` kept.
- **AC-11**: Installs without a baseline behave as today on that run. Core files behave as today
  (force-update with an `.acx-local` backup).

**Records**

- **AC-12**: ADR-005 is amended with the sidecar condition of AC-6 to AC-8. `docs/INSTALL.md` and the
  zh-TW README describe the behaviour a user now sees.
- **AC-13**: `validate.sh` and `validate.ps1` give the same notice for the same project, covered by a
  test that runs both.

## Non-goals

- No automatic editing of the user's own `AGENTS.md`, `CLAUDE.md` or `GEMINI.md` (owner choice
  2026-10-20: diagnose, do not modify).
- No change to which files are core, scaffold or wrapper, and no new manifest field.
- Version-behind and stale-hook notices (#142) and the overwritten `config.yaml` (#246) are separate.

## Constraints

- A file the user edited is never overwritten. Hash comparisons stay EOL-normalized (#202).
- The first deploy of this version may offer one more sidecar for a file whose old sidecar is still
  there; deleting it ends the offer.
- The summary keeps the `N updated / N skipped / N new / N removed` order; new counts are appended.
- The content test needs no Python: the check must work in the no-Python install.

## File Relationship

Extends `docs/specs/downstream-fork-accommodation.md` (AC-6 there offered a sidecar on every
redeploy; AC-6 to AC-8 here replace that condition) and
`docs/specs/brownfield-first-install-preservation.md`. Both are shipped and are not edited.
Replaces the unmerged draft `scaffold-sidecar-on-upstream-change.md` on
`feat/scaffold-sidecar-on-upstream-change`; its code is ported, not merged.

## Domain Decisions

- [DECISION] Whether governance is active is read from the entry file's content. A leftover sidecar
  is evidence of an offer, not of whether rules load; using it was wrong in both directions.
- [DECISION] The baseline records the framework version last offered, so a sidecar always means
  "the framework changed this". Rejected: never offering `current_state.md`, which would hide a real
  template change.
- [TRADEOFF] A user who relied on the returning sidecar as a reminder of their own edit loses it; the
  kept count replaces it.
- [CONSTRAINT] A missing `CLAUDE.md` or `GEMINI.md` is not reported: deploy installs both, so absence is
  the user's choice, and Claude Code then reads `AGENTS.md` itself.
- [CONSTRAINT] An unwired `CLAUDE.md` or `GEMINI.md` is a notice, never a FAIL: a team may use one
  tool on purpose.
