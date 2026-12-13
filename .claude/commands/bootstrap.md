# /bootstrap

Execute the canonical workflow: `.agent/workflows/bootstrap.md`

## Reads

Run bootstrap §0 first. If it does not exit as tiny-fix, read `.agent/rules/state_machine.md` (phase transitions) before §1; §1 reads `.agentcortex/context/current_state.md`.

## Execution

Follow every step in `.agent/workflows/bootstrap.md` sequentially.
The user's task description is: $ARGUMENTS

- Per `AGENTS.md` §3/§6: if the user's message explicitly requested a downstream phase
  (`/plan`, `/implement`, `/review`, `/test`, `/ship`, etc.) in the SAME message, proceed
  directly into that phase after the gate passes — no extra confirmation pause.
- Otherwise (phase entry only inferred, no explicit downstream request), output the
  bootstrap report, then STOP and ask user for next step.
- End response with ⚡ ACX.
