---
name: handoff
description: Hand unfinished work over to another session or person.
tasks:
  - handoff
---

# /handoff

Hands work over. Writes the `## Resume` block and a gate receipt to the Work Log. It is no step before `/ship`: no kind of work needs it to ship.

> Canonical gate: `Ref: .agent/rules/state_machine.md`

## 1. Trigger Conditions

- The user asks for it, or unfinished work goes to another session or person. Any classification with a Work Log, at any phase.
- Finished work goes to `/ship`, not here.

## 1a. Phase Verification

**Phase Verification** (`shared-contracts.md §Every Phase`): Read `Current Phase` from the Work Log header and write it as `State` in the Resume block, so that the next session goes on from there; leave the header as it is. If a new commit was created since the last `Checkpoint SHA`, SHOULD refresh `Checkpoint SHA` (AC-4: refresh `Checkpoint SHA` only; `Diff Base SHA` is immutable). If the SSoT `Update Sequence` differs from the Work Log `SSoT Sequence`, warn: another session updated the SSoT.

**User decisions at handoff**: what the user decides in their own words during `/handoff` is their OK, for a `frozen` spec too (`engineering_guardrails.md §4.2`). Put it into the spec before the WIP commit, `(changed <date>: <who decided>)`; no spec yet: into `## Decisions` and `## Resume`. What you conclude from it is not their decision: list it as an open question.

**Uncommitted WIP guard**: If `Checkpoint SHA` is `none`, empty, or does not match `git rev-parse HEAD`, or `git status --porcelain` lists changes of this task, the agent MUST commit the WIP, or stash it with a unique tag (`git stash push -u -m <tag>`), before completing handoff, then record the resulting commit or stash SHA in the Resume Block (capture and restore by SHA: `.agent/when/scope-grows.md`).

**Interrupted handoff resume**: If the Work Log already contains a `## Resume` block from a prior partial handoff execution, DO NOT re-run from scratch. Instead:
1. Read the existing `## Resume` block and the `## Phase Summary` handoff line.
2. Identify what was already completed. A Resume Block is **complete** only if it contains ALL of the following sub-sections (per §3 template): `State`, `Completed`, `Next`, `Context` fields AND `### Read Map`, `### Skip List`, `### Context Snapshot`, plus `### Backlog Status` if a product backlog exists. If any sub-section is missing or empty, treat the block as partial.
3. Complete ONLY the missing sub-sections — append deltas to the Work Log.
4. Do NOT duplicate existing content. If all required sub-sections are present and the gate receipt exists, the handoff is already complete — proceed directly to the closure recommendation (§3a).

## 2. Platform Specialization

- **Claude Code / Codex App / Gemini CLI / Antigravity**: Auto-write Layer 2, Resume Block, and Gate Receipt to `.agentcortex/context/work/<worklog-key>.md`.
- **Codex Web** (no file-write capability):
  - Layer 1 TL;DR: output in chat (same as all platforms).
  - Layer 2 + Resume Block + Gate Receipt: MUST output each as a separate fenced code block in chat with the instruction "Paste the block above into `.agentcortex/context/work/<worklog-key>.md` under `## Phase Summary` / `## Resume` / `## Gate Evidence` respectively." Wait until the user confirms the paste is done.
- If the active Work Log is missing, resolve or create the current `<worklog-key>` log first. If the previous log was archived after a prior ship, create a follow-up active log and note that recovery in the delta.

## 3. Required Output Blocks

Apply `shared-contracts.md §Phase Output Compression → /handoff`.

**Chat response is Layer 1 ONLY (≤ 10 lines). Layer 2 and the Resume Block are written to the Work Log file — do NOT emit them in chat (exception: the next session cannot read that file, see `Next prompt`).**

- **Layer 1 (Handoff TL;DR, chat output, ≤ 10 lines)**:
  - Goal — 1 line
  - Current State — 1 line
  - Next Action — 1 line
  - Blocker — 1 line or `none`
  - Owner — name / agent id
  - Last Verified Command — 1 line
  - Next prompt — 1 line to paste into the next session, in the user's language: `Continue from .agentcortex/context/work/<worklog-key>.md §Resume.` Git ignores that file: if the next session runs on another machine or in a fresh clone, print the Resume Block and the `## Gate Evidence` lines in chat too, to be pasted along (`/ship` needs the receipts), and say that the WIP commit must be pushed first (push only on the user's word; a stash does not travel).
- **Layer 2 (Traceability, Work Log only — NOT chat)**: Done, In Progress, Blockers, Next, Risks, References. Append to Work Log `## Phase Summary` and related sections; expand in chat only if asked.
- **Resume Block**: MUST be written to the Work Log file:

