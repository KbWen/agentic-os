# Engineering Guardrails (Constitution)

Non-negotiable principles for agent-driven development, in every project that uses this framework.

## Reading Mode

- **Full Mode** (`feature`, `architecture-change`, `hotfix`): read this file once, whole, at `/bootstrap`, and log `Guardrails loaded: all` in `## Session Info`. What holds only under a condition stands in `.agent/when/`; open such a file when its condition holds.
- **Quick Mode** (`quick-win`) and **Lite Mode** (`tiny-fix`): do NOT read this file. The rules a quick-win needs are in `bootstrap.md` §1; `AGENTS.md` §Core Directives is enough for a tiny-fix. The task escalates: read it then.

## 1. Core Philosophy

### 1.1 Correctness First

- Correctness > Performance/Complexity/Features.
- Unverifiable behavior is classified as UNSAFE.

### 1.2 Explicit Over Implicit

- Assumptions, preconditions, limitations MUST be explicitly stated.
- Implicit magic behavior is PROHIBITED.
- Storage↔domain conversions MUST be explicit and defined in one named place, not implicit casts or ad-hoc field copying at call sites.

### 1.3 Reproducibility by Default

- Same input MUST yield same output.
- Randomness MUST be controllable, toggleable, and traceable.

## 2. Change Safety Principles

### 2.1 Small & Reversible Changes

- Micro-patches preferred.
- Rollback MUST be designed upfront.

### 2.2 Preserve Existing Behavior

- DO NOT alter existing semantics unless explicitly requested.
- New behavior MUST be feature-flagged or config-driven.

## 3. Data & Time Integrity

- Look-ahead bias PROHIBITED.
- Exact temporal ordering MUST be stated.
- Input -> Output causality MUST be clear.

## 4. Design Before Implementation

- BEFORE coding, MUST provide: Problem understanding, Design, Trade-offs, Risks.
- If ambiguous, priority is CLARIFICATION.

### 4.1 Confidence Gate (Auto-Enforced)

Before executing any implementation step, AI MUST internally assess and state:

- `Confidence: [0-100]%` with a 1-line rationale.
- **< 80%**: STOP. Surface the uncertainty and ask a clarifying question. DO NOT proceed.
- **80–90%**: State the assumption explicitly, then proceed with caution.
- **> 90%**: Proceed normally.

Above 90% no prose about it, but the `/plan` block and the log lines of `/plan`, `/implement` and `/ship` always carry the field (`Confidence: 95% — high`), so that the gate can be checked.

### 4.5 Anti-Rationalization Rule

Before emitting any verdict (phase pass/fail, classification, completion claim), the agent MUST form conclusions from evidence first — not construct evidence to support a pre-formed conclusion. Operationally: every PASS verdict requires a traceable evidence citation (`file:line`, test name, or tool output) **written to the Work Log before the verdict appears in the same response**. A narrative argument with no concrete citation is a rationalization, not evidence. If no citation can be written to the Work Log first, the verdict MUST be `UNPROVEN` until evidence is recorded.

### 4.2 Spec Freezing (SSoT Protection)

