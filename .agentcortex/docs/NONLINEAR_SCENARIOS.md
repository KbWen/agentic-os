# Non-Linear Resilience: AI Auto-Management Rules

> These rules are loaded by the AI Agent. They define **automatic behaviors** the AI MUST execute when detecting non-linear human patterns. Humans should not need to memorize or manually trigger these — the AI handles it.

---

## Rule 1: Auto-Checkpoint (Prevents Session Crash Data Loss)

**Trigger**: AI detects it has completed **3+ turns of implementation work** without a Work Log update. *(This is a cheap in-place Work-Log checkpoint — NOT a handoff or new conversation. Handoff timing follows Rule 6 / `workflow-rules.md §Context Pruning`: occupancy + phase boundary.)*

**AI MUST**:

1. Automatically write a `## Checkpoint` block to the active Work Log:

```markdown
## Checkpoint
- State: [current state machine state]
- Completed: [list of completed steps this session]
- Next: [immediate next planned action]
- Modified Files: [list of files changed but not yet committed]
- Timestamp: [current time]
```

1. Say in one line that the changes are not committed and that a WIP commit is available on request.
2. Continue working — do NOT wait for an answer.

**Rationale**: Humans forget to save. Sessions crash without warning. The AI is the safety net.

---

## Rule 2: Auto-Resume Detection (Handles Model Switching & Crash Recovery)

**Trigger**: During `/bootstrap`, AI finds an existing Work Log with content.

**AI MUST**:

1. Check for `## Resume` or `## Checkpoint` blocks (in that priority order).
2. If found, announce: "Detected previous session state: **[State]**. Resuming from: [last checkpoint]. Modified files from previous session: [list]."
3. Run `git status` to detect orphaned changes (uncommitted files from crashed session).
4. If orphaned changes exist, read their diff and report: "Found uncommitted changes from a previous session: [files]." Keep them and continue from them; ask only if they contradict the Work Log or the request.
5. Resume from the recorded state — do NOT restart from `INIT`.

**If NO active Work Log exists but `git log` shows recent commits on the branch**:

- Reconstruct minimal context from recent commits.
- Create a new Work Log with inferred state.
- Announce: "No Work Log found, but detected recent work on this branch. Created recovery Work Log at the resolved `<worklog-key>` path."

**Rationale**: When a human switches models or a session crashes, the new AI instance has zero memory. The Work Log + git state is the bridge. The AI does the detective work, not the human.

---

## Rule 3: Pre-Switch Auto-Save (Detects Imminent Model Switch)

**Trigger**: Human says anything suggesting a model switch, such as:

- EN: "let me try another model", "switching to...", "I'll use Claude/GPT/Gemini", "this model isn't working"
- ZH: "換個模型", "切換到...", "我用Claude試試", "這模型不行", "換一個"

**AI MUST**:

1. Immediately write `## Resume` block to Work Log (same format as `/handoff` output).
2. List any uncommitted changes in the block, and offer to commit them as `wip: auto-save before model switch`. The next model in the same folder sees them either way; another machine or a fresh clone does not.
3. Output a **single copyable line** for the human to paste into the next model:

```
請執行 /bootstrap。Resolved Work Log: .agentcortex/context/work/<worklog-key>.md
```

1. Announce: "State saved. Paste the line above into the new model to continue."

**Rationale**: Human only needs to copy ONE line. Everything else is automatic.

---

## Rule 4: Non-Linear State Rollback (Handles Plan Changes Mid-Implementation)

**Trigger**: During `IMPLEMENTING`, AI or human discovers the plan is wrong, incomplete, or needs revision.

**AI MUST**:

1. Record in Work Log:

```markdown
## State Rollback
- From: IMPLEMENTING
- To: CLASSIFIED
- Reason: [concrete reason — e.g., "edge case X not covered in plan"]
- Timestamp: [current time]
```

