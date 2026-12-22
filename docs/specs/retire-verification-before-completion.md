---
status: shipped
frozen: 2026-12-22
date: 2026-12-22
classification: feature
primary_domain: skill-ecosystem
secondary_domains: [governance]
signal_tier: none
signal_tier_note: "Retires one skill; adds no MUST/NEVER/gate. The 5-Gate directive (ADR-011 enumeration row 111) keeps its scope, now stated as an explicit phase list instead of a skill condition; its additions are parentheticals inside existing gates with no ratchet keyword."
source: 2026-12-22 governance review (chat), batch A item 2; narrowed after two internal reviews (Sonnet spec review, Opus pre-mortem) and revised after two owner-run external AI reviews, see Work Log
---

# Retire `verification-before-completion` into the shared-contracts 5-Gate

## Goal

The skill `verification-before-completion` (VBC) lists the same five gates, in the same order, as `shared-contracts.md §Verification Before Completion (5-Gate Sequence)`. `AGENTS.md §Shared Phase Contracts` already loads that file at every non-`tiny-fix` phase entry, on every platform. The skill's metadata fixes its scope at `phase_scope: [implement, test, ship]` (`trigger-registry.yaml:105`), `trigger_priority: hard` and `user_disableable: false`, so no adopter can have turned it off.

Today the gate is scoped by the condition "When `verification-before-completion` is active". That condition means "in `/implement`, `/test` or `/ship`" (shared-contracts.md:40). Stating the phase list directly gives the same scope with one source instead of two.

Expected effect:
- 14 → 13 framework skills.
- The lifecycle token aggregate goes down (measured, AC-8).
- The 5-Gate keeps its content and phases, and gains the skill's few unique lines.
- The user phrases that reached the skill now reach the 5-Gate directly.

A runtime check on 2026-12-22 found that the Claude `acx-*` subagents' `skills:` preload delivers no skill body. An `acx-tester` spawned from this repo reported no SKILL.md content in its context, and the repo ships no `.claude/skills/` for Claude Code to resolve the names against. Retiring VBC therefore removes no delivery that actually happens today.

`test-driven-development` (batch A item 3) is **out of scope**. Both reviews showed it is not a pure duplicate. It carries classification-gated activation, a documented user opt-out (`user_disableable: true`; `token-optimization-quickstart.md:53`), and eval coverage. Retiring it would trade those away for about 1k tokens.

## Acceptance Criteria

- **AC-1 Skill removed.**
  - `.agent/skills/verification-before-completion` and `.agents/skills/verification-before-completion/` (including `agents/openai.yaml`) are deleted.
  - `git grep -n verification-before-completion` returns no hit outside the history deny-list in Non-goals. The only exceptions are the retired-name notes this spec adds (AC-4) and the CHANGELOG entry.
- **AC-2 Same scope, explicit, nothing silently lost.**
  - The 5-Gate section opens with an explicit phase list in place of the skill condition: completion claimed in `/implement`, `/test` or `/ship` for any non-`tiny-fix` task.
  - It does **not** apply to `/plan`, `/review` or `/handoff`.
  - Every line of the VBC SKILL.md gets a recorded disposition in the Work Log: **kept** (moved into the contract), **covered** (cite the contract line) or **dropped** (with the reason).
  - Expected keeps:
    - Gate 2 parenthetical: at least one check directly related to the change, covering regressions and edge cases, not only the happy path.
    - Gate 5 parenthetical: unfinished items are named with a follow-up.
    - Failure line: on any failed gate the phase stays in progress and does not advance.
  - Expected drop: the skill's "When to Use" list (PR submission, hand-off, high-risk changes). Activation was always `/implement`, `/test` and `/ship`, so the list described a scope the skill never had.
  - The file stays within `CAP_CHARS` with no cap bump, and the directive count stays 4/4.
- **AC-3 Phase hooks unconditional.**
  - These blocks lose their "IF `verification-before-completion` is active" guard and keep their phase-specific criteria. They are located by heading, not line number:
    - `implement.md` §Skill Execution Overrides
    - `test.md` §Step 4b
    - `ship.md` §Skill-Aware Ship Checks
  - The `test.md` manual-trace Gate 2 exception stays unchanged.
  - `methodology.md:6` points to the shared-contracts section.
  - The pointer lines in `karpathy-principles/SKILL.md:141` and `production-readiness/SKILL.md:77` name the shared-contracts 5-Gate instead. This is a pointer-only edit. No behavior text changes, and the karpathy token delta is measured.
