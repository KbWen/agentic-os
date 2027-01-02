# The Work Log Is Too Long

**Open when** the log is over `max_lines` or `max_kb` (`.agent/config.yaml` §worklog), or `work_record.py` says that it is long. Compact it before the next phase goes on.

1. Move older details word for word to `.agentcortex/context/archive/work/<worklog-key>-<YYYYMMDD>.md`: append, never overwrite, create the folder if it is missing. What moves: older entries of `## Phase Summary`, `## Drift Log` and other notes, and a `## Resume` that a newer one replaced. The newest `keep_recent_entries` (same config) stay.
2. Turn relative links (`../`) in the moved text into plain text or URLs: the folder lies deeper.
3. Add one line to the log: `Compacted: [date], archive: [path]`.

**These stay in the log and are not summarized, folded or rewritten**; you may only add to them:

- `## Session Info`, `## Task Description`, `## Phase Sequence`, `## External References`
- `## Gate Evidence`: receipts never move
- `## Evidence`: only the entries of a completed phase may move, word for word, with a line that says where they are
- `## Decisions`: what was decided, by whom and why, is what the next session follows
- `## Known Risk`, `## Skill Notes`, `## Conflict Resolution`, the latest `## Resume`
- Findings still open in `## Security Findings`, `## Red Team Findings` and `## Review Feedback`, and the last recorded test run

`archive/work/` holds the overflow of a log that is still in use. A finished log goes to the root of `archive/`, at `/ship`.
