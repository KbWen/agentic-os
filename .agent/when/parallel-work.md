# Parallel Work

**Open when** the plan has 3+ independent subtasks, 4+ target files or cross-module scope, or work that needs a branch of its own next to this one.

## Which Skill

`feature` / `architecture-change`, advisory: 3+ independent low-coupling subtasks → `dispatching-parallel-agents`; 4+ target files OR cross-module → `subagent-driven-development`; independent parallel workstreams → `using-git-worktrees`. Add the ones you use to the log's `Recommended Skills` as `(plan-derived)` and say so in one line: `Plan-derived skills: +<skill1>, +<skill2> (written to Work Log)`.

## Subtasks for Subagents

- Define input/output contracts for each sub-task BEFORE dispatching
- Every sub-task MUST have clear Definition of Done
- Run regression tests BEFORE final merge of sub-task results

## Worktrees

- Verify the task is running inside the intended isolated worktree BEFORE modifying code
- Do NOT branch-switch inside the current worktree as a substitute for proper isolation
- If no isolated worktree exists yet and parallel branch isolation is required, STOP and create/use the worktree first
