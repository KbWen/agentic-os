@AGENTS.md

# Claude Integration Entry

`AGENTS.md` is already in context via `@import`. This file only adds Claude-specific dispatch. **Do NOT duplicate AGENTS.md rules here.**

## Startup (every conversation)

1. **Choose the way to work before any file edit, not at the edit moment** (`AGENTS.md §Agentic OS Runtime v1`, item 1):
   - No command → what that item names; §Project Rules come before the first edit. Do not open the workflow files.
   - A `/command`, the task of an unfinished Work Log, or another case named there → `.agent/rules/workflow-rules.md`, then its workflow, which says what else to read.
2. If `.agentcortex/context/private/downstream-capabilities.yaml` declares `knowledge_sources:`, read that block; before planning or reviewing a change in a KB-routed domain, consult the declared KB per `AGENTS.md §vNext State Model`. A task outside the KB's routes needs no KB read. *(Skip for tiny-fix; absent file = nothing to read.)*

## Slash Commands

`/command` dispatches via `.claude/commands/<command>.md` → canonical workflow at `.agent/workflows/<command>.md`.

## Skills

Skill metadata: `.agent/skills/*`. Full instructions: `.agents/skills/*/SKILL.md`. Activation and cache policy: `workflow-rules.md §Skill Safety & Precedence` and `shared-contracts.md §Phase-Entry Skill Loading`.

## Validate

Run `.agentcortex/bin/validate.sh` or `.agentcortex/bin/validate.ps1` after changing framework files (`AGENTS.md`, `CLAUDE.md`, `.agent/`, `.agents/`, `.agentcortex/` outside `context/`) and at `/ship`; product-only changes do not need it.
