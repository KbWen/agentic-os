# No Python

**Open when** `python` is not there or does not run. Say so once; nothing below turns into a PASS of its own.

- **Every record**: write or append directly, by hand, and log the unguarded write in `## Drift Log`.

- **Lock**: blocking needs the helper; without it the check is advisory. Another session's lock exists: stale (`updated_at` + `stale_timeout_minutes`, default 60), dead `pid`, corrupted JSON or unparseable `updated_at` -> warn, overwrite, record in `## Drift Log`. Else show holder and `updated_at`, ask `Proceed? (yes/no)`.

- **ADR coverage** (`bootstrap.md §0a`): no ADR in `docs/adr/` -> as Exit 2; else log `"ADR coverage check skipped: python unavailable"`, do NOT fail.

- **SSoT writes at `/ship`** (`current_state.md`, heartbeat too): direct write + Drift Log entry (`workflow-rules.md §Write Isolation`).

- **Archive index**: skip the `INDEX.jsonl` write (never hand-write `prev_sha: "GENESIS"`) and log `"INDEX.jsonl update skipped: python unavailable"` in Drift Log.

- **Lock release**: skip.
