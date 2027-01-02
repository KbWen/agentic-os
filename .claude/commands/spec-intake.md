---
description: Split a document with several features into a backlog you choose from.
disable-model-invocation: true
---
# /spec-intake

Execute the canonical workflow: `.agent/workflows/spec-intake.md`

## Required reads before execution

1. `.agentcortex/context/current_state.md` — check for existing `_product-backlog.md`

## Execution

Follow every step in `.agent/workflows/spec-intake.md` sequentially.

The user's spec input is: $ARGUMENTS

- If multi-feature input: decompose into Feature Inventory, ask user which to start.
- If single-feature: proceed directly to spec generation.
- Generate `docs/specs/<feature>.md` with quality assessment.
- Flag inferred items for user confirmation.
- After the user approves the spec and it is frozen, continue to `/bootstrap` in the same turn (§5).
- End response with ⚡ ACX.
