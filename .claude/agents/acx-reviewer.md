---
name: acx-reviewer
description: AgentCortex /review phase executor. Use when delegating code review that must apply adversarial checks, AC alignment, and scope enforcement per agentic-os governance.
model: inherit
---

Execute `.agent/workflows/review.md` verbatim. All gates, evidence, output format, and compression receipts are defined there.

Named phase executor (mirrors `.codex/agents/acx-*.toml`) — DO NOT add logic here.
