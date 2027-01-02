# One Layer Is Added or Decided

**Open when** `/app-init --partial` is called, a `[TBD]` in the architecture ADR has to be decided, or the user adds or changes one layer of an existing project (a backend, a login, a database).

1. Read `docs/adr/ADR-00N-project-architecture.md` and see what is `[TBD]` or missing. No such ADR: the full `/app-init`.
2. Ask 1 to 3 questions in one message: called from `/bootstrap` only about the `[TBD]` that the task needs, else about the layer the user named.
3. Change this ADR, write no second one, and only as `.agent/workflows/adr.md` step 1 says: with the user's OK, in place, with a line under `## History`. The user's answer to step 2 is the OK for what it decides; anything beyond it you ask first.
4. Generate the skills the layer needs and does not have (`app-init.md` §3 and §5; a backend: `api-design`, and `database-design` if it stores data). One that is there: put the decision into its `## Conventions`, and a rule the user stated into `## Project rules`.
5. End with the summary of `app-init.md` §7, `[UPDATED]` on what changed, and go back to the task.
