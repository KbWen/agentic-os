---
description: Record a decision and its reason, so that nobody has to find it again.
disable-model-invocation: true
---
# /decide

Execute the canonical workflow: `.agent/workflows/decide.md`

## Required reads before execution

1. Active Work Log at `.agentcortex/context/work/<worklog-key>.md`

## Execution

Follow every step in `.agent/workflows/decide.md` sequentially.
Record the decision using the D-[N] format with reasoning, alternatives considered, and impact.
Append to the Work Log under `## Decisions`.
End response with ⚡ ACX.