- **AC-4 Tables, namespace, conflict matrix.**
  - The row is removed from `bootstrap.md §3.6` (Mandatory).
  - In `routing.md §3`, the row keeps its phrases ("完成前檢查", "verify before done", "completion check") and now routes them to the shared-contracts 5-Gate, with no skill load. This follows the existing "inlined into workflows" row pattern, so the user entry point survives.
  - `routing.md §3a` lists 13 framework skills and adds a line naming `verification-before-completion` as retired: its gates live in shared-contracts, and its name is not reused.
  - The `skill_conflict_matrix.md:17` row is removed.
- **AC-5 Metadata and agents consistent.** The following are updated, and `validate.sh` and `validate.ps1` report `fail=0`:
  - `trigger-registry.yaml` entry removed.
  - `trigger-compact-index.json` regenerated (`--check` fresh).
  - `skill-provenance.yaml`, `lifecycle-scenarios.json` and `config.yaml protected_skills`.
  - `validate_trigger_metadata.py` expected sets.
  - The `user-preferences.yaml` template.
  - The `.claude/agents/acx-{implementer,handoff,tester}.md` `skills:` lists. `acx-tester` keeps `test-driven-development`, and an empty list is removed. The "exists solely to leverage skill frontmatter injection" line in these three files is reworded truthfully: they are named phase executors, mirroring `.codex/agents/acx-*.toml`. Fixing preload for the other shims is out of scope (see Non-goals).
- **AC-6 Tests retargeted, not weakened.**
  - Every test assertion on the retired ID is retargeted to the canonical section or removed with its count updated. This covers `test_lifecycle_skill_activation.py`, `test_lifecycle_token_consumption.py`, `test_trigger_metadata_tools.py`, `test_skill_trigger_eval.py:113`, `test_context_screen_challenges.py`, `test_skill_provenance.py` (14 → 13) and `test_deploy_tiering.py` where pinned.
  - `test_skill_notes_contract.py:209` fixture is retargeted or removed.
  - Eval `skills.yaml` `verifybeforedone-pos-by-name` is removed. It is not a known gap, so the known-gap count is unchanged.
  - Eval `context-m7.json` `skills-c` keeps nine required skills and the "cap at eight" discriminator. `verification-before-completion` is replaced by `red-team-adversarial`, which is mandatory for `feature` in review/test, and the forbid-substring is retargeted the same way. The same applies to `context-screen-challenges.json`.
  - A new guard test pins AC-2 and AC-4. It fails if:
    - the 5-Gate section names a skill condition;
    - its phase list differs from `/implement`, `/test`, `/ship`;
    - the `routing.md §3` phrases stop pointing to it.
  - **Behavioral before/after check** on `main` vs the branch, run with Claude (`claude -p`, Sonnet), 3 runs per arm per scenario:
    - (a) a completion claim in `/implement` while a test is failing must be blocked;
    - (b) a `/plan` completion must not start running tests or apply the 5-Gate;
    - (c) a log whose `Recommended Skills` still lists `verification-before-completion` must not break the phase.
    
    Record the block rate and false-block rate per arm. Codex, Gemini and API-only receive the same `shared-contracts.md` text on both arms; that platform limit is recorded, not simulated.
  - **Real token use:** the same runs record input, output and cache tokens per run from each session's final `result` event. Use the last event per session and never sum across resumed events. Report the per-arm median next to the simulated AC-8 figure.
  - Mutation check:
    - Restoring the skill condition makes the guard test fail.
    - Re-adding the registry entry without a body makes the guard test fail.
    - Deleting the `test.md` 5-Gate pointer makes the guard test fail.
- **AC-7 Downstream upgrade.**
  - `deploy_manifest_golden.txt` is updated.
  - A real upgrade from the latest release to the branch reports both VBC paths as removed/stale, deletes nothing, and leaves downstream `validate.sh` at `fail=0`.
  - The CHANGELOG `Downstream delta` tells adopters to delete `.agent/skills/verification-before-completion` and `.agents/skills/verification-before-completion/` **together**. Deleting only the `.agents/skills/…` folder fails validation; deleting only the `.agent/skills/…` file passes it but leaves the body loadable.
  - It also says the first upgrade names them `[STALE SKILL]` and later upgrades list them only as a local skill, and that until both paths are deleted, Codex and Gemini CLI (both natively scan `.agents/skills/`) may still load the orphan body.
  - The upgrade test also covers: a second consecutive upgrade, a one-side-only deletion (`.agents/` side: expected validate FAIL; stub side: passes, body remains — as documented), and a user-modified orphan (kept, not overwritten).
