# /ship

Execute the canonical workflow: `.agent/workflows/ship.md`

## Required reads before execution

1. `.agent/rules/security_guardrails.md` — final security check
2. Active Work Log — for `feature` / `architecture-change`, handoff references
   `ship:[doc=<path>][code=<path>][log=<path>]` (`quick-win` / `hotfix` are exempt)

## Execution

Follow every step in `.agent/workflows/ship.md` sequentially.
If any required gate field is missing, FAIL the gate and list missing fields — do NOT proceed.
End response with ⚡ ACX.
