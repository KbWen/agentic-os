# Project Current State (vNext)

> This is the **Single Source of Truth (SSoT)** — global project state that auto-updates
> via `/ship`. You don't edit this manually; placeholders fill in as you complete work.

- **Project Intent**: [Describe your project in one line]
- **Project Name**: (set by /app-init)
- **Last Updated**: (updated by /ship)
- **Update Sequence**: 0
- **Specs, decisions, ships**: not listed here. `python .agentcortex/tools/project_lists.py` prints them from the files; without Python: `ls docs/adr docs/specs .agentcortex/context/archive`.
- **Active Backlog**: (none yet)

> [!NOTE]
> This file is the Single Source of Truth for global project context only.
> Do not store per-task progress here; write progress to `.agentcortex/context/work/<worklog-key>.md`.

## Global Lessons (AI Error Pattern Registry)
>
> Structured format:
> `- [Category: <tag>][Severity: <HIGH|MEDIUM|LOW>][Trigger: <normalized-trigger>] <lesson>`
>
> `/implement` reviews active HIGH-severity lessons before code changes. `/retro` may append new structured entries via guarded write.

(none yet)
