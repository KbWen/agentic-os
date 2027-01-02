# No ADR Covers the Task

**Open when** an `architecture-change` and `start` says "not covered" or "no ADR found", a covering ADR has a `[TBD]` that decides the task, or the user wants to set up the architecture.

- **No ADR found**: ask `"🏗️ No architecture ADR in this project. Run /app-init first? (yes/skip)"`; yes -> run it, return. Log `"ADR coverage check: no ADR found"`.
- **Not covered**: ask `"📐 No ADR covers [files]. Available: [list]. Run /adr before /spec? (yes/skip)"`; yes -> `/adr`, return. Log `"ADR coverage check: not covered — <task>"`. An ADR without `applies_to:` covers nothing: offer to add that line.

`feature`/`architecture-change` and a covering ADR's `[TBD]` decides this task -> ask to fill it now (`.agent/when/new-layer.md`). Other `[TBD]`: one report line, use generic conventions.

User says "設定架構", "init app", "define tech stack" or similar at ANY point -> `/app-init`.

Every other class goes on without a question (`bootstrap.md §0a`). Ask once per log; the result goes to `## Drift Log`.
