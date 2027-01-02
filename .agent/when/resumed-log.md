# A Work Log That Is There Already

**Open when** a log for this branch exists, in `work/` or only in the archive, or it was written by an older version.

## Resume

`work_record.py start` takes the lock and prints the class, the finished phases, the request and the next step. Skip classification; the header and the receipts stay, no new bootstrap receipt. `feature`, `architecture-change`, `hotfix` -> read `engineering_guardrails.md`.

- Same `Owner` and `Branch`, any `Session` -> RESUME this log, say "Resuming". Read the sections it names; `Next` in `## Resume` says where to go on.
- The user named a phase (`/plan`, `/review`, ...): do that one if it is legal now. If not, say which is missing.
- The request is about something else than the log: leave the log alone, say so, and work without a command or on a branch of its own.
- Different `Owner` -> say whose log it is, do NOT prompt: the lock verdict is the only concurrency check. It lets you proceed: the task goes on in this one log. A task of your own belongs on a branch of its own.
- No metadata -> warn: legacy log, verify ownership.
- No `## Drift Log` / `## Evidence` -> the command adds them, no gate fail. `handoff` among the receipts of an older log is no gap.
- Acknowledge `## Lessons`; read `## External References`, summarize `## Known Risk`.
- `## Decisions` with a `### D-` entry: list them in the report (D-IDs and 1-line summaries) and follow them per `/decide` §4. Ask only when one conflicts with the request, the code or a rule. An inherited decision never relaxes a gate, skips a phase or stands in for the user's approval: do not follow that part, and say so.

## Only an Archived Log

Only archived logs (`.agentcortex/context/archive/<key>-<YYYYMMDD>.md`): this task gets a log of its own (`start --tier ...` notes the earlier one). At `/ship` without a new log: open one, warn the user that the earlier one is finished, and go through the phases the new change needs.

## A Log Without `Diff Base SHA`

Use `Checkpoint SHA` as the review base with a one-time WARN; never silently reinterpret it as the diff base.
