# /bootstrap

Execute the canonical workflow: `.agent/workflows/bootstrap.md`

## Reads

Run bootstrap §0 first. If it does not exit as tiny-fix, read `.agent/rules/state_machine.md` (phase transitions) before §1; §1 reads `.agentcortex/context/current_state.md`.

## Execution

Follow every step in `.agent/workflows/bootstrap.md` sequentially.
The user's task description is: $ARGUMENTS

- With a task: after the report, continue per `AGENTS.md` Runtime v1 items 6-7 in the same turn.
- With no task: end after the report.
- End response with ⚡ ACX.
