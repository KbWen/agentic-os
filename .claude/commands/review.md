---
description: "Full flow, step 4: look for bugs, security holes and missed rules. Changes no product code."
disable-model-invocation: true
---
# /review

Execute the canonical workflow: `.agent/workflows/review.md`

## Required reads before execution

1. `.agent/rules/security_guardrails.md` — auto-enforced during review
2. Active Work Log, if there is one: it must contain implementation evidence (none: `review.md §Phase Verification`)

## Execution

Follow every step in `.agent/workflows/review.md` sequentially.
Focus on regressions, compatibility risks, scope creep, and security findings.
List findings by severity with file references.
End response with ⚡ ACX.
