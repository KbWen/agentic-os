---
description: "Full flow, step 1: size the task and open its record; with a task it goes on to just before /ship."
disable-model-invocation: true
---
# /bootstrap

Execute the canonical workflow: `.agent/workflows/bootstrap.md`

## Reads

Run bootstrap §0 first. If it does not exit as tiny-fix, §1 reads `.agentcortex/context/current_state.md`.

## Execution

Follow every step in `.agent/workflows/bootstrap.md` sequentially.
The user's task description is: $ARGUMENTS

- With a task: after the report, continue per Runtime v1 items 6 (`.agent/rules/workflow-rules.md`) and 7 (`AGENTS.md`) in the same turn.
- With no task: end after the report.
- End response with ⚡ ACX.
