---
description: The same as /plan.
disable-model-invocation: true
---
# /write-plan → alias for /plan

Alias for `/plan` (parity with the Codex/Antigravity alias flow documented in
`.agent/rules/methodology.md`). Execute the canonical workflow: `.agent/workflows/plan.md`.

Do NOT re-implement plan logic here. Follow every step in `.agent/workflows/plan.md`
sequentially. Output the plan ONLY — do NOT implement code in the same turn.
End response with ⚡ ACX.
