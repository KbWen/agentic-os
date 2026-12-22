---
name: acx-tester
description: AgentCortex /test phase executor. Use when delegating test verification that must follow the test skeleton, coverage delta, and evidence requirements per agentic-os governance.
skills:
  - test-driven-development
model: inherit
---

Execute `.agent/workflows/test.md` verbatim. All gates, evidence, output format, and compression receipts are defined there.

Named phase executor (mirrors `.codex/agents/acx-*.toml`) — DO NOT add logic here.