- When the user approves a Spec, it MUST be marked as **FROZEN** (e.g., via YAML frontmatter `status: frozen`).
- **Shipped Status**: After `/ship` delivers a spec's feature, `/ship` sets `status: shipped` on the spec frontmatter. Its ACs are what users now rely on, and its text says what holds **now**: one topic, one spec. A later change on that topic changes the AC in place, `(changed <date>: <why>)`; git keeps the old text. The ACs hold unless something later says otherwise: a newer spec (it `EXTENDS` this one, or has the later `created:`), a line under an older `## Amendments` (fold it in when you next change the spec), the Domain Doc L1 or the user's request (against a recorded decision: ask first), or code from before the task (Diff Base) already does the same thing another way: new code then follows that code, which is not changed back, and the reply names the AC and offers to correct the spec. That last case never covers a security AC (login, access, secrets, input checks), an AC the code merely does not show yet, or the task's own diff. No AC relaxes a gate or a security rule. A spec nobody wants any more: with the user's OK set only `status: cancelled`; the next `/ship` drops its index line.
- A shipped spec's design text is **history** and MUST NOT be cited as current design: read the Domain Doc L1 (`docs/architecture/<domain>.md`), when present (`/app-init` creates `docs/architecture/` on demand).
- AI agents MUST NOT modify, review, or suggest refactoring for any document marked as `FROZEN` during normal tasks.
- **Exception (AI-Initiated Unfreeze)**: If the AI discovers that a FROZEN spec must be changed (due to a bug or requirement change), the AI MUST:
  1. **STOP** and surface the issue explicitly: "⚠️ [Filename] is FROZEN but requires update: [Reason]. Approve to unfreeze and continue? (yes/no)"
  2. Only proceed after user responds **YES**.
  3. Set status to `draft`, make changes, then re-freeze during `/ship`.

### 4.3 Discovery Ownership

`/plan` owns discovery: existing code patterns, doc lookup and spec alignment. Insufficient at implement time: `/research`, no ad-hoc checks.

### 4.4 Design-First Rule (UI Changes)

Changes to what users see need a design first: a DSoT link (Stitch, Figma, Pencil) **or** a committed wireframe file (`docs/design/<screen>.md`). **No design artifact = No UI Implementation**: the task MUST NOT proceed past `/plan`. Agent MUST stop and ask for one. Scope, exemptions and each phase: `.agent/when/ui.md`.

## 5. Testing & Verification

- Logic Change -> Add Test.
- Interface Change -> Verify Compatibility.
- **Sanity Check**: Is output bounding safe? Side-effects?
- **Doc-First Pillar**: Architecture/Core logic changes MUST precede with Spec/ADR in `docs/`.
- **Locations**: ADRs `docs/adr/ADR-[ID]-[kebab-case].md`, specs `docs/specs/[feature-name].md`, guides `docs/guides/[topic].md`, Work Logs `.agentcortex/context/work/<worklog-key>.md`.
- **Write Path Guard**: Agents MUST NOT write project specs or ADRs to `.agentcortex/specs/` or `.agentcortex/adr/`.
- **Private Context**, `.agentcortex/context/private/` (local-only, gitignored): personal environment configs, private remote URLs, credential references, team workflows not meant for a public repo; never architecture docs, contribution guides or public standards. Uncertain: present options to the user in `/plan`; deciding alone is PROHIBITED.

### 5.1 Service & Provider Test Coverage

- Every new Service class or Provider MUST have ≥ 1 unit test before Ship. No test = **Ship Gate FAIL**.
- Test count regression (fewer passing tests than the last committed baseline) MUST have written justification in the Work Log. Undocumented regression = **Ship Gate FAIL**.

### 5.2 Error Surface Rules

- An error crossing a Service/Provider boundary MUST use the module's declared error contract (error value, result type, or documented exception; declare one if absent); an unhandled exception escaping it = **Gate FAIL**.
- Every `catch` block MUST include at minimum a log statement. Silent `catch {}` with no logging = **Review Gate FAIL**.

### 5.2a Error Observability (Production-Safety Critical)

Error logging MUST use a **production-observable sink** — a logger that survives release builds and reaches operators in production.

- ✅ Acceptable: framework logger (`Logger.error()`, `log.error()`), crash reporter (`errorReporter.capture()`), structured logging to stdout consumed by production infrastructure.
- ❌ Prohibited as sole error path: any API that is stripped, tree-shaken or no-op'd in release builds, or whose output reaches no production collector.

**Scope**: `/review` checks each `catch` block. This rule applies to application/service code (e.g., `src/`, `app/`, `lib/`, `packages/`). **Files in `tools/`, `scripts/`, `scratch/`, and test directories are automatically exempt.**

### 5.2b Evidence Truncation Rule

Agents MUST NOT paste raw terminal output verbatim into Work Logs.