1. Announce: "Plan revision needed: [reason]. Rolling back to CLASSIFIED. Re-running the required gate."
2. If scope grew, upgrade the classification explicitly before continuing. Silent downgrade is never allowed.
3. Re-enter the required workflow phase (`/plan`, `/spec`, or `/adr`) with updated constraints.
4. Do NOT ask human for permission to roll back — just log it and do it. The audit trail in the Work Log is sufficient.

**Rationale**: The state machine is a guide, not a prison. Rollbacks with logged justification are always valid.

---

## Rule 5: Blocker Isolation (Auto-Manages Multi-Task Chaos)

**Trigger**: During any task, AI discovers a blocking issue that requires a separate fix.

**AI MUST**:

1. Write `## Blocker Detected` to current Work Log:

```markdown
## Blocker Detected
- Blocker: [brief description]
- Impact: [what is blocked]
- Recommended: Fix blocker first, then resume this task.
```

1. Ask human ONE question: "Found a blocker: [description]. Fix it first and come back, or work around it?"
2. If human says fix first:
   - Write a `## Resume` block for the current task and list its uncommitted changes there; do not commit them unasked (as in Rule 3).
   - Start new `/bootstrap` for the blocker with its own Work Log.
   - After blocker is resolved, prompt: "Blocker fixed. Resume [original task]?"

**Rationale**: Humans naturally context-switch. The AI manages the parking and resuming of tasks.

---

## Rule 6: Auto-Handoff Timing (Occupancy + Phase Boundary)

**Canonical rule: `workflow-rules.md §Context Pruning`** (handoff-timing SSoT). Handoff timing is driven by **context occupancy + phase boundary**, NOT turn count — see `.agentcortex/docs/guides/token-governance.md §6.1` for the cross-platform caching/compaction rationale. This rule adds the escalation behavior layered on that signal:

**AI SHOULD** (advisory — not an enforced gate):

1. **High occupancy OR at a phase boundary** (after a review PASS / ship / between work units): suggest `/handoff` + a fresh conversation.
2. **If a long session keeps going with no clean boundary**: write a `## Checkpoint` to the Work Log automatically (cheap insurance), even if the human ignored the suggestion.
3. **If context quality is visibly degrading** (repetition, lost detail, contradictory state): escalate — "⚠️ Context quality is degrading — strongly recommend `/handoff` now."

**Turn-count fallback (heuristic only)**: where occupancy genuinely can't be estimated, use the coarse ladder ~8 (suggest) → ~12 (checkpoint) → ~15 (escalate) as a proxy.

**Rationale**: Humans ignore warnings; the AI protects context quality by checkpointing regardless. But a premature handoff resets the warm prompt cache (`token-governance.md §6.1`), so trigger on occupancy/boundary — not a turn timer.

---

## Summary: What the Human Needs to Do

| Situation | Human Action | AI Action |
| --- | --- | --- |
| Session might crash | **Nothing** | Auto-writes `## Checkpoint` every 3+ implementation turns |
| Switching models | **Copy-paste one line** | Auto-saves state, offers a WIP commit, generates the line |
| Session crashed | **Just start `/bootstrap`** | Auto-detects Work Log + orphaned git changes, auto-resumes |
| Plan is wrong mid-implementation | **Nothing** (or just say "計畫有問題") | Auto-rolls back state, re-plans, logs justification |
| Blocker discovered | **Answer one yes/no** | Manages task parking and switching automatically |
| Context filling up / at a phase boundary | **Nothing** | Suggests handoff on occupancy + phase boundary (turn-count ~8/12/15 only as a fallback proxy) |

> **Design Principle**: The human's cognitive load is near-zero. The AI is the process manager.

---

## Further Reading

- [Worked Example: One Feature, Start to End](./PROJECT_EXAMPLES.md)
- [Engineering Guardrails (Constitution)](../../.agent/rules/engineering_guardrails.md)
- [Agent Model Guide (Model Selection)](https://github.com/KbWen/agentic-os/blob/main/docs/AGENT_MODEL_GUIDE.md)
