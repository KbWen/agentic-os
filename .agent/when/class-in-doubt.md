# Which Class Is It?

**Open when** the class of a task is not clear from `bootstrap.md` §0 and §1 step 5, or the evidence a class needs.

## 10.1 Escalation Rules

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

## 10.2 Gate Type & Evidence Standards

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

## 10.3 Tiny-Fix Fast-Path

- **Definition**: Modifies < 3 files WITHOUT semantic change (typo, docs, non-functional config).
- **Flow**: `classify → one-line scope → execute → inline evidence → done`.
- **Exclusion**: Bypasses full bootstrap, handoff, and Work Log overhead.
- **Governance File Exclusions** (always escalate to quick-win minimum, even if < 3 files):
  - Any file in `docs/specs/` or `docs/architecture/` — spec/Domain Doc changes are always semantic by governance definition
  - `docs/specs/_product-backlog.md` — route to `/spec-intake` instead of tiny-fix
  - Any file with `status: frozen` frontmatter — frozen files require unfreeze approval (§4.2)
  - `AGENTS.md`, `.agent/rules/*.md`, `.agent/when/*.md`, `.agent/config.yaml` — framework governance files affect all agents globally
  - `CLAUDE.md`, `GEMINI.md` — platform adapter entry files; they `@import AGENTS.md` and carry governance dispatch, so adapter edits are governance-semantic and must escalate
  - `.agentcortex/templates/*` — template changes propagate to all downstream projects via `deploy.sh`
  - `.agentcortex/bin/validate.*` — validator changes are governance-critical (affect CI gate verdicts)

## 10.4 Quick-Win Fast-Path

- **Definition**: Clear, contained change to 1-2 modules with a well-defined outcome. Semantic change IS present, but cross-module impact is LOW.
- **Flow**: `classify → check Spec Index for existing coverage → plan (brief) → execute → update existing Spec if found → inline evidence → done`.
- **Exclusion**: No formal Spec required. Work Log MUST be created (lightweight — needed for skill loading and evidence tracking).
- **Doc Integrity (MANDATORY)**: While No *new* Spec is required, if an **existing** Spec already covers the target area, the AI MUST update that Spec to prevent "Documentation Decay." A `shipped` Spec is changed in place (§4.2). If the change is too complex for a stealth update, use the "Spec Seed" mechanism in `/retro` to flag it for formalization.
- **Examples**: Changing an API response format, adding a config flag, fixing a single-module bug with known root cause.
- **Security Escalation**: If a quick-win task touches auth/security **logic** (password hashing, token generation/validation, session management, access control enforcement, role/permission checks), it MUST be escalated to at least `hotfix` classification to activate review and test phases. Auth-adjacent quick-wins are not safe to ship without review. **Scope clarification**: This applies to files that *implement* auth logic (e.g., `auth_service.ts`, `token_provider.dart`, `session_manager.rb`) — NOT to UI components that merely render auth-related screens (e.g., a login button in a React component that dispatches to an auth service). The trigger is auth credential/token handling in the implementation layer, not the presence of the word "login" in a UI file.
- **Supply-Chain / Provenance Escalation**: If a quick-win task touches installer/updater/bootstrap source selection or source provenance logic (`source_repo`, `--source`, cache origin verification, manifest integrity, remote fetch/download/clone/pull/checkout, or executing framework code from a resolved source), it MUST be escalated to at least `hotfix` classification to activate review and test phases. These changes cross a downstream trust boundary even when the patch is only 1-2 files. **Scope clarification**: This applies to implementation logic that selects, verifies, fetches, or executes an external/framework source; docs that merely mention deploy commands do not trigger this escalation.
- **Root-Cause Escalation**: If a quick-win task addresses a crash, data loss, or behavioral regression (not just a new feature), the Work Log MUST include a 1-line root-cause statement explaining why the bug occurred. Missing root-cause for regression-class bugs = review warning. Format: `Root Cause: <1-line explanation>` in Work Log `## Known Risk`.
