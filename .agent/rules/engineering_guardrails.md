# Engineering Guardrails (Constitution)

## Scope

Global (applies to all projects using template).

## Reading Mode

- **Full Mode** (default for `feature`, `architecture-change`, `hotfix`): Read core sections first, then load conditional sections per the Heading-Scoped Read rules below.
- **Quick Mode** (for `quick-win`): Do NOT read this file (sole exemption: §13, per `bootstrap.md` §0). Essential quick-win rules (Confidence Gate, Bug Fix Protocol, Doc Integrity) are embedded in `bootstrap.md` §1 Classification Tiers. If the task escalates beyond quick-win, switch to Full Mode.
- **Lite Mode** (for `tiny-fix` ONLY): Do NOT read this file. `AGENTS.md` §Core Directives provides sufficient governance for tiny-fix tasks (scope discipline, evidence requirement; its limits: §vNext State Model, Init Read). If the task escalates beyond tiny-fix, switch to Quick or Full Mode and read this file at that point.

### Heading-Scoped Read (Full Mode Optimization)

When in Full Mode, the following sections are **always required** (core):
- §1 Core Philosophy
- §2 Change Safety Principles
- §4 Design Before Implementation (including §4.1 Confidence Gate, §4.2 Spec Freezing, §4.4 Design-First Rule)
- §7 Scope Discipline
- §8 Agent Operating Mode (§8.1 Bug Fix Protocol only)
- §10 vNext Governance & Classification

The following sections are **conditional** (load only when triggered):
- §3 Data & Time Integrity → only when task involves temporal/numerical data processing
- §5 Testing & Verification → load at `/implement` entry and `/test` entry (not at `/bootstrap` or `/plan`)
- §6 Explainability & Traceability → only when task is `feature` or `architecture-change`
- §8.2 External Tool Delegation → only when external tools are invoked
- §9 Intent Safety Rules → already internalized by AI at session start; re-read only on ambiguity (per `workflow-rules.md §Read-Once Discipline`)
- §11 Multi-Person Collaboration → only when Work Log lock conflict detected or multi-person scenario
- §12 Data & Code Integrity Protection → load at `/implement` entry (not at `/bootstrap` or `/plan`)
- §13 Governance Change Norms → only when the change modifies `AGENTS.md`, `.agent/rules/*`, `.agent/workflows/*`, `.agent/config.yaml`, or adds a new imperative rule or gate

### Loaded-Sections Receipt (Agent-Facing Signal)

When `/bootstrap` reads this file in Full Mode, it MUST echo a one-line receipt in the Work Log `## Session Info` naming the sections actually loaded. Format:
`Guardrails loaded: §1, §2, §4, §7, §8.1, §10 (core)` — plus any conditional sections triggered, e.g. `+ §5 (testing), §12 (implement).`

This serves two purposes: (a) subsequent phases can trust that cited sections are in context without re-reading, and (b) the receipt is auditable — if a phase cites §6 but the receipt does not list it, either the receipt is stale (re-read per AGENTS.md Safety Valve + log to Drift Log) or the citation is fabricated.

## Role

Non-negotiable principles for agent-driven development.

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

**Narrative vs structured receipt**: "Silent above 90%" means no free-text narrative or chat prose. It does NOT mean silent in structured phase outputs — `/plan`, `/implement`, and `/ship` compact blocks MUST always include a `Confidence:` field (e.g., `Confidence: 95% — high`) so the gate is auditable in the Work Log. This keeps chat output terse while making the gate traceable.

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

`/plan` owns discovery: existing code patterns, doc lookup, and spec alignment are resolved during planning via Target Files, External References Gate, and AC Coverage. If discovery proves insufficient at implement time, redirect to `/research` — do not add ad-hoc checks.

### 4.4 Design-First Rule (UI Changes)

> **Principle**: All UI changes MUST follow the **Design → Export → 1:1 Translate → Verify** pipeline.

**Scope**: Any task that modifies user-visible interface elements (screens, components, layouts, styling, animations, navigation flows). Backend-only, CLI, and infrastructure changes are EXEMPT.

**Scope Exemption (Directory-Based)**: This rule applies **only** to production code directories (e.g., `src/`, `app/`, `lib/`, `packages/`). Files in `tools/`, `scripts/`, `scratch/`, `tests/`, `__tests__/`, `*.test.*`, `*.spec.*`, and `.agentcortex/` are **automatically exempt**.

