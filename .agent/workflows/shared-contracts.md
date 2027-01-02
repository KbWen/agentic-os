# Shared Phase Contracts

What every phase of a workflow does, loaded at every phase entry. `.agent/rules/workflow-rules.md` not read in this conversation yet: read it now.

## Every Phase

`/plan`, `/implement`, `/review`, `/test`, `/handoff`, `/ship`. `tiny-fix` has no Work Log and skips all of this.

**Enter**, in this order:

1. Take the lock (§Phase-Entry Lock).
2. **Phase Verification**: read `Current Phase` in the Work Log header. Legal: the next phase of the order bootstrap → plan → implement → review → test → ship, the same phase again, back to implement after a NOT READY, red tests or a fix of product code, and for `quick-win` implement → ship. Anything else, or not clear: `.agent/rules/state_machine.md`. Illegal → STOP. Otherwise set `Current Phase: <phase>`, and refresh `Checkpoint SHA` if there is a new commit.
3. The log exceeds the thresholds in `.agent/config.yaml` §worklog: compact it per `/handoff` §6 first.
4. Load the skills of this phase (§Phase-Entry Skill Loading).

**Leave**: the 5 gates when completion is claimed, one line `- <phase>: <summary>` in `## Phase Summary`, then the receipt in `## Gate Evidence` with the time from the clock, and a short answer (§Phase Output Compression):

```
- Gate: <phase> | Verdict: PASS | Classification: <tier> | Timestamp: <ISO>
```

## Phase-Entry Skill Loading

For each of the log's `Recommended Skills` whose `phases:` include the current one:

- **Metadata First**: before a full `SKILL.md` body, check `.agentcortex/metadata/trigger-compact-index.json` or `.agentcortex/metadata/trigger-registry.yaml` for `load_policy` and `cost_risk`. The four files in `AGENTS.md §Project Rules` open without this check, and a `## Skill Notes` entry does not replace their `## Project rules`. **Fallback**: If neither metadata file exists, go by the cache check alone — metadata absence MUST NOT block skill loading.
- **Cache Check**: A valid `## Skill Notes` cache is used; the body is then not read again. Cache hit = phase block exists AND ≥2 Checklist bullets AND ≥1 Constraint AND body > 50 chars. Thresholds: `.agent/config.yaml §skill_cache_policy`.
- **On cache miss** AND metadata `load_policy` match: read the full `SKILL.md`, then refresh that skill's `## Skill Notes` block. State: "Applying [skill-name] strategy."
- **Several skills**: the log's `## Conflict Resolution` says which wins.
- **What the skill means for each phase** stands in `.agent/when/`, open it once: `api-design` → `api.md`, `database-design` → `database.md`, `auth-security` → `login.md`, `frontend-patterns` → `ui.md`, `systematic-debugging` → `bug.md`, `doc-lookup` → `external-library.md`, `kb-consult` → `knowledge-base.md`, `dispatching-parallel-agents`, `subagent-driven-development`, `using-git-worktrees` → `parallel-work.md`.

## Phase-Entry Lock (single-writer per Work Log)

Acquire or refresh it BEFORE the first Work Log write of the phase:

```bash
python .agentcortex/tools/recover_worklog_lock.py ensure \
  --lock .agentcortex/context/work/<worklog-key>.lock.json \
  --worklog .agentcortex/context/work/<worklog-key>.md \
  --owner "<owner>" --session "<session>" \
  --branch "<branch>" --phase <entering-phase>
```

Consume the exit code per `.agent/config.yaml §worklog_lock.mode`:

- **Exit 0** (`created` / `updated` / `recovered`): proceed. A recovery already appended its own Drift Log line.
- **Exit 2** (`active` — held by another live session) under `mode: blocking` (default): **Gate FAIL**. Output the holder (owner / session / updated_at) and STOP with exactly these options: (a) wait until the lock goes stale (`stale_timeout_minutes`), (b) ask the user to approve a takeover, then re-run `ensure` with `--takeover` (requires `--worklog`; appends an audit line to the Work Log Drift Log), (c) continue on a different branch. Do NOT write to the Work Log while this gate is failed.
- **Exit 2** under `mode: advisory`: warn with holder details and ask the user to confirm before proceeding (legacy behavior).
- **Exit 3** (persistent filesystem failure): surface the error and retry once; do NOT misreport it as a held lock.

At `/ship` and `/handoff` completion, or when a finished task ends before them, attempt `release` (steps live in those workflows; failure → WARN, never gate-fail — staleness self-heals). No Python: `.agent/when/no-python.md`.

## Verification Before Completion (5-Gate Sequence)

When completion is claimed in `/implement`, `/test` or `/ship` for any non-`tiny-fix` task (not `/plan`, `/review`, `/handoff`), execute these gates IN ORDER before proceeding:

1. **Scope**: Confirm changes cover ONLY agreed scope — diff actual files vs. planned target files.
2. **Quality**: Execute required tests/static checks — ALL must pass. No "known failures". At least one check exercises this change, incl. regressions and edge cases, not only the happy path.
3. **Evidence**: Compile reproducible evidence (specific commands, outputs, versions). "It should work" is NOT evidence. **Evidence Truncation Rule (engineering_guardrails.md §5.2b)**: max 3 lines for success, max 10 for a failure: the *most diagnostic* ones (name of the test, error, source line, root of the stack trace), NOT just the first 10. **Look-timing:** the run quoted as final evidence has to postdate the last state write of this phase, Work Log writes included: re-run after it. One terminal Work Log write that records this run needs no re-run, unless it trips a check (e.g. the log-size cap): then fix and re-run until a run and its recording land clean.
4. **Risk**: Confirm rollback strategy exists. List known risks.
5. **Communication**: Output completion summary (what changed, what was validated, what constraints remain; each unfinished item named with a follow-up).

If ANY gate fails → verdict: fail; the phase stays in progress. Do NOT proceed.

## Phase Output Compression

Phase chat outputs MUST be compact deltas — the Work Log is the persistent record. Do NOT duplicate Work Log contents in chat; reuse prior evidence by reference (`Ref: Work Log §<section>`); no "awaiting confirmation" after a gate pass. Each phase file has its own block; `/bootstrap`: `bootstrap.md §3`, `/handoff`: Layer 1 only (`handoff.md §3`).
- **Output template is ceiling, not floor**: skip any field with value `none` / `n/a` / unchanged-from-prior-phase. No bonus explanations or self-summaries on top of the template. Default is terse; expand when the user asks.
