---
description: "Full flow, last step: check the evidence, commit and archive the record."
disable-model-invocation: true
---
# /ship

Execute the canonical workflow: `.agent/workflows/ship.md`

## Required reads before execution

1. `.agent/rules/security_guardrails.md` — final security check
2. Active Work Log, if there is one

## Execution

Follow every step in `.agent/workflows/ship.md` sequentially.
Missing review or test: `ship.md §Finish What Is Missing`. Anything else that is missing: FAIL the gate and list it — do NOT proceed.
End response with ⚡ ACX.
