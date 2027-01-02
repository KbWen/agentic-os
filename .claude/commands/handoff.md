---
description: Hand unfinished work to another session or person.
disable-model-invocation: true
---
# /handoff

Execute the canonical workflow: `.agent/workflows/handoff.md`

## Required reads before execution

1. Active Work Log at `.agentcortex/context/work/<worklog-key>.md`

## Execution

Follow every step in `.agent/workflows/handoff.md` sequentially.
Output a resumable summary including: Done, In Progress, Blockers, Next Steps, Risks, References.
Update the Work Log's Resume block for cross-turn continuity.
End response with ⚡ ACX.
