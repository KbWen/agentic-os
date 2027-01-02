# Engineering Guardrails (Constitution)

Non-negotiable principles for agent-driven development, in every project that uses this framework.

## Reading Mode

- **Full Mode** (`feature`, `architecture-change`, `hotfix`): read this file once, whole, at `/bootstrap`. What holds only under a condition stands in `.agent/when/`; open such a file when its condition holds.
- **Quick Mode** (`quick-win`) and **Lite Mode** (`tiny-fix`): do NOT read this file, unless the task escalates. What a quick-win needs is in `bootstrap.md` §1.

## 1. Core Philosophy

Correctness > performance, complexity, features. Unverifiable behavior is UNSAFE. Assumptions, preconditions and limitations MUST be stated. Conversions between storage and domain are explicit and defined in one named place, not implicit casts or field copying at call sites.

## 2. Change Safety Principles

Rollback MUST be designed upfront. DO NOT alter existing semantics unless explicitly requested. A new behavior that is hard to undo in production goes behind a flag or a config key, as does one for which the user asks that; nothing else needs one.

## 3. Data & Time Integrity

Time series, forecasts, backtests: `.agent/when/time-series.md`.

## 4. Design Before Implementation

### 4.1 Confidence Gate (Auto-Enforced)

Before the plan and before each implementation step, assess `Confidence: [0-100]%`:

- **< 80%**: STOP. Surface the uncertainty and ask a clarifying question. MUST NOT proceed.
- **80–90%**: State the assumption explicitly, then proceed with caution.
- **> 90%**: Proceed, without prose about it.

The number goes into `--confidence` of `/plan`, `/implement` and `/ship`.

### 4.2 Spec Freezing (SSoT Protection)

- The user approves a Spec → **FROZEN**: `status: frozen`. After `/ship` delivers it: `status: shipped`.
- **Shipped Status**: a shipped spec says what holds **now**. Its ACs are what users now rely on. A later change changes the AC in place, `(changed <date>: <why>)`. Something later wins over it: a newer spec, a line under an older `## Amendments` (fold it in when you next change the spec), the Domain Doc L1, the user's request (against a recorded decision: ask first), or code from before the task (Diff Base) that already does the same thing another way: follow that code, which is not changed back, name the AC and offer to correct the spec. That last case never covers a security AC, an AC the code merely does not show yet, or the task's own diff. No AC relaxes a gate or a security rule. A spec nobody wants any more: with the user's OK `status: cancelled`, the file stays.
- Its design text is **history** and MUST NOT be cited as current design: read the Domain Doc L1 (`docs/architecture/<domain>.md`), when present.
- AI agents MUST NOT modify, or suggest refactoring for, a document marked `FROZEN` during normal tasks.
- **Exception (AI-Initiated Unfreeze)**: a FROZEN spec must change (a bug, a changed requirement):
  1. **STOP**: "⚠️ [Filename] is FROZEN but requires update: [Reason]. Approve to unfreeze and continue? (yes/no)"
  2. Only proceed after the user responds **YES**.
  3. Set `status: draft`, make the change, show it; with the user's OK it is frozen again before the plan passes.

### 4.3 Discovery Ownership

`/plan` owns discovery: existing code patterns, doc lookup and spec alignment. Insufficient at implement time: `/research`, no ad-hoc checks.

### 4.4 Design-First Rule (UI Changes)

Changes to what users see need a design first: a DSoT link (Stitch, Figma, Pencil) **or** a committed wireframe file (`docs/design/<screen>.md`). **No design artifact = No UI Implementation**: the task MUST NOT proceed past `/plan`. Stop and ask for one. Scope, exemptions and each phase: `.agent/when/ui.md`.

### 4.5 Anti-Rationalization Rule

A verdict (phase pass/fail, classification, completion) MUST be formed from evidence, never evidence for a verdict. Every PASS needs a traceable citation (`file:line`, test name, or tool output), in the Work Log **before the verdict appears**. A narrative without one is a rationalization: the verdict stays `UNPROVEN`.

## 5. Testing & Verification

- Logic Change -> Add Test. Interface Change -> Verify Compatibility.
- **Locations**: ADRs `docs/adr/ADR-[ID]-[kebab-case].md`, specs `docs/specs/[feature-name].md`, guides `docs/guides/[topic].md`, Work Logs `.agentcortex/context/work/<worklog-key>.md`; never project specs or ADRs under `.agentcortex/`.
- **Private Context**, `.agentcortex/context/private/` (local-only, gitignored): personal environment configs, private remote URLs, credential references, team workflows not meant for a public repo; never architecture docs, contribution guides or public standards. Uncertain: present options to the user in `/plan`; deciding alone is PROHIBITED.

### 5.1 Service & Provider Test Coverage

- Every new Service class or Provider MUST have ≥ 1 unit test before Ship. No test = **Ship Gate FAIL**.
- Fewer passing tests than the last committed baseline need a written justification in the Work Log. Undocumented = **Ship Gate FAIL**.

### 5.2 Error Surface Rules

- An error crossing a Service/Provider boundary MUST use the module's declared error contract (error value, result type, or documented exception; declare one if absent); an unhandled exception escaping it = **Gate FAIL**.
- Every `catch` block logs at least. Silent `catch {}` = **Review Gate FAIL**.
- Async or data-flow code: check error handling, guards against race conditions, and the loading state.

### 5.2a Error Observability (Production-Safety Critical)

Errors go to a **production-observable sink**: a logger that survives release builds and reaches operators (framework logger, crash reporter, structured stdout that production collects). Prohibited as the sole path: an API that is stripped or no-op'd in release builds, or whose output nobody collects. Applies to application/service code (`src/`, `app/`, `lib/`, `packages/`, or where this project keeps it); `tools/`, `scripts/`, `scratch/` and test directories are exempt.