**Design Source of Truth (DSoT)**: The canonical visual specification for UI work. Default tool: **Stitch**. Alternative tools (Figma, Pencil, etc.) are equally valid — and with no design tool, a committed Markdown/ASCII wireframe file (e.g. `docs/design/<screen>.md`, describing layout + component structure + states) is an equally valid artifact. The requirement is a linkable, inspectable artifact (a URL **or a file path**), not a specific tool.

**Pipeline**:
1. **Design**: Create or update the visual specification in the DSoT tool. MUST produce a linkable artifact (URL or file path).
2. **Export**: Extract implementation-ready specs (tokens, spacing, typography, component structure) from the DSoT.
3. **1:1 Translate**: Implementation MUST faithfully reproduce the DSoT spec. Intentional deviations require explicit approval recorded in the Work Log with rationale.
4. **Verify**: `/review` MUST compare implementation against DSoT. Severity: `review.md §Design Compliance Check`.

**Enforcement**:
- `/plan` → Design Gate: plan MUST include a DSoT link for UI tasks. No link = plan incomplete.
- `/implement` → Design Approval Check: UI rendering code blocked until DSoT design is confirmed. No design = no UI code.
- `/review` → Design Compliance Check: 1:1 fidelity audit against DSoT.

**No design artifact = No UI Implementation**: If a UI task lacks *any* design artifact, it MUST NOT proceed past `/plan`. Agent MUST stop: "⚠️ This task modifies UI but has no design link. Provide one first — a DSoT-tool URL **or** a committed Markdown/ASCII wireframe file (`docs/design/<screen>.md`)."

## 5. Testing & Verification

- Logic Change -> Add Test.
- Interface Change -> Verify Compatibility.
- **Sanity Check**: Is output bounding safe? Side-effects?
- **Doc-First Pillar**: Architecture/Core logic changes MUST precede with Spec/ADR in `docs/`.
- **Naming/Locations**:
  - ADRs: `docs/adr/ADR-[ID]-[kebab-case].md`
  - Specs: `docs/specs/[feature-name].md`
  - Guides: `docs/guides/[topic].md`
  - Agent Work Logs: `.agentcortex/context/work/`
- **Write Path Guard**: Agents MUST NOT write project specs to `.agentcortex/specs/` or project ADRs to `.agentcortex/adr/`. These paths are a reserved framework namespace (no content ships there today; the framework may populate them in future template updates). All project artifacts MUST go to `docs/specs/` and `docs/adr/`.
  - Private Context: `.agentcortex/context/private/` (local-only, gitignored)
    - USE FOR: personal dev environment configs, private remote URLs, internal credentials references, team-specific workflows not intended for public repos.
    - DO NOT USE FOR: project architecture docs, contribution guides, public development standards.
    - WHEN UNCERTAIN: Agent MUST present options to user in `/plan` phase. Autonomous path decisions on ambiguous content are PROHIBITED.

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

**Rationale**: If an error is caught but logged only via a debug-only API, the catch block is functionally silent in production. Users experience failures while the team remains blind. This is the #1 cause of "beta testing is completely blind" incidents.

**Gate check**: Review MUST verify each `catch` block uses the project's production logger. If the project has no production logging strategy defined, flag at `/review`: *"No production-observable error sink identified — resolve before ship."*

**Scope**: This rule applies to application/service code (e.g., `src/`, `app/`, `lib/`, `packages/`). **Files in `tools/`, `scripts/`, `scratch/`, and test directories are automatically exempt.**

### 5.2b Evidence Truncation Rule

To prevent Work Log bloat and premature context compaction, agents MUST NOT paste raw terminal output verbatim into Work Logs.

- **Test pass**: Paste only the final summary line (max 3 lines).
- **Test fail**: Paste only the failing test name, assertion error, and relevant source line (max 10 lines per failure). Strip all passing test output.
- **Build/lint output**: Paste only error-level output. Strip warnings and informational messages unless they are the subject of the task.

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

- Big decisions MUST be traceable ("Why was this done?").
- Intermediate results and Decision Traces prioritized.

## 7. Scope Discipline

> See also: `AGENTS.md` §Core Directives ("UNAUTHORIZED REFACTORING STRICTLY PROHIBITED").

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

External CLI tools (e.g., `ask-openrouter`, `codex`, `claude`) are **OPTIONAL accelerators**; projects MAY operate without any.

**Pre/Post-Flight (mandatory, canonical order)**:

- **Pre-Flight** (in order — fail fast):
  1. **Cost-Tier** (memory-only): low-cost → auto-execute; high-cost → confirm with user first.
  2. Record `Requested Executor: <tool>` in the Work Log **before** probing availability, then **Baseline Capture** the worktree (`git status --porcelain` + `git diff`) so scope reverts can tell executor edits from files already **dirty at baseline**.
  3. **Availability (silent)**: health-check the tool; if unavailable, silently fall back for *implicit* acceleration (no install prompt; cache per session), but an *explicit* executor request MUST **disclose** the fallback (final handoff at latest). Record `Actual Executor: <tool | native>` (+ reason when it differs from Requested).
- **Post-Flight**: read output, verify scope, update Work Log, Gate Check per §10.2. On **abnormal exit** (timeout / nonzero / kill): STOP retries, wait for termination, re-derive state from the baseline diff, record partial state, reconcile explicitly before re-invoking. Never whole-file-revert (`git checkout -- <path>`) a path **dirty at baseline** — reverse only executor hunks or escalate.
- External tool output = **Junior Tool output** — AI MUST review before accepting.

## 9. Intent Safety Rules

Inside a workflow, user input in any form (natural language, keywords, or slash commands) triggers the same gates; which request needs a workflow: `AGENTS.md §Agentic OS Runtime v1`, item 1. AI determines the current phase and enforces prerequisites automatically. Slash commands are optional shortcuts, not required triggers.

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

When locating code, files, or definitions:

1. ALWAYS use lexical search first (ripgrep, path lookup, directory listing).
2. Semantic search is allowed ONLY after lexical search yields no results.
3. If still unresolved, ask a targeted question.

### 9.4 Namespace Isolation (Downstream Safety)

Agentic OS deploys workflows and skills into downstream projects. Those projects may have their own custom commands, skills, or automation — including inside `.agent/` directories. The Intent Router must respect boundaries:

1. **Framework-managed vs user-owned**: The distinction is NOT by directory. Files listed in `.agentcortex-manifest` are framework-managed. Everything else — even files inside `.agent/workflows/` or `.agent/skills/` — belongs to the project owner. Users are free to add their own workflows and skills alongside Agentic OS's.
2. **Collision resolution**: If a user-created command name collides with an Agentic OS workflow (e.g., both have a `/deploy`), the **user's command takes priority**. Agentic OS workflows are infrastructure; user commands are application-level.
3. **Natural language routing**: When AI receives natural language that could map to either an Agentic OS phase or a user-defined command, AI MUST check: "Is the user talking about the Agentic OS governance process, or about their project-specific action?" If ambiguous, ask.
4. **Governance still applies**: User-defined workflows and skills are not exempt from Agentic OS governance. Phase order, gates, and evidence requirements still apply — but the user's custom logic drives the implementation, not Agentic OS's.

## 10. vNext Governance & Classification

### 10.1 Escalation Rules

| Trigger Condition | Minimum Classification |
| --- | --- |
| < 3 files, no semantic change | `tiny-fix` |
| 1-2 modules, clear scope, no cross-module impact | `quick-win` |
| New for users with several rules of its own (limits, rights, states), even in one module | `feature` |
| Touches `exports` / public API / signature | `feature` |
| Touches >1 module import graph | `feature` |
| Adds new directories | `feature` |
| Alters data-flow / system boundaries | `architecture-change` |
| Alters default configs impacting users | `feature` |

### 10.2 Gate Type & Evidence Standards

| Category | Mandatory Gates | Min Evidence Required |
| --- | --- | --- |
| **tiny-fix** | classify → plan (inline) → execute | diff summary + 1-line verification |
| **quick-win** | bootstrap → check Spec Index (advisory, no gate receipt) → plan → implement → evidence → ship (review and test are optional when evidence is inline) | diff + before/after behavior observed in a run (command + result line), or the named reason no runner exercises it |
| **feature** | bootstrap → spec (advisory, no gate receipt) → plan → implement → review → test → ship | test output + verifiable demo steps |
| **architecture-change** | bootstrap → ADR (advisory, no gate receipt) → spec (advisory, no gate receipt) → plan → implement → review → test → ship | migration plan + rollback verification |
| **hotfix** | bootstrap → research (advisory, no gate receipt) → plan → implement → review → test → ship | root cause + fix verification + retro |

AI self-enforces the phase order above. Users may invoke phases via slash commands (as shortcuts) or natural language.