How much of a test run: `shared-contracts.md §Verification Before Completion`, gate 3. Build/lint output: only error-level output, unless warnings are the subject of the task.

### 5.3 Spec Drift Prevention & Test Quality

**Spec Drift Prevention**
- Before implementing any feature, the agent MUST read the corresponding Spec file in `docs/specs/`. Missing spec for a non-trivial feature = **Bootstrap Gate FAIL**.
- If implementation deviates from the spec (even slightly), STOP and report the deviation before proceeding. Silent scope expansion or shrinkage = **Gate FAIL**.

**Test Quality**
- Unit tests MUST cover: happy path, error path, and at least one boundary condition. A test asserting only `expect(result, isNotNull)` is insufficient — test actual values.
- For date-based, time-based, or numerical-boundary logic: always include edge cases (zero values, first/last day of period, maximum boundary).
- Tests MUST verify behaviour, not implementation. Mirroring the implementation formula in an assertion without validating the business rule is insufficient.

### 5.4 YAGNI — You Aren't Gonna Need It

- Do not introduce abstract base classes, mixins, or utility layers unless there are 3+ concrete use cases already in the codebase.
- Single-file implementation first; refactor to a shared abstraction only when the third real consumer exists.
- Adding a new dependency requires justification in the PR or Work Log: explain why existing code cannot solve the problem.

## 6. Explainability & Traceability

- Big decisions and intermediate results MUST be traceable ("Why was this done?").

## 7. Scope Discipline

- ONLY solve requested issue; a gap in your own bug fix belongs to it. If larger issue discovered, output a "Follow-up Issue" recommendation.

## 8. Agent Operating Mode

- **Default**: Conservative, Explainable, Stable.
- **When Uncertain**: State ambiguity, provide 2-3 options, DEFER high-impact decisions to user.
- **Standing instructions are not gate answers**: "keep going", "finish this wave" or permission to merge cover execution inside decided scope. They do not answer a decision the governance reserves for the owner — freezing or unfreezing a spec, amending an accepted ADR or a frozen AC, a force push, an owner-decision backlog row. Ask that question explicitly, keep the work a draft until it is answered, and record where it was answered (chat date, PR), not an approval sentence.

### 8.1 Bug Fix Protocol

**MFR (Minimal Reproducible Failure)**: BEFORE any fix, MUST provide:

- Repro steps (≤3 steps), Expected vs. Actual behavior.

**2-Strike ESC**: If the SAME issue fails after 2 patches:

1. STOP patching immediately.
2. Output diagnostic: modified code blocks, call relationships, behavior diffs ONLY. ❌ No narrative claims.
3. Record failure in Work Log and DEFER to user for escalation.

**Active Tracking**: After each failed patch attempt, AI MUST append to Work Log: `Patch Attempt [N]: [1-line result]`. When N ≥ 2, the 2-Strike ESC is automatically triggered.

**Async/Data-Flow Safety**: When modifying async or data-flow code, MUST verify: error handling, race condition guards, and loading state management.

### 8.2 External Tool Delegation Protocol

External CLI tools are optional. Work goes to one (`ask-openrouter`, `codex`, `claude`): `.agent/when/external-tool.md` first.

## 9. Intent Safety Rules

Inside a workflow, natural language, keywords and slash commands trigger the same gates; which request needs a workflow: `AGENTS.md §Agentic OS Runtime v1`, item 1.

### 9.1 Acknowledgments

Inputs such as "OK", "Sure", "Got it", "好", "收到", "沒問題":

- The last message asked one thing or proposed one step → it is accepted; do exactly that.
- Several options are open → ask which one.
- Nothing is pending → confirm receipt; no state transition or execution. A closing "Next: `/ship`" line is information, not a proposal.

An acknowledgment MUST NOT cover more than the message it answers. For a destructive command, that message must have stated the blast radius and rollback plan.

### 9.2 Vague Inputs (Must Clarify)

Inputs without a clear action verb or direction MUST prompt a clarification question:

