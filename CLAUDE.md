@AGENTS.md

# Claude Integration Entry

`AGENTS.md` is already in context via `@import`. This file only adds Claude-specific dispatch. **Do NOT duplicate AGENTS.md rules here.**

## Startup (every conversation)

1. **At the start of a task, enter the governed flow in `AGENTS.md` before any file edit or completion claim — decide up front, not at the edit moment. No silent direct edits.**
2. Classify task scope from the user's message:
   - `tiny-fix` (< 3 files, no semantic change) → execute directly (diff + 1-line verification).
   - `quick-win` (1–2 modules, clear scope) → read SSoT (Step 3), skip Step 4.
   - `feature` / `architecture-change` / `hotfix` / uncertain → continue.
3. Read `.agentcortex/context/current_state.md` (SSoT). *(Skip for tiny-fix.)*
4. Read `.agent/rules/engineering_guardrails.md`. *(Skip for tiny-fix and quick-win.)*
5. If `.agentcortex/context/work/<worklog-key>.md` exists, read to resume. *(Skip for tiny-fix.)*
6. If `.agentcortex/context/private/downstream-capabilities.yaml` declares `knowledge_sources:`, read that block; before planning or reviewing a change in a KB-routed domain, consult the declared KB per `AGENTS.md §vNext State Model`. A task outside the KB's routes needs no KB read. *(Skip for tiny-fix; absent file = nothing to read.)*

Conditional loading skips what a smaller classification does not need. Full mechanics: `AGENTS.md §vNext State Model`.

## Slash Commands

`/command` dispatches via `.claude/commands/<command>.md` → canonical workflow at `.agent/workflows/<command>.md`.

## Skills

Skill metadata: `.agent/skills/*`. Full instructions: `.agents/skills/*/SKILL.md`. Activation and cache policy: `AGENTS.md §Skill Safety & Precedence` and `§Shared Phase Contracts`.

## Validate

Run `.agentcortex/bin/validate.sh` or `.agentcortex/bin/validate.ps1` after changing framework files (`AGENTS.md`, `CLAUDE.md`, `.agent/`, `.agents/`, `.agentcortex/` outside `context/`) and at `/ship`; product-only changes do not need it.
