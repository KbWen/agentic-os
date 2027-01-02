# No Python

**Open when** `python` is not there or does not run. First try `python3`, then `py -3`: one that runs (3.9 or newer) takes its place in every command, and you need nothing below. None runs: say so once. The phases and their gates stay as they are; only the writing is done by hand, and nothing below turns into a PASS of its own. Log the first write by hand in `## Drift Log`.

## Opening the Log

Write `.agentcortex/context/work/<worklog-key>.md`, before anything else is written. The key: the branch name in lower case, each character outside `a-z 0-9 . _ -` becomes `-`, several `-` become one, no `-` or `.` at the ends, at most 100 characters. A branch name in another script (座位) keeps its letters, only `/` becomes `-`.

```markdown
# Work Log: <branch-name>

## Header
- Branch: `<raw-branch-name>`
- Classification: `<tier>`
- Classified by: `<AI name>`
- Frozen: `true`
- Created Date: `<YYYY-MM-DD>`
- Owner: `<as the user named it, else git config user.name, else session id>`
- Guardrails Mode: `<Full | Quick>`
- Current Phase: `bootstrap`
- Diff Base SHA: `none`
- Checkpoint SHA: `none`
- Recommended Skills: `<skill (reason), ... | none>`
- Primary Domain Snapshot: `<domain | none>`
- SSoT Sequence: `<Update Sequence from the SSoT header>`

## Session Info
- Agent: `<AI name>`
- Session: `<YYYY-MM-DD HH:MM UTC>`
- Guardrails loaded: <all | skipped (quick-win)>

## Task Description
- User request (verbatim): "<the user's words, including every constraint they stated>"
- [normalized task summary]

## Phase Summary
- bootstrap: classified as <tier>, skills matched, context loaded. ⚡ ACX

## Gate Evidence
- Gate: bootstrap | Verdict: PASS | Classification: <tier> | Timestamp: <ISO>

## Drift Log
- ADR coverage check: <covered — files | not covered | no ADR found>

## Evidence
- Pending: bootstrap only; no implementation evidence yet.
```

- **Lock** (advisory without the helper): another session's `<worklog-key>.lock.json` exists: stale (`updated_at` + `stale_timeout_minutes`, default 60), dead `pid`, corrupted JSON or unparseable `updated_at` -> warn, delete it, record in `## Drift Log`. Else show holder and `updated_at`, ask `Proceed? (yes/no)`. Write none yourself.
- **ADR coverage**: no ADR in `docs/adr/` -> "no ADR found". Else read `applies_to:` at the head of each and compare it with your target files.

## At the End of a Phase

- One line under `## Phase Summary`: `- <phase>: <what changed, what was decided> | Confidence: <N>%`
- One receipt under `## Gate Evidence`: `- Gate: <phase> | Verdict: <PASS | NOT READY | FAIL> | Classification: <tier> | Timestamp: <ISO, UTC, now>`. Never one for a phase that did not take place.
- `Current Phase` and `Checkpoint SHA` (`git rev-parse HEAD`) in the header; `Diff Base SHA` once, at the plan.
- What the command takes as options goes into its section: `## Evidence`, `## Known Risk` (rollback too), `## External References`, `## Security Findings`, `## Red Team Findings`, `## Review Feedback`, `## Test Gate Results` (command, exit code, commit).
- Check the same things it checks: the order of the phases, an approved spec and a rollback plan before a big plan passes, a test run after the last change of code.

## At `/ship`

- **Archive entry**: cannot be written (never by hand, nor `prev_sha: "GENESIS"`). Before the PASS receipt write in the log instead: under `## Phase Summary` `- shipped: <what a user gets, 1-2 lines> | <PR, if any> | <changed files or modules>`, and in `## Drift Log` `"archive entry skipped: python unavailable"`.
- Then move the log to `.agentcortex/context/archive/<worklog-key>-<YYYYMMDD>.md`; that name is taken: `<worklog-key>--2-<YYYYMMDD>.md`.
- **State file** (`current_state.md`), when something in it changed: direct write, and a Drift Log entry before that.
- **Lists**: `ls docs/adr docs/specs .agentcortex/context/archive`, `grep -rE "^(status|title):" docs/specs`; earlier ships of a file: `grep -rlF "<file name or module>" .agentcortex/context/archive`.
