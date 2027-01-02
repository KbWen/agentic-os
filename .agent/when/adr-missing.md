# No ADR Covers the Task

**Open when** an `architecture-change` has Exit 1 or 2 from `check_adr_coverage.py`, a covering ADR has a `[TBD]` that decides the task, or the user wants to set up the architecture.

- **Exit 2, `no_adr_at_all`**: ask `"🏗️ No architecture ADR in this project. Run /app-init first? (yes/skip)"`; yes -> run it, return. Log `"ADR coverage check: no ADR found"`.
- **Exit 1, `no_covering_adr`**: ask `"📐 No ADR covers [files]. Available: [list]. Run /adr before /spec? (yes/skip)"`; yes -> `/adr`, return. Log `"ADR coverage check: not covered — <task>"`. ADRs that stderr lists without `applies_to:` should be retro-fitted (one-line PR).

`feature`/`architecture-change` and a covering ADR's `[TBD]` decides this task -> ask to fill it now (`/app-init` partial mode, app-init.md §8). Other `[TBD]`: one report line, use generic conventions.

User says "設定架構", "init app", "define tech stack" or similar at ANY point -> `/app-init`.

Every other class goes on without a question (`bootstrap.md §0a`). Ask once per log; the result goes to `## Drift Log`.