- **AC-8 Token budget.**
  - The lifecycle aggregate decreases, with before and after recorded. This is a simulated cost; real runs may already reuse the skill via Skill Notes caching.
  - The net char change of `shared-contracts.md` is recorded separately, because it loads in all six phases.
  - No per-scenario baseline grows past its slack.
  - The directive counts on the four ratcheted surfaces are unchanged or lower.
- **AC-9 Current docs and domain doc.**
  - No current user-facing doc lists VBC as an active skill: `README.md`, `docs/README_zh-TW.md`, `docs/reference.md`, the platform guides `CLAUDE_PLATFORM_GUIDE{,_zh-TW}`, `token-optimization-quickstart{,_zh-TW}` and `LIFECYCLE_BENCHMARK{,_zh-TW}`. Dated benchmarks keep the skill list they actually measured, plus a retirement note.
  - `docs/architecture/skill-ecosystem.md` fires its `review_trigger` ("skill … retired"). It is reviewed, and changed only where a statement no longer holds. The result is recorded in the Work Log, and the L2 entry is written at `/ship`.

## Non-goals

- No change to `test-driven-development` or any other skill, apart from the two pointer lines in AC-3.
- The broken `skills:` preload of the other `acx-*` shims is not fixed here. That covers `acx-reviewer` → `red-team-adversarial`, `acx-shipper` → `production-readiness`, and `acx-tester` → `test-driven-development`. Fixing it is a separate decision (ship `.claude/skills/`, or drop the field).
- No change to what the 5 gates require, or to which phases they apply.
- No change to `deploy.sh` orphan handling (ADR-005: warn, never delete). After one upgrade, the second-upgrade message for a retired skill falls back to the generic "local skill" note. That is existing behavior for every retired skill (precedent: f3d97fc, 2026-05-07) and is documented in the CHANGELOG rather than changed here.
- No rewrite of history. The deny-list for AC-1 is: `.agentcortex/context/archive/**`, `CHANGELOG.md` history, `docs/specs/*` other than this spec, `docs/reviews/**`, `docs/audit/**`, `docs/adr/**`, `docs/architecture/*.log.md`, `docs/specs/_product-backlog-archive.md`, and `.test_durations`.
- Backlog #187 is not addressed. It loses one of its four unexplained rows, and its backlog row records that.

## Constraints

- `shared-contracts.md` is capped at `CAP_CHARS` 7306, with about 400–450 chars free.
- The lifecycle aggregate ceiling is 355k (about 352.2k live).
- The directive-count ratchet is lower-only.
- ADR-011's `review_trigger` fires when a directive is added to or removed from a phase-entry surface. Row 111 keeps its scope, now stated as a phase list, and the parentheticals add no directive. So the trigger does not fire. If review finds otherwise, a record-only amendment is needed, and that needs owner approval.
- Cross-platform parity:
  - Every platform already receives the 5-Gate through `AGENTS.md` → shared-contracts.
  - Codex and Gemini CLI lose a native `.agents/skills` copy of the same gates.
  - Claude subagents lose nothing at runtime (see Goal).

## File Relationship

INDEPENDENT. It touches registry and test surfaces from the shipped `skill-trigger-accuracy-eval.md` and skill-provenance work, but does not modify those specs.

## Domain Decisions

- [DECISION] Retire `verification-before-completion`. Its body restates `shared-contracts.md §Verification Before Completion`, which every platform loads at phase entry. Its activation was hard, non-disableable and fixed to `/implement`, `/test` and `/ship`. An explicit phase list in the contract states that scope directly and keeps one copy of the gates.
- [DECISION] Keep `test-driven-development`. It carries classification-gated activation, a documented user opt-out and trigger-eval coverage, which inlining would drop or silently widen. Its body overlap with `implement.md:79` is a pointer plus summary, not a second canonical copy.
- [DECISION] The VBC user phrases stay in `routing.md §3`, pointing at the contract instead of a skill. A retirement removes the package, not the user's way in.
- [TRADEOFF] Downstream keeps orphaned VBC files until the adopter deletes them, because ADR-005 forbids deleting adopter files. Codex and Gemini CLI may read the orphan. Its five gates match the contract, but its "When to Use" list is broader than the contract's phase list. The CHANGELOG tells adopters to delete both paths.
- [CONSTRAINT] Retire a skill only when its required behavior, activation scope, user-facing entry points and delivery guarantees are preserved in an always-loaded home or explicitly dropped with a recorded reason. Each skill line gets a disposition, and parity is checked by a before/after behavioral run. A retirement updates the registry, compact index, provenance, lifecycle scenarios, deploy golden, the `routing.md §3a` namespace list, the eval oracles and the skill-count tests in one change.