```markdown
## Resume
- State: [current state machine state]
- Completed: [list of done steps]
- Next: [immediate next action]
- Context: [1-2 sentence summary of what was decided and why]

### Read Map (for next agent)
Files the next agent MUST read:
- [file path] → [section or "full"]
- [file path] → [section or "full"]

### Skip List
Files the next agent can SKIP (already processed, no changes expected):
- [file path] — [reason: e.g., "already reviewed, no issues"]

### Context Snapshot (≤ 200 tokens)
[Key decisions, constraints, and patterns needed to resume without re-reading processed files.]

### Backlog Status (if applicable)
- Active Backlog: [path or "none"]
- Current Feature: [name and status]
- Remaining: [count] pending, [count] deferred
- Next Recommended: [feature name or "user choice"]
```

**Gate Receipt**: After the Resume Block is written, append to Work Log `## Gate Evidence`:
```
- Gate: handoff | Verdict: PASS | Classification: <tier> | Timestamp: <ISO>
```
A handoff receipt may stand anywhere in the order; for `feature` and `architecture-change` the validators then check that `## Resume` is complete.

**Lock Release**: After the Gate Receipt is written, MUST attempt to release the Work Log lock so the resuming session can acquire it immediately (the post-handoff window is exactly when another session arrives within the staleness timeout):

```bash
python .agentcortex/tools/recover_worklog_lock.py release \
  --lock .agentcortex/context/work/<worklog-key>.lock.json \
  --owner "<owner>" --session "<session>"
```

Failure or refusal → WARN only (staleness self-heals); never a gate fail. Skip when Python is unavailable.

## 3a. Skill-Aware Handoff (Auto-Enforced)

Apply `shared-contracts.md §Phase-Entry Skill Loading` for each of the log's `Recommended Skills` whose `phases:` include `handoff`, state `"Applying [skill-name] strategy for handoff."`, and include their handoff requirements.

**Reviewer-facing handoff (always applies for review-bound handoff):**
- Include reviewer-facing risk focus and any high-attention files in Layer 2.
- Provide a concise PR-style summary: Context (background/goals), Scope (affected files + boundaries), Validation (tests run + results), Risks (side effects + mitigations), Questions (specific reviewer focus).

**Branch closure recommendation (always applies):**
- State the current closure recommendation explicitly: **Merge now** (verified, risks acceptable) / **Open PR** (needs reviewer) / **Keep branch** (remaining work) / **Archive-Close** (canceled).
- If merge is NOT yet appropriate, say what remains before closure.

## 4. Minimum References (HARD GATE)

MUST include ALL of the following:

1. At least 1 docs/ file path (`quick-win`, `hotfix`: `none` is allowed)
2. At least 1 code file path (no code yet: `none`)
3. Corresponding Work Log path (`.agentcortex/context/work/<worklog-key>.md`)
4. Gate receipt appended to Work Log `## Gate Evidence` (§3)

If requirements unsatisfied, the handoff is NOT complete.

## 4a. Phase Summary Update

Before writing handoff blocks, append one line to `## Phase Summary`:

```markdown
- handoff: [1-line summary of what was handed off, key decisions, next action]
```

## 5. Work Log Writing Rule (Delta-Only)

- Append only what changed in this turn (delta log).
- DO NOT restate old background unless it is required for a decision or rollback.
- If context repeats, link to the previous section instead of re-writing full paragraphs.
- Preserve the runtime contract sections (`## Gate Evidence`, `## Task Description`, `## Phase Sequence`, `## Evidence`, `## External References`, `## Known Risk`, `## Conflict Resolution`, `## Skill Notes`). Update them incrementally; do not delete them during compaction.
- For `## Skill Notes` and `## Conflict Resolution`, "update incrementally" means appending new phase notes or new conflict decisions only. Do NOT rewrite, compress, or replace existing validated entries.

## 6. Work Log Compaction Trigger

Thresholds are defined in `.agent/config.yaml` §worklog. If either is hit (`max_lines` or `max_kb`), MUST compact the Work Log:

1. Keep `## Session Info`, latest `## Resume`, latest `## Known Risk`, and the latest N delta entries (see `keep_recent_entries` in config).
2. Move older details to `.agentcortex/context/archive/work/<worklog-key>-<YYYYMMDD>.md` (append, never overwrite; create subdir if absent). This is **compaction overflow** of a still-active log — NOT final archival (`/ship §3` archives completed logs to `archive/` root). Moving text into `archive/work/` shifts `../` links deeper — strip or convert relative links to plain text or URLs.
3. Add one line in current log: `Compacted: [date], archive: [path]`.
4. Protected sections MUST remain in the active Work Log and MUST NOT be summarized, folded, or rewritten: `## Gate Evidence`, `## Skill Notes`, `## Conflict Resolution`, `## Evidence`, latest `## Resume`, `## Session Info`. Moving a completed phase's `## Evidence` entries verbatim under step 2, leaving a pointer line, is not a rewrite; `## Gate Evidence` receipts never move.

## 7. Token & Efficiency Reflection

If task was abnormally long or consumed high tokens, briefly explain why (e.g., "ambiguous specs", "bug loop"). Aids in continuous governance optimization.