### 5.2b Evidence Truncation Rule

No raw terminal output in Work Logs. How much: `shared-contracts.md §Verification Before Completion`, gate 3. Build/lint output: only errors, unless warnings are the subject.

### 5.3 Spec Drift Prevention & Test Quality

- The implementation deviates from the spec, even slightly: STOP and report before proceeding. Silent scope expansion or shrinkage = **Gate FAIL**.
- Unit tests MUST cover happy path, error path, and at least one boundary; they test actual values (`isNotNull` alone is insufficient). Dates, times and numerical limits: zero, first/last day of a period, maximum.
- Tests verify behaviour: an assertion that mirrors the formula of the implementation proves nothing about the business rule.

### 5.4 YAGNI

- No abstract base class, mixin or utility layer before 3 concrete uses exist in the codebase.
- A new dependency needs a reason in the PR or Work Log: why existing code cannot solve the problem.

## 6. Explainability & Traceability

Big decisions MUST be traceable ("Why was this done?"): in the plan, the spec or an ADR.

## 7. Scope Discipline

ONLY solve the requested issue; a gap in your own bug fix belongs to it. A larger issue: recommend a "Follow-up Issue".

## 8. Agent Operating Mode

- **Standing instructions are not gate answers**: "keep going", "finish this wave" or permission to merge cover execution inside decided scope. They do not answer a decision the governance reserves for the owner — freezing or unfreezing a spec, amending an accepted ADR or a frozen AC, a force push, an owner-decision backlog row. Ask that question explicitly, keep the work a draft until it is answered, and record where it was answered (chat date, PR), not an approval sentence.

### 8.1 Bug Fix Protocol

BEFORE any fix MUST stand an **MFR (Minimal Reproducible Failure)**: ≤3 steps, expected vs. actual. **2-Strike ESC**: the SAME issue fails after 2 patches: **STOP** patching, show code blocks, call relationships and behavior diffs, record each as `Patch Attempt [N]: <result>` and DEFER to the user. Each step: `.agent/when/bug.md`.

### 8.2 External Tool Delegation Protocol

Work goes to an external CLI tool (`ask-openrouter`, `codex`, `claude`): `.agent/when/external-tool.md` first.

## 9. Intent Safety Rules

### 9.1 Acknowledgments

Inputs such as "OK", "Sure", "Got it", "好", "收到", "沒問題":

- The last message asked one thing or proposed one step → it is accepted; do exactly that.
- Several options are open → ask which one.
- Nothing is pending → confirm receipt; no state transition or execution. A closing "Next: `/ship`" line is information, not a proposal.

An acknowledgment MUST NOT cover more than the message it answers. For a destructive command, that message must have stated the blast radius and rollback plan.

### 9.2 Vague Inputs (Must Clarify)

"Fix it", "make it better", "弄一下", "處理一下" without a clear action or direction, and nothing in the conversation or the repository says which: MUST ask one clarification question. NEVER guess intent.

### 9.3 Search Policy (Lexical-first)

ALWAYS use lexical search first (ripgrep, path lookup, directory listing), semantic search ONLY after lexical search yields no results; still unresolved: ask a targeted question.

### 9.4 Namespace Isolation (Downstream Safety)

Files listed in `.agentcortex-manifest` are ours; everything else, also inside `.agent/`, belongs to the project. A user's command with the same name as ours wins. Unclear which one is meant, or a user workflow runs: `routing.md §Name Clash`.

## 10. vNext Governance & Classification

`bootstrap.md` §0 and §1 step 5 classify; in doubt `.agent/when/class-in-doubt.md` (§10.1 Escalation Rules, §10.2 Gate Type & Evidence Standards, §10.3 Tiny-Fix Fast-Path, §10.4 Quick-Win Fast-Path).

### 10.5 Ship References Hard Gate

`feature` / `architecture-change`: `/ship` MUST name at least one document, one code file and the log. Any missing: reject shipping and list it.

### 10.6 Completion Guard (Anti-Silent-Exit)

A `feature` or `architecture-change` nears completion (all planned steps done, or the user says "done", "完成了"): name `/ship` as the next step; `/handoff` when unfinished work goes to someone else.

## 11. Multi-Person Collaboration Rules

`workflow-rules.md` §Multi-Person / Multi-Session Collaboration.

### 11.1 Ship Guard (SSoT Merge Protection)

Somebody else changed `current_state.md` since the task started: MUST warn, ask, and then merge additively, NOT overwrite (`ship.md`).

## 12. Data & Code Integrity Protection

For `feature`, `architecture-change` and `hotfix`.

### 12.1 Read-Before-Write

Before you change a file, read the part you change and what depends on it: callers, tests, the same value elsewhere.

### 12.2 Test Gate (mandatory before commit)

- The project's linter/analyzer: **zero errors** (warnings are allowed but noted). Its test suite: **zero failures**. The commands belong in the project README.
- Red on either = no commit, no ship. The one exception is the WIP commit of `/handoff`, which says so in its message.
- The run is recorded under `## Test Gate Results` (`record_test_run.py`).

### 12.3 Migration Safety

A change to a database schema: `.agent/when/database.md` before the first line of it.

### 12.4 No Silent File Shadowing

A new file never overwrites an existing one: that path is taken → rename, merge, or replace with a reason.

### 12.5 Rollback Awareness

Every implementation task says how it is undone if it breaks production (`--rollback`): revert commit, flag, migration rollback steps. "Delete the file" is not sufficient.

## 13. Governance Change Norms (Deletion-First + ADD-Gate)

A change to the framework itself (`AGENTS.md`, `.agent/`, `.agents/`, `.agentcortex/` outside `context/`) or a new MUST/NEVER/gate: `.agent/when/framework-files.md` before the first edit.
