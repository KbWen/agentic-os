# An Older Project Structure, or a Migration

**Open when** `current_state.md` is missing but `docs/context.md` or `agent/` exists, or the task is a migration.

- SSoT missing but `docs/context.md` or `agent/` exists: MUST warn of a legacy structure; recommend `.agentcortex/docs/guides/migration.md`.

- Migration task: follow `.agentcortex/docs/guides/migration.md`, scan and suggest file reorganization; MUST output a plan and await user `OK` before ANY move/rename.
