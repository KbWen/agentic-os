---
status: living
title: Every Duty in handoff.md, ship.md and review.md, and What Becomes of It
created: 2026-12-23
primary_domain: governance
spec: docs/specs/slimmer-flow.md
---

# Every Duty, and What Becomes of It

Rule 9 of `docs/specs/slimmer-flow.md`: nothing that `handoff.md`, `ship.md` or `review.md` asks for may vanish
unseen. Written before the first line of those files changed (state: v1.9.1). **Kept** = same place, same
force. **Moved** = the new place is named. **Changed** = by an approved rule of the spec. **Dropped: none.**

## `handoff.md`

| # | Duty | What becomes of it |
|---|---|---|
| H1 | §1: must run before `/ship` for `feature` and `architecture-change`; the AI reminds the user when it is missing | Changed by Rule 1: runs when the user asks, or when unfinished work goes to another session or person |
| H2 | §1a: check the phase, set `Current Phase`, refresh `Checkpoint SHA`, warn when the shared state moved | Kept, with one change that follows from Rule 1: a handoff may come at any phase, so the header keeps the phase the work is in, and `State` in the `Resume` block repeats it. "Stop when the step to handoff is not allowed" is gone with it: every phase allows it. `/ship` has its own (S1, S26) |
| H3 | §1a: commit or stash the work before the handoff is complete, record the SHA | Kept. For work that ships it **moved** to `ship.md` Entry Condition 3: nothing of this task is left uncommitted or unnamed |
| H4 | §1a: finish an interrupted handoff, do not start again | Kept |
| H5 | §2: without file access, give the blocks as text and wait until they are pasted | Kept. Before `/ship` without file access the receipts are shown in the chat (S8), as today |
| H6 | §2: a missing log is found or created | Kept. `/ship` has its own (S4) |
| H7 | §3: Layer 1 in the chat, at most 10 lines | Kept |
| H8 | §3: Layer 2 and the `Resume` block with Read Map, Skip List, Context Snapshot, Backlog Status | Kept. Written less often: a shipped task has nothing to resume. Phase Summary, spec, Ship History and backlog hold what lasts |
| H9 | §3: receipt for the handoff | Kept. No longer a step the order needs |
| H10 | §3: release the lock | Kept. `/ship` has its own (S33) |
| H11 | §3a: load the skills that name this phase | Kept (today no skill names it) |
| H12 | §3a: summary for the reviewer: context, scope, validation, risks, questions | Kept. For work that ships it **moved** to `ship.md`, closure option "Open PR" |
| H13 | §3a: recommend how to close the branch, and say what is missing | Kept. `/ship` has its own (S17) |
| H14 | §4: references: a document, a code file, the Work Log. Without them no completion and no `/ship` | Kept for a handoff; `none` is allowed for a document of a `quick-win` or `hotfix`, and for code that is not written yet. For work that ships it **moved** to `ship.md` Entry Condition 2 |
| H15 | §4a: one line in Phase Summary | Kept |
| H16 | §5: write only what changed; never delete the sections of the log | Kept |
| H17 | §6: compact a long log, protected sections stay | Kept. The other phases still point here |
| H18 | §7: say why a task was long or costly | Kept. Written less often, like H8 |

## `ship.md`

