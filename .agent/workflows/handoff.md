---
name: handoff
description: Hand unfinished work over to another session or person.
tasks:
  - handoff
---

# /handoff

Writes down what the next session or person needs to go on: the `## Resume` block of the Work Log, and a receipt.

## 1. Trigger Conditions

- The user asks for it, or unfinished work goes to another session or person. Any classification with a Work Log, at any phase.
- Finished work goes to `/ship`. No kind of work needs a handoff to ship.
- No log for this branch: open one (`start`, `shared-contracts.md §Records`).

## 1a. Phase Verification

`shared-contracts.md §Every Phase` holds here too. A handoff is not a phase of its own: the next session goes on from the log's `Current Phase`, and the command leaves that as it is. `Update Sequence` in `current_state.md` ≠ the log's `SSoT Sequence`: say so (was N, now M).

**User decisions at handoff**: what the user decides in their own words during `/handoff` is their OK, for a `frozen` spec too (`engineering_guardrails.md §4.2`). Put it into the spec before the WIP commit, `(changed <date>: <who decided>)`; no spec yet: into `## Decisions` and `## Resume`. What you conclude from it is not their decision: list it as an open question.

**Uncommitted WIP guard**: if `Checkpoint SHA` is `none`, empty or not `git rev-parse HEAD`, or `git status --porcelain` lists changes of this task, commit the WIP, or stash it with a unique tag (`git stash push -u -m <tag>`), before the handoff is complete. Put the SHA of the commit or stash into the Resume block (capture and restore by SHA: `.agent/when/scope-grows.md`).

## 2. Write the Resume Block

Into the Work Log. A `## Resume` from before: write the block again, as things stand now.

```markdown
## Resume
- State: [`Current Phase` of the log]
- Completed: [list of done steps; SHA of the WIP commit or stash]
- Next: [immediate next action; what else is missing before a merge]
- Context: [1-2 sentences: what was decided and why; blockers; open questions]

### Read Map (for next agent)
- [file path] → [section or "full"]

### Skip List
- [file path] — [reason: e.g., "already reviewed, no issues"]

### Context Snapshot (≤ 200 tokens)
[Key decisions, constraints and patterns needed to go on without reading the processed files again.]
```

- **All parts are needed**; without them the handoff is NOT complete. The block names at least one file under `docs/` (`quick-win`, `hotfix`: `none` is allowed) and one code file (no code yet: `none`).
- **`docs/specs/_product-backlog.md` exists**: add `### Backlog Status` with its path, the current feature and its status, how many are pending and deferred, and the next one recommended (or "user choice").
- **Somebody is to review it**: add `### For the Reviewer`: Context (background, goals), Scope (affected files, boundaries), Validation (tests run, results), Risks (side effects, mitigations; also in `## Known Risk`), Questions (what the reviewer should look at).
- A skill among the log's `Recommended Skills` has `handoff` in its `phases:`: do what it asks.
- Write only what is new in this turn; point to a section that says the rest.

Then record it. This writes the summary line and the receipt, refreshes `Checkpoint SHA` and releases the lock, so that the next session can start at once:

```bash
python .agentcortex/tools/work_record.py step handoff --did "<what was handed over, key decisions, next action>"
```

REFUSED or LOCKED: `shared-contracts.md §Records`. No Python: `.agent/when/no-python.md`.

## 3. Required Output Blocks

**The chat gets only this, ≤ 10 lines**; the Resume block stays in the log, except as `Next prompt` says:

- Goal
- Current State
- Next Action
- Blocker, or `none`
- Owner: name or agent id
- Last Verified Command
- Next prompt: 1 line to paste into the next session, in the user's language: `Continue from .agentcortex/context/work/<worklog-key>.md §Resume.` Git ignores that file: if the next session runs on another machine or in a fresh clone, print the Resume Block and the `## Gate Evidence` lines in chat too, to be pasted along (`/ship` needs the receipts), and say that the WIP commit must be pushed first (push only on the user's word; a stash does not travel).

**You cannot write files here**: print the summary line, the Resume block and the receipt as separate fenced code blocks, each with "Paste the block above into `.agentcortex/context/work/<worklog-key>.md` under `## Phase Summary` / `## Resume` / `## Gate Evidence`", and wait until the user confirms that it is done.

## 6. Work Log Compaction Trigger

The log is over a limit of `.agent/config.yaml` §worklog: `.agent/when/log-too-long.md`. Older text goes to `archive/work/<worklog-key>-<YYYYMMDD>.md`.