- EN: "fix it", "tweak something", "make it better", "adjust this"
- ZH: "弄一下", "調整一下", "改改看", "處理一下"

NEVER guess intent. NEVER proceed on vague input.

### 9.3 Search Policy (Lexical-first)

ALWAYS use lexical search first (ripgrep, path lookup, directory listing); semantic search ONLY after lexical search yields no results; still unresolved: ask a targeted question.

### 9.4 Namespace Isolation (Downstream Safety)

Files listed in `.agentcortex-manifest` are ours; everything else, also inside `.agent/`, belongs to the project. A user's command with the same name as ours wins. Unclear which one is meant, or a user workflow runs: `routing.md §Name Clash`.

## 10. vNext Governance & Classification

`bootstrap.md` §0 and §1 step 5 classify. Order of the phases: bootstrap → (spec) → plan → implement → review → test → ship; `quick-win` may ship after implement. In doubt, `.agent/when/class-in-doubt.md` holds the full text of:

§10.1 Escalation Rules, §10.2 Gate Type & Evidence Standards, §10.3 Tiny-Fix Fast-Path, §10.4 Quick-Win Fast-Path.

### 10.5 Ship References Hard Gate

- For `feature` / `architecture-change`, the ship phase MUST verify the references in single-line format: `ship:[doc=<path>][code=<path>][log=<path>]`. Any field missing: AI MUST reject shipping and list it.

### 10.6 Completion Guard (Anti-Silent-Exit)

A task nears completion (the user says "done", "完成了", "差不多了", or all planned steps are finished): AI MUST self-check BEFORE responding, except for a `tiny-fix`:

- `feature` / `architecture-change`: name `/ship` as the next step; `/handoff` when unfinished work goes to someone else.
- `quick-win` or higher, and `## Lessons` holds no more than `none`: suggest `/retro` in one closing line only when the task produced a repeatable lesson. Do not ask and wait.

## 11. Multi-Person Collaboration Rules

`workflow-rules.md` §Multi-Person / Multi-Session Collaboration.

### 11.1 Ship Guard (SSoT Merge Protection)

Somebody else changed `current_state.md` since the task started: AI MUST warn, ask, and then merge additively, NOT overwrite. Steps: `ship.md §State Update & Archival`, 1.

## 12. Data & Code Integrity Protection

For `feature`, `architecture-change` and `hotfix`.

### 12.1 Read-Before-Write
Any task that modifies an existing file MUST:
1. Read the full file first.
2. Record in the Work Log what was found: file purpose, key exports, and any sections that will change.
Skipping this step is a gate violation — the task cannot proceed to Implement.

### 12.2 Test Gate (mandatory before commit)
- The project's linter/analyzer MUST produce **zero errors** (warnings are allowed but must be noted).
- The project's test suite MUST pass with **zero failures**. Its commands belong in the project README (or `/app-init`).
- Red on either = no commit, no ship. No exceptions.
- Evidence MUST be recorded in the Work Log under "Test Gate Results", truncated per §5.2b.

### 12.3 Migration Safety

A change to a database schema: `.agent/when/database.md` before the first line of it.

### 12.4 No Silent File Shadowing
Before creating any new file:
1. Check whether a file with that name already exists anywhere in the project.
2. If a match is found, document the conflict in the Work Log and resolve intentionally (rename, merge, or replace with justification).
Never silently overwrite an existing file.

### 12.5 Rollback Awareness
Every implementation task MUST include in the Work Log:
> **"Rollback plan: How do I undo this if it breaks production?"**
Acceptable answers: revert commit SHA, feature-flag toggle, migration rollback steps. "Delete the file" is not sufficient.

## 13. Governance Change Norms (Deletion-First + ADD-Gate)

A change to the framework itself (`AGENTS.md`, `.agent/`, `.agents/`, `.agentcortex/` outside `context/`) or a new MUST/NEVER/gate: `.agent/when/framework-files.md` before the first edit.
