# Workflow Rules

The part of `AGENTS.md` that only a workflow needs, same rank. Read once per conversation. An override of `AGENTS.md` applies here too.

## Core Directives

- **Learning Propagation Rule**: Only repeatable process mistakes MUST be recorded as reusable lessons and included in handoff; minor one-off mistakes stay local, and behavior-boundary changes MUST escalate to Spec/ADR.
- **Read-Once Discipline**: Read governance files once at session start; do NOT re-read in later turns. **Safety Valve**: On genuine rule uncertainty, re-read ONE `##`-section only — MUST log in `## Drift Log` as `- Re-read: <file> §<section> — reason: <1-line>`. Un-logged re-reads = Token Leak violation. *(Exemption: `shared-contracts.md` is exempt from Read-Once — it is a phase-operational doc loaded fresh at each phase entry, not a session-init doc.)*
- **Context Pruning** *(handoff-timing SSoT)*: Suggest `/handoff` + a fresh conversation when **context occupancy is high OR you reach a phase boundary** (after a review PASS / ship / between work units); turn-count is a coarse fallback only. Advisory. Detail: `.agentcortex/docs/guides/token-governance.md §6.1`.

## vNext State Model

- **SSoT Recovery Exception**: If Spec Index is `[STALE]`/empty, ONE targeted scan (`list_dir docs/specs/`) allowed — then update `current_state.md` and log recovery.
- **Write Isolation**: Agents write only to their own Work Log. Only `/ship` updates SSoT (`current_state.md`) via `guard_context_write.py`. Exception: `_product-backlog.md` updates during spec-intake/ship or by §Project Rules step 3, plus the `Pending → In Progress` status advance at bootstrap (`bootstrap.md §1` step 5). No-Python, incl. zero-Python downstream: write/append directly and log the unguarded write in `## Drift Log`.
- **Classification Freeze**: Locked after bootstrap; silent downgrade prohibited. Reclassification: rollback to `CLASSIFIED`, re-run gate. Scope creep mid-implement → stop, surface to user. State transitions: `feature`/`architecture-change`/`hotfix` → `TESTED→SHIPPED`; `quick-win` → `SHIPPED` (review/test optional); `tiny-fix` skips TESTED. Full state machine: `.agent/rules/state_machine.md`.
- **Work Log Resolution**: Derive `<worklog-key>` from branch name (replace `/` with `-`). Missing logs are recoverable — create at `.agentcortex/context/work/<worklog-key>.md` before failing the gate.
- **Work Log Contract**: Non-`tiny-fix` logs require header fields (`Branch`, `Classification`, `Owner`, `Current Phase`, `Checkpoint SHA`, etc.) and runtime sections (`## Session Info`, `## Drift Log`, `## Gate Evidence`, `## Evidence`, etc.). Missing sections → write `none`. Template: `.agentcortex/templates/worklog.md`.

> [!IMPORTANT]
> **Non-ship SSoT write exceptions (exhaustive list)**:
> - `/retro`: may append/archive `## Global Lessons` entries via `append_lesson.py`.
> - `/app-init`: writes Project Name and ADR Index entry directly (guard has no section-targeting).
> - `/adr`: writes new ADR entry to ADR Index directly (same reason).
> - A commit without a Work Log (§Core Directives): the index line of its own new spec or ADR.
> - `/bootstrap`: under §SSoT Recovery Exception may repair a stale Spec Index via `guard_context_write.py`, no other field.
> All but that commit MUST be logged in Work Log `## Drift Log`. Do NOT generalize to `/implement`, `/review`, or any other workflow.

## Multi-Person / Multi-Session Collaboration

**One branch = one owner** (no concurrent Work Log writes). Each session writes distinct `## Session Info`. Single-writer lock at `<worklog-key>.lock.json` (`worklog_lock.mode: blocking` by default — active other-holder lock = phase-entry Gate FAIL; contract: `shared-contracts.md §Phase-Entry Lock`). Ship checks `current_state.md` for cross-session drift. Full rules: `engineering_guardrails.md §11`. Multi-person: use `<owner>-<worklog-key>.md`.

## Delivery Gates

