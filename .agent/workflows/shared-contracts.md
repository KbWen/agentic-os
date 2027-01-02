# Shared Phase Contracts

What every phase of a workflow does. Read once per conversation. `.agent/rules/workflow-rules.md` not read in this conversation yet: read it now. `tiny-fix` has no Work Log and skips all of this.

## Records

One command writes the Work Log, the lock, the receipts with their time, the archive and the ship entry. You say what was done; each option puts its fact in its section.

```bash
python .agentcortex/tools/work_record.py start --tier <tier> --request "<the user's own words, every constraint>" --paths <files> --skills "<skill>, ..." --domain <domain>
python .agentcortex/tools/work_record.py step <plan|implement|review|test> --did "<what changed, what was decided>" --confidence <0-100>
python .agentcortex/tools/work_record.py ship --what "<what a user gets>"
```

- Repeatable options of all three: `--spec <path>`, `--risk "<risk: what prevents it>"`, `--evidence "<command: result>"`, `--ref "<document or official page: why>"`, `--security`, `--red-team`, `--feedback "<finding>"`, `--note "<deviation from the plan>"`. Once: `--rollback "<how to undo it>"`.
- **`start`** opens the log of this branch. In a new conversation it takes an unfinished one up again and prints where it stands: run it first when the user names a phase there, without `--tier`. What it prints you read; `.agent/when/resumed-log.md`.
- **`step`** comes at the end of a phase that took place, never for one that did not. Not passed: `--verdict "NOT READY"` (review) or `FAIL`. The turn ends here (only this phase was asked for, a question to the user, another day): `--pause`, so that the next conversation finds no lock (`start` has it too).
- **REFUSED** = the gate fails: nothing was written, and the line says what is missing. Do what is missing, or show it to the user and STOP; never write a receipt by hand around it.
- **ERROR** = a file could not be written: run it once more, then show it. It is no held lock.
- **LOCKED** = another live session works on this log: **Gate FAIL**. Write nothing to it. Show the holder and ask the user: wait, take it over (`--takeover`, only after their OK), or another branch.
- It says that the log is long: `.agent/when/log-too-long.md` before the next phase. No Python: `.agent/when/no-python.md`, the same records by hand. No files at all: `.agent/when/no-file-access.md`.

## Every Phase

`/plan`, `/implement`, `/review`, `/test`, `/handoff`, `/ship`. Order: bootstrap → plan → implement → review → test → ship; back to implement after a NOT READY, red tests or a fix of product code; `quick-win` may ship after implement. Not clear: `.agent/rules/state_machine.md`.

1. **Phase Verification**: the phase is legal now and what it needs is there. Illegal → STOP and name the phase that is missing.
2. Load the skills of this phase, below.
3. Do the phase.
4. The 5 gates when completion is claimed, `step`, and a short answer.

## Phase-Entry Skill Loading

Open the `SKILL.md` of each of the log's `Recommended Skills` whose phase this is, once per conversation, and work by it; its checklist for this phase applies too. Several skills: the log's `## Conflict Resolution` says which wins. What a skill means for each phase stands in `.agent/when/`, open it once: `database-design` → `database.md`, `frontend-patterns` → `ui.md`, `systematic-debugging` → `bug.md`, `doc-lookup` → `external-library.md`, `kb-consult` → `knowledge-base.md`, `dispatching-parallel-agents`, `subagent-driven-development`, `using-git-worktrees` → `parallel-work.md`. `auth-security`, `api-design`: in their `## Checklist`; no `/test` cases there: `.agent/when/login.md`, `.agent/when/api.md`.

## Verification Before Completion (5-Gate Sequence)

When completion is claimed in `/implement`, `/test` or `/ship` for any non-`tiny-fix` task (not `/plan`, `/review`, `/handoff`), execute these gates IN ORDER before proceeding:

1. **Scope**: the diff holds ONLY the agreed scope and the planned files.
2. **Quality**: required tests and static checks ALL pass, no "known failures". At least one check exercises this change, incl. regressions and edge cases, not only the happy path.
3. **Evidence**: commands, outputs, versions; "it should work" is none. At most 3 lines for a success, 10 for a failure, the *most diagnostic* ones (test name, error, source line, root of the trace). The run you quote came after the last change of code.
4. **Risk**: a way back exists; known risks are listed.
5. **Communication**: what changed, what was validated, what remains, each unfinished item with a follow-up.

If ANY gate fails, the phase stays in progress.

## Phase Output Compression

Chat answers are short deltas: the block of the phase file, the log holds the rest (`Ref: Work Log §<section>`). Each phase file has its own block. Leave out any field that is `none`, `n/a` or unchanged; nothing on top of the block. Expand when the user asks.