| # | Duty | What becomes of it |
|---|---|---|
| S1 | Check the phase, set `Current Phase`, refresh `Checkpoint SHA` | Kept |
| S2 | Gate block first; `verdict: fail` shows the block alone and stops | Changed by Rule 3 for a missing review or test only: `/ship` does that step first. Every other fail stops |
| S3 | Receipt for the ship | Kept |
| S4 | A missing log: follow-up log, warn; missing references or evidence still fail | Kept |
| S5 | Only when the user asks in this conversation | Kept |
| S6 | Compact a long log first | Kept |
| S7 | Warn when no rollback plan is written | Kept |
| S8 | Receipts of the earlier phases must be there | Changed by Rules 1 and 3: handoff is off the list; a missing review or test is done; a missing bootstrap, plan or implement still fails |
| S9 | Warn on a plan below 80% confidence | Kept |
| S10 | Checklist: evidence not empty, state updated, log archived, spec and tests traced, domain document, observability | Kept |
| S11 | One suggestion for the domain log after a quick-win or hotfix | Kept |
| S12 | Observability readiness (warning) | Kept |
| S13 | Every AC has a test or a reason (warning) | Kept |
| S14 | Load the skills that name this phase | Kept |
| S15 | The five gates before completion is claimed | Kept |
| S16 | Sync with the main line, run the tests again, everything committed | Kept, in another order: `/ship` itself commits first, once the Entry Conditions hold, then syncs and runs the tests again. Before, it found the commit of the handoff |
| S17 | Name the closure option; "Merge now" needs enough evidence | Kept |
| S18 | Entry Condition 1: `TESTED`, quick-win may ship from `IMPLEMENTING` | Kept |
| S19 | Entry Condition 2: handoff done | Changed by Rule 1 to the references of H14 |
| S20 | Entry Condition 3: references doc, code, log | Joined with S19; its place is taken by H3 |
| S21 | Entry Condition 4: no open CRITICAL or HIGH security finding | Kept |
| S22 | Any condition fails: refuse and list what is missing | Kept, with S2 |
| S23 | Short output block | Kept. New: one line on what `/ship` ran itself, and on code it changed (Rule 3) |
| S24 | One line in Phase Summary | Kept |
| S25 | Pending actions in `docs/reviews/` | Kept |
| S26 | Shared state changed since the start: warn, ask, merge without loss | Kept |
| S27 | Guarded writes, Ship History, caps, cancelled specs, link depth | Kept |
| S28 | A marker for each decision | Kept |
| S29 | Move the log to the archive, never overwrite, index with its chain | Kept |
| S30 | Backlog status | Kept |
| S31 | Delete the raw notes when all features from them are shipped or cancelled | Kept. `spec-intake.md` §1a said to delete them after the first spec; it changes to this rule (#248) |
| S32 | Freeze specs; a `draft` needs approval; spec equals behaviour; mark it shipped; domain document gate and its steps; sequence number | Kept |
| S33 | Release the lock | Kept |
| S34 | One line of suggestions after the ship | Kept |

## `review.md`

Step 1 changes nothing here. Step 2 (Rules 6 to 8) changes these:

| # | Duty | What becomes of it |
|---|---|---|
| R1 | Check the phase; compact a long log; spec drift advisory; load skills | Kept |
| R2 | **If** a reviewer is started, it is a fresh one: no memory of the building, sees the diff, spec, the user's words, standards | Changed by Rule 6: an `architecture-change`, or a user who asks, always gets one (first `feature` and `hotfix` too, taken back by the owner); otherwise, and where a tool cannot, self-review and say so |
| R3 | `architecture-change` and trust boundaries: one signal from outside the vendor | Kept |
| R4 | `doc-lookup` checks | Kept |
| R5 | Five axes, size hint, governance text checks, kinds of feedback, excuses to reject | Kept |
| R6 | Scope, frozen files, dependencies, known risks, shim names | Kept |
| R7 | Errors can be seen in production | Kept |
| R8 | Design link and fidelity; missing link or HIGH deviation blocks | Kept |
| R9 | Security scan; CRITICAL or HIGH blocks | Kept |
| R10 | Red team; CRITICAL blocks, HIGH needs a recorded decision | Kept. New by Rule 7: a blocking finding names what it breaks, or an input and its wrong result |
| R11 | Every AC proven, against the user's words too; unproven blocks | Kept |
| R12 | Quick-win and hotfix: proof of the behaviour | Kept |
| R13 | Receipt PASS or NOT READY; own scope, caller and proof check | Kept |
| R14 | Output format, decision tags, findings to the backlog, Phase Summary | Kept |
| R15 | NOT READY goes back to `/implement` | Kept. New by Rule 8: the second round is by the same reviewer and looks at the fixes; after it, ask the user with a default |
| R16 | A review from outside counts only when the user confirms it; never start a paid one | Kept |

## Runs Less Often

Not dropped, but worth knowing: H8, H12, H13 and H18 were written for every feature. Now only a real handoff
writes them (H12 also a pull request, H13 also every ship).
