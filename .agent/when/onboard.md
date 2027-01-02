# Get to Know the Repository

**Open when** `/app-init --mode=onboard` is called, or the user asks for the state of the project without a task ("onboard me to this repo", "幫我熟悉這個專案", "what's the state of this project").

**Read-only**: create, change and delete no file; the answer goes to the chat only. The user wants to keep it as a document: `/govern-docs` decides where.

Read, in this order, at most 1,500 tokens; name what is missing:

1. `.agentcortex/context/current_state.md`: Project Intent, Active Backlog, the HIGH ones of the Global Lessons. Missing: say so and stop here. Then `python .agentcortex/tools/project_lists.py`: specs, decisions, last ships.
2. `git log --oneline -10`.
3. `.agentcortex/context/work/*.md`: file names and the header field `Current Phase` only.
4. `docs/specs/_product-backlog.md`, if there: pending rows by Tier.

Answer in at most 25 lines and 600 tokens:

```
🧭 Repo Onboard — <repo-name>

## Intent
<1 line>

## Active Work
- Open Work Logs: <count> (<branch: Current Phase>, ...)
- Most recent ship: <first line of the ships>

## Backlog Snapshot
- Pending features: <N> · quick-wins: <N> · architecture-changes: <N>
- Top 3 by priority or date: <names>

## Recent Commits (10)
<git log>

## Live Lessons (HIGH, at most 5)
<bullets>

## Where to Start
- New here: `AGENTS.md`. It is enough for a request without a command and for a `quick-win`; the phase files of a larger task name what else to read (`engineering_guardrails.md`).
- Going on: pick a pending row, then `/spec-intake` §8a (backlog) or `/bootstrap` (a single task).
```
