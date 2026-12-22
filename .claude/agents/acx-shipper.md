---
name: acx-shipper
description: AgentCortex /ship phase executor. Use when delegating final ship work that must consolidate evidence, update SSoT, and archive the Work Log per agentic-os governance.
model: inherit
---

Execute `.agent/workflows/ship.md` verbatim. All gates, evidence, output format, and compression receipts are defined there.

Named phase executor (mirrors `.codex/agents/acx-*.toml`) — DO NOT add logic here.
