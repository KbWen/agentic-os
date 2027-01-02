---
description: "Urgent repair of a production bug: root cause, smallest fix."
disable-model-invocation: true
---
# /hotfix

Execute the canonical workflow: `.agent/workflows/hotfix.md`

## Required reads before execution

1. `.agentcortex/context/current_state.md` — SSoT

## Execution

Follow every step in `.agent/workflows/hotfix.md` sequentially.
The user's task description is: $ARGUMENTS

- Root cause analysis FIRST, then the fix.
- Do NOT skip any phases (research → plan → implement → review → test).
- End response with ⚡ ACX.