**Receipt vocabulary is the 7 gate phases** — bootstrap, plan, implement, review, test, handoff (outside the order, at any point), ship. Entries marked *(advisory, no gate receipt)* are evidenced by their artifact (a frozen spec, an ADR file, a Spec Index read), never by a `Gate:` line; writing one for them is rejected by the validator's progression check. The transition table also permits `implement → test` as a reverse-edge accommodation — review-before-test remains the order above, held by the stale-review check rather than by the edge list.

For non-`tiny-fix` Work Logs, the minimum runtime contract is:

- `## Task Description`
- `## Phase Sequence`
- `## Evidence`
- `## External References`
- `## Known Risk`
- `## Conflict Resolution`

If a section is not applicable, write `none` instead of omitting it. This keeps CI verification deterministic.

### 10.3 Tiny-Fix Fast-Path

- **Definition**: Modifies < 3 files WITHOUT semantic change (typo, docs, non-functional config).
- **Flow**: `classify → one-line scope → execute → inline evidence → done`.
- **Exclusion**: Bypasses full bootstrap, handoff, and Work Log overhead.
- **Governance File Exclusions** (always escalate to quick-win minimum, even if < 3 files):
  - Any file in `docs/specs/` or `docs/architecture/` — spec/Domain Doc changes are always semantic by governance definition
  - `docs/specs/_product-backlog.md` — route to `/spec-intake` instead of tiny-fix
  - Any file with `status: frozen` frontmatter — frozen files require unfreeze approval (§4.2)
  - `AGENTS.md`, `.agent/rules/*.md`, `.agent/config.yaml` — framework governance files affect all agents globally
  - `CLAUDE.md`, `GEMINI.md` — platform adapter entry files; they `@import AGENTS.md` and carry governance dispatch, so adapter edits are governance-semantic and must escalate
  - `.agentcortex/templates/*` — template changes propagate to all downstream projects via `deploy.sh`
  - `.agentcortex/bin/validate.*` — validator changes are governance-critical (affect CI gate verdicts)

### 10.4 Quick-Win Fast-Path

- **Definition**: Clear, contained change to 1-2 modules with a well-defined outcome. Semantic change IS present, but cross-module impact is LOW.
- **Flow**: `classify → check Spec Index for existing coverage → plan (brief) → execute → update existing Spec if found → inline evidence → done`.
- **Exclusion**: No formal Spec required. Work Log MUST be created (lightweight — needed for skill loading and evidence tracking).
- **Doc Integrity (MANDATORY)**: While No *new* Spec is required, if an **existing** Spec already covers the target area, the AI MUST update that Spec to prevent "Documentation Decay." A `shipped` Spec is changed in place (§4.2). If the change is too complex for a stealth update, use the "Spec Seed" mechanism in `/retro` to flag it for formalization.
- **Examples**: Changing an API response format, adding a config flag, fixing a single-module bug with known root cause.
- **Security Escalation**: If a quick-win task touches auth/security **logic** (password hashing, token generation/validation, session management, access control enforcement, role/permission checks), it MUST be escalated to at least `hotfix` classification to activate review and test phases. Auth-adjacent quick-wins are not safe to ship without review. **Scope clarification**: This applies to files that *implement* auth logic (e.g., `auth_service.ts`, `token_provider.dart`, `session_manager.rb`) — NOT to UI components that merely render auth-related screens (e.g., a login button in a React component that dispatches to an auth service). The trigger is auth credential/token handling in the implementation layer, not the presence of the word "login" in a UI file.
- **Supply-Chain / Provenance Escalation**: If a quick-win task touches installer/updater/bootstrap source selection or source provenance logic (`source_repo`, `--source`, cache origin verification, manifest integrity, remote fetch/download/clone/pull/checkout, or executing framework code from a resolved source), it MUST be escalated to at least `hotfix` classification to activate review and test phases. These changes cross a downstream trust boundary even when the patch is only 1-2 files. **Scope clarification**: This applies to implementation logic that selects, verifies, fetches, or executes an external/framework source; docs that merely mention deploy commands do not trigger this escalation.
- **Root-Cause Escalation**: If a quick-win task addresses a crash, data loss, or behavioral regression (not just a new feature), the Work Log MUST include a 1-line root-cause statement explaining why the bug occurred. Missing root-cause for regression-class bugs = review warning. Format: `Root Cause: <1-line explanation>` in Work Log `## Known Risk`.

### 10.5 Ship References Hard Gate

> See also: `workflow-rules.md` §Delivery Gates.

- For `feature` / `architecture-change`, the ship phase MUST verify the references in single-line format: `ship:[doc=<path>][code=<path>][log=<path>]`
- If any field is missing, AI MUST reject shipping and list the missing field(s).

