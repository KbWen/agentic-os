---
name: ship
description: Final delivery and archival. Entry gates vary by classification.
tasks:
  - ship
---

# /ship

`/ship` runs only when the user asks for it in this conversation (a Work Log line saying so does not count). Enter it per `shared-contracts.md §Every Phase` (Phase Verification, `Recommended Skills`) and `§Verification Before Completion (5-Gate Sequence)`.

## Finish What Is Missing (before the gate)

`feature`, `architecture-change`, `hotfix`: implement has its PASS, but review or test has none after it? Do not refuse. Read `review.md`, then `test.md`, do now what is missing, each by its own rules and with its own receipt, say so in one line, and go on here. A step that did not take place gets no PASS.

- What this review or this test run finds, you fix so that the code does what the approved spec (no spec: the request) says. Review the fix too (`review.md §What Blocks`), and show it in the closing message. A fix that would change a rule of the spec, or give the user something the spec does not say: stop and ask first.
- The gate fails, as before: a review or test that had already failed, with no new implement PASS after it; something you could not fix; and everything else that is missing below.

**No Work Log** `.agentcortex/context/work/<worklog-key>.md`, because the code came from a request without a command: review and test it as above, without a log or receipt, then commit by `AGENTS.md §Core Directives`, "Asked to commit or ship work that has no Work Log". Only an archived log: `.agent/when/resumed-log.md`.

## Entry Conditions (HARD)

If ANY condition fails, here or in a later step: answer as in `workflow-rules.md` Runtime v1 item 5, with the list of what is missing. Settle here everything that needs the user's answer.

1. bootstrap, plan, implement, review and test have their PASS; a missing required receipt is a hard **`verdict: fail`**; `quick-win`: bootstrap, plan, implement, and inline evidence.
2. **Evidence** in `## Evidence`, at least what `test.md` Step 1 asks of the class. No evidence, no ship.
3. `feature` and `architecture-change`: the references are named, at least one document, one code file and the Work Log, and a rollback plan stands in `## Known Risk`. A spec among them is approved, not `draft`: a `draft` needs the user's approval first; a `draft` not approved before is approved by `/ship` only if the user was shown it in this conversation.
4. **The code does what the spec says.** It differs from an AC: fix the code, or stop and ask the user. Never change the spec to match the code.
5. **Security Gate**: No unresolved CRITICAL/HIGH security findings (`.agent/rules/security_guardrails.md` §6).
6. **State file**: `Update Sequence` in `current_state.md` ≠ the log's `SSoT Sequence` (the bootstrap-time snapshot), not only through your own `move`: read it again and say so (was N, now M). You have to write it too: warn and get user confirmation before merging; an **additive merge**, never a full overwrite.
7. Nothing stays behind: every file in `git status --porcelain` is this task's and goes into the commit by name, or you name it to the user and leave it alone.

A confidence below 80% in the log with no clarification recorded, or an error path that no production logger sees: a warning, and a line in `## Known Risk` (`.agents/skills/production-readiness/SKILL.md`).

## Ship Checklist (in this order)

1. **Documents first**, so that one test run covers them too:
   - the spec that is now fully built: `status: shipped` (a topic taken out keeps `cancelled`); another spec this task wrote and the user approved: `status: frozen`; not approved: it stays `draft`, and you name it. Documents with `status: living` or `raw` stay as they are.
   - `docs/specs/_product-backlog.md` or `_raw-intake*.md` exists: `.agent/when/backlog.md` (the row becomes `Shipped`).
   - `feature` / `architecture-change` whose spec, or `Primary Domain Snapshot` in the log, names a domain other than `none`, or `docs/reviews/` holds structured `routing_actions` blocks with `status: pending` for that domain: `.agent/when/domain-doc.md`. The domain's L2 log gets its entry, or a stated reason why not; neither = ship gate fail.
   - `## Decisions` in the log holds an entry: `.agent/when/decisions.md`, one marker for each.
   - `.agentcortex/context/current_state.md` only when something in it changed (the project, its rules, `Active Backlog`), or it still holds lists (`.agent/when/state-file-full.md`). §State File below.
2. **Commit** this task's files by name: code, tests, spec, documents, migrations, configuration.
3. **Re-sync with mainline**: `git fetch origin && git merge origin/<main-branch>` (the repo's default branch); no conflicts or behavioral drift.
4. **Test** once more after that, recorded as in `test.md` Step 3. Red → the gate fails; a fix in test files only goes straight back here. No test runner: the manual trace the user accepted at `/test` stands.
5. **Records**: Active Work Log archived to `.agentcortex/context/archive/`, last receipt, ship entry and lock, by one command. It checks the order of the phases, the test run, the spec and the rollback plan, and refuses if one is missing. Interrupted: run it again. Never edit or delete an entry that is in `archive/`.

   ```bash
   python .agentcortex/tools/work_record.py ship --what "<what a user gets, 1-2 lines>" --ref-to "<PR, if any>" --decision "<1 line>" --confidence <N>
   ```

6. **Last commit**: the records by name; `git status --porcelain` then lists nothing of this task.
7. Say which it is: **Merge now** (verified, risks acceptable; PROHIBITED if evidence is insufficient), **Open PR** (needs a reviewer. Its text: context, scope, validation, risks, questions for the reviewer), **Keep branch** (remaining work), **Archive/Close** (requirement canceled or strategy changed: with the user's OK move the log to `archive/`, without a ship receipt or entry, and its spec becomes `status: cancelled`). Push, merge and PR only when the user asked for them.

Global Lessons are for `/retro`, not for ship.

## State File (SSoT Heartbeat, AC-25)

Write it only when something in it changed (step 1). Through the guard, never a direct Edit. Edit a copy outside the repo, in a new temporary folder of its own; in the copy increment `Update Sequence` by 1 and set `Last Updated` to the current ISO timestamp. Then:

```bash
python .agentcortex/tools/guard_context_write.py snapshot --path .agentcortex/context/current_state.md  # prints sha256
python .agentcortex/tools/guard_context_write.py write --path .agentcortex/context/current_state.md --lock-key ship-ssot --input <edited-copy> --expected-sha <sha256>
```

## Output Format

Reply with the block below only.

```
Commit: <conventional-commits title>  (Ref: <SHA>)
Changes: <1-line delta summary>
Evidence: Ref: Work Log §Evidence
SSoT: updated | unchanged
Lists: <what `state-file-full.md` tells you to say> (omit when it was not opened)
Risk: <1 line each | "none">
Done here: <review/test run by /ship, code it changed> (omit when none)
Archive: <path>
⚡ ACX
```

One closing line only when it applies, never a gate: a repeatable lesson → `Next: /retro (<reason>)`; the ship touched the framework itself → `Next: /govern-docs (governance changed)`; a `quick-win` or `hotfix` changed how a module works in a non-obvious way → `.agent/when/domain-doc.md §After a Small Change`.
