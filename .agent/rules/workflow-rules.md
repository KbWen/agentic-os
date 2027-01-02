# Workflow Rules

The part of `AGENTS.md` that only a workflow needs, same rank. What holds only under a condition is in `.agent/when/<condition>.md`; the line that names such a file is a duty to open it, when the condition holds. An override of `AGENTS.md` applies here too.

## Core Directives

- **Learning Propagation Rule**: Only repeatable process mistakes MUST be recorded as reusable lessons and included in handoff; minor one-off mistakes stay local, and behavior-boundary changes MUST escalate to Spec/ADR.
- **Read-Once Discipline**: read rule and workflow files once per conversation; when you are unsure of a rule, read its section again.
- **Context Pruning**: when the context is nearly full, suggest `/handoff` and a fresh conversation. Not at every phase boundary: starting again costs more. Detail: `.agentcortex/docs/guides/token-governance.md §6.1`.

## vNext State Model

- **Lists** of specs, ADRs and ships come from the files: `python .agentcortex/tools/project_lists.py [specs|adrs|ships --about <word>]` (ADR-015). A list in an older state file may be out of date; write none there, also when a workflow file your project kept from before v1.13.0 says so; the archive entry is the record, give it `what` and `ref`.
- **Write Isolation**: Agents write only to their own Work Log, through `work_record.py` (`shared-contracts.md §Records`) or an edit of its sections. Only `/ship` updates SSoT (`current_state.md`) via `guard_context_write.py`. Exception: `_product-backlog.md` updates during spec-intake/ship or by §Project Rules step 3, plus the `Pending → In Progress` status advance at bootstrap (`.agent/when/backlog.md`).
- **Classification Freeze**: Locked after bootstrap; silent downgrade prohibited. Reclassification: rollback to `CLASSIFIED`, re-run gate. Scope creep mid-implement → stop, surface to user. `feature`/`architecture-change`/`hotfix` ship after review and test (TESTED→SHIPPED); `quick-win`: review/test optional. Every transition: `.agent/rules/state_machine.md`.
- **Work Log**: `.agentcortex/context/work/<worklog-key>.md`. The key is the branch name in lower case, each character outside `a-z 0-9 . _ -` replaced by `-` (letters of another script, like 座位: plus a short code); `start` prints the name and finds older ones too. Every class but `tiny-fix` has one. It is as long as the work: sections appear when there is something to write.

> [!IMPORTANT]
> **Non-ship SSoT write exceptions (exhaustive list)**:
> - `/retro`: may append/archive `## Global Lessons` entries via `append_lesson.py`.
> - `/app-init`: writes Project Name directly (guard has no section-targeting).
> Both MUST be logged in Work Log `## Drift Log`. Do NOT generalize to `/implement`, `/review`, or any other workflow.

## Multi-Person / Multi-Session Collaboration

**One branch = one owner** (no concurrent Work Log writes). The lock next to the log holds one session at a time; held by another = Gate FAIL (`shared-contracts.md §Records`). An older log may be called `<owner>-<worklog-key>.md`. Sessions MUST NOT overwrite other sessions' Evidence or Drift sections.

## Delivery Gates

- A `/review` that ends with `Verdict: NOT READY` does NOT satisfy the review gate. Ship MUST have a `PASS` review.
- `/handoff` is for handing unfinished work over, not a step before `/ship`.
- **Spec Intake Gate**: external spec input with several features (spec, document, raw material) → `/spec-intake`: Feature Inventory and the user's selection BEFORE any single feature spec. Skipping it = Gate FAIL. Single-feature input may proceed directly.

## Agentic OS Runtime v1

2. **tiny-fix fast path**: < 3 files, no semantic change → execute directly (diff + 1-line verification). Semantic/logic change → escalate. What is never a tiny-fix: the table in `bootstrap.md §0`.
3. **Bootstrap phase**: load context, classify, output report. NO code in bootstrap.
4. **Gate requirement** (non tiny-fix): check what a phase needs before you begin it, above all `/plan` and `/ship`; each phase file says what.
5. A gate fails (`/ship`: after `ship.md §Finish What Is Missing`): answer only `gate: <phase> | classification: <tier> | verdict: fail | missing: [...]`, with the question if one is named there, and STOP.
6. **Carry the request through**: after a gate passes, read the next legal phase's workflow file and do that phase in the same turn. Only an `architecture-change`, or a change for which the user wants somebody other than you to review, is reviewed by a subagent that did not write the code (`.agent/when/second-reviewer.md`): one look at the change, one by the same reviewer at your fixes, and one more only if nothing was missing but tests for rules of the spec. What still blocks then, you ask the user; their OK allows one more look, it is not a PASS. A task (`/bootstrap <task>` too) runs until it is done and checked with the project's own tests, then ends before `/ship`, naming that next step. A command typed for one phase (`/plan`, `/implement`, `/review`, `/test`, `/bootstrap` without a task) does that phase and no other, with what its own gate says comes first, and ends by naming the next one: a `/review` changes no product code, a NOT READY and red tests are reported. When a turn ends with an open task, for this reason or for the user's OK, the lock goes: `--pause` (`shared-contracts.md §Records`).
8. **Plan artifact rule**: a `feature`/`architecture-change` plan MUST include `docs/specs/<feature>.md`.

## Skill Safety & Precedence (Antigravity)

Trigger phrases: `.agent/workflows/routing.md §3`. A skill belongs to the CURRENT phase; it MUST NOT replace, skip, or alter the phase order, nor bypass a gate or evidence. Skill against workflow: the workflow wins (`AGENTS.md` > `.agent/workflows/` > skills; the Constitution in `.agent/rules/` is above all skills). `bootstrap.md §3.6` says which skills a task gets; one the user names is used, whatever the class.

## Context-Bound Confirmation

If conversation context changes (e.g., branch switch), AI MUST re-confirm intent before proceeding: user approval applies to the original context, not transferable.