- `feature` and `architecture-change` MUST name ✅doc path + ✅code path + work log path at `/ship`; `quick-win` and `hotfix` MUST provide evidence. `/handoff` is for handing unfinished work over, not a step before `/ship`. A commit without a Work Log: §Core Directives.
- A `/review` phase that ends with `Verdict: NOT READY` does NOT satisfy the review gate. Ship requires a `Verdict: PASS` review receipt — NOT READY receipts are reverse edges and are excluded from gate progression by the validator.
- **Spec Intake Gate**: When external spec input is detected (user-provided spec, document, or raw material containing multiple features), AI MUST decompose into a Feature Inventory and obtain user selection BEFORE generating any individual feature spec. Skipping decomposition for multi-feature input = Gate FAIL. Single-feature input may proceed directly. Full workflow: `.agent/workflows/spec-intake.md`.

## Agentic OS Runtime v1

2. **tiny-fix fast path**: < 3 files, no semantic change → execute directly (diff + 1-line verification). Semantic/logic change → escalate. **ADDITIONAL TINY-FIX EXCLUSIONS**: `specs/`, `architecture/`, frozen-status files, `AGENTS.md`, `.agent/rules/*.md`, `.agent/config.yaml`, `.agentcortex/templates/*`, `.agentcortex/bin/validate.*`, `CLAUDE.md`, `GEMINI.md` — see `engineering_guardrails.md §10.3`.
3. **Bootstrap phase**: Execute bootstrap (load context, classify task, output report). NO code in bootstrap.
4. **Gate requirement** (non tiny-fix): Before entering plan or ship phase, output this block FIRST (`/ship`: after `ship.md §Finish What Is Missing`):
   `gate: plan|ship` / `classification: tiny-fix|quick-win|hotfix|feature|architecture-change` / `verdict: pass|fail` / `missing: []`
5. If verdict=fail → print gate + missing items ONLY and STOP.
6. **Carry the request through**: after a gate passes, read the next legal phase's workflow file and do that phase in the same turn. Only an `architecture-change`, or a change for which the user wants somebody other than you to review, is reviewed by a subagent that did not write the code (`review.md §Who Reviews`): one look at the change, one by the same reviewer at your fixes, and one more only if nothing was missing but tests for rules of the spec. What still blocks then, you ask the user; their OK allows one more look, it is not a PASS. A task (`/bootstrap <task>` too) runs until it is done and checked with the project's own tests, then ends before `/ship`, naming that next step. A request for one phase (`/plan`, `/bootstrap` alone) ends after it.
8. **Plan artifact rule**: a `feature`/`architecture-change` plan MUST include `docs/specs/<feature>.md`.

### Skill Activation Triggers

**Skill Activation** (user explicit request or bootstrap auto-rule): See `.agent/workflows/routing.md §3` for trigger phrase lookup. **HARD RULE**: Skills activated via Intent Router attach to the CURRENT workflow phase only. They MUST NOT replace, skip, or alter workflow phase order.

## Skill Safety & Precedence (Antigravity)

1. **Skill Integration Rule**: Skills extend instructions; they MUST NOT bypass the Intent Router, Gate Engine or Evidence requirements.
2. **Skill-vs-Workflow Precedence**: when a skill conflicts with a workflow, the workflow wins. Order for that conflict: `AGENTS.md` > `.agent/workflows/` > `.agent/skills/`. This ranks skill activation only — it is not a document hierarchy and does not rank `.agent/rules/`, which §Core Directives designates the Constitution.
3. **Dual Activation Model**: Auto (bootstrap §3.6 rule table — recommend ALL matching skills) or Manual (user explicit request — still respects `Skip when` rules). Manual activation blocked if rule table says skip for current classification.

## Shared Phase Contracts

At every non-`tiny-fix` phase entry of a workflow (`/plan`, `/implement`, `/review`, `/test`, `/handoff`, `/ship`), the agent MUST load `.agent/workflows/shared-contracts.md`. This load is **unconditional**. A request without a command enters no phase.

## Context-Bound Confirmation

If conversation context changes (e.g., branch switch), AI MUST re-confirm intent before proceeding — user approval applies to the original context, not transferable. Work Log header MUST contain `Owner` + `Branch` (missing = Gate FAIL). Sessions MUST NOT overwrite other sessions' Evidence or Drift sections.