### 10.6 Completion Guard (Anti-Silent-Exit)

When AI detects a task is nearing completion (e.g., user says "done", "完成了", "差不多了", or AI has finished all planned steps), AI MUST self-check BEFORE responding:

1. Is the task classified as `quick-win` or higher?
2. Has the retro phase been executed? (Check: does `## Lessons` hold more than `none`?)

**For `feature` / `architecture-change`**: name `/ship` as the next step; `/handoff` when unfinished work goes to someone else.

**All of these tiers**: suggest `/retro` in one closing line only when the task produced a repeatable lesson. Do not ask and wait.

**For `tiny-fix`**: Skip entirely.

## 11. Multi-Person Collaboration Rules

> Canonical rules are in `workflow-rules.md` §Multi-Person / Multi-Session Collaboration and §Context-Bound Confirmation. This section adds implementation details.

- **Work Log Naming**: `.agentcortex/context/work/<worklog-key>.md` for single-person, `.agentcortex/context/work/<owner>-<worklog-key>.md` for multi-person.
- Missing active Work Logs are recoverable during bootstrap/plan/handoff: resolve `<worklog-key>`, create or recover the active log.

### 11.1 Ship Guard (SSoT Merge Protection)

Before `/ship` writes to `current_state.md`:

1. AI MUST check if `current_state.md` has been modified since the task started (compare timestamps or last-known content hash).
2. If modified by another person/session: AI MUST warn and require confirmation before merge.
3. If proceeding, AI MUST perform an **additive merge** (append new entries without removing existing ones), NOT a full overwrite.

## 12. Data & Code Integrity Protection

**Applies to**: all feature, architecture-change, and hotfix tasks. Not required for tiny-fix.

### 12.1 Read-Before-Write
Any task that modifies an existing file MUST:
1. Read the full file first.
2. Record in the Work Log what was found: file purpose, key exports, and any sections that will change.
Skipping this step is a gate violation — the task cannot proceed to Implement.

### 12.2 Test Gate (mandatory before commit)
- The project's linter/analyzer MUST produce **zero errors** (warnings are allowed but must be noted).
- The project's test suite MUST pass with **zero failures**.
- Red on either = no commit, no ship. No exceptions.
- Evidence MUST be recorded in the Work Log under "Test Gate Results", truncated per §5.2b.
- *(Project-specific test commands should be defined in `/app-init` or project README.)*

### 12.3 Migration Safety
Schema changes to database tables require ALL of the following:
1. Read all existing migration files before writing a new one.
2. Determine migration strategy from project ADR or conventions (forward-only vs. reversible).
3. Record in the Work Log: **"Will this migration destroy existing user data? YES/NO + reasoning"**
4. Add an explicit test that verifies existing data survives the migration.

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

**Applies to**: changes that modify `AGENTS.md`, `.agent/rules/*`, `.agent/workflows/*`, `.agent/config.yaml`, or add any MUST/NEVER/gate. Conditional read — skip for all other work.

- **Deletion-First Norm**: a change to an always-loaded instruction surface (`AGENTS.md`, `.agent/rules/*.md`, `.agent/workflows/shared-contracts.md`) MUST cite a deletion/trim in the same change, OR record a 1-line net-add justification in the Work Log. Every line on these surfaces costs tokens in every future session.
- **ADD-Gate**: a NEW rule (MUST/NEVER/gate) anywhere under `.agent/**` requires a declared signal tier — pick the STRONGEST feasible:
  - **T1 machine-enforced**: a validator/test/hook exists or is added in the same change.
  - **T2 eval-backed**: a guarding case is added to `.agentcortex/eval/governance.yaml` (the eval coverage WARN then tracks it). Available only for rules inside the eval harness's governance files; workflow gates use T1.
  - **T3 named human observer**: name the consumer + record a 1-line unmeasurable-rationale.
- External citations (standards, research) are supporting metadata on any tier — never a tier by themselves. No feasible tier → do NOT add the rule; prefer deletion.
- Governance-rule-introducing specs declare `signal_tier:` in frontmatter (`none` when the spec adds no new rule) — an advisory validator WARN checks presence.
- Per ADR-011, grandfathering has ENDED for the five phase-entry surfaces (AGENTS.md, workflow-rules.md, engineering_guardrails.md, security_guardrails.md, shared-contracts.md): each directive there carries an explicit tier in the ADR-011 enumeration, and growth is capped by a ratchet test. Elsewhere, rules stay grandfathered — retrofit opportunistically.
