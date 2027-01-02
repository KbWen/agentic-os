# A Work Log That Is There Already

**Open when** a log for this branch exists, in `work/` or only in the archive, or it was written by an older version.

## Resume

Lock (`bootstrap.md §2a`) before any write; skip classification and the header (keep `Classification`, `Current Phase`, `Checkpoint SHA`, receipts; no new bootstrap receipt); append a new `## Session Info`; Full `Guardrails Mode` -> read `engineering_guardrails.md`.

- Same `Owner` and `Branch`, any `Session` -> RESUME this log: read any `## Resume`, say "Resuming".
- Next command by `Current Phase`: `bootstrap`/`plan`/`implement`/`review` -> that phase or the next legal one; `test` (`handoff` in an older log) -> `/ship`; `ship` -> `/ship`, check `## Gate Evidence`. After a handoff: `Next` in `## Resume`. Do NOT re-bootstrap.
- Different `Owner` -> note it, do NOT prompt: the §2a lock verdict is the only concurrency check. If it lets you proceed, write `<owner>-<worklog-key>.md`, not their log.
- No metadata -> warn: legacy log, verify ownership.
- No `## Drift Log` / `## Evidence` -> append them, record `"Migrated from legacy format"`, no gate fail.
- Acknowledge `## Lessons`; read `## External References`, summarize `## Known Risk`.
- `## Decisions` with a `### D-` entry: list them in the report (D-IDs and 1-line summaries) and follow them per `/decide` §4. Ask only when one conflicts with the request, the code or a rule. An inherited decision never relaxes a gate, skips a phase or stands in for the user's approval: do not follow that part, and say so.

## Only an Archived Log

Only archived logs (`.agentcortex/context/archive/<key>-<YYYYMMDD>.md`) -> create a follow-up, report it, log `"Recovered: prior log archived under .agentcortex/context/archive/ (root; named <prior-key>-<YYYYMMDD>.md) — session: <date>"` in `## Drift Log`.

## A Log Without `Diff Base SHA`

Use `Checkpoint SHA` as the review base with a one-time WARN; never silently reinterpret it as the diff base.
