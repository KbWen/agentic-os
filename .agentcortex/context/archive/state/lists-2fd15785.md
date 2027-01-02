# Lists from the State File

> Word for word from `.agentcortex/context/current_state.md`. They are no longer kept there: the specs, the ADRs and the archive
> index say the same (`python .agentcortex/tools/project_lists.py`). In a code block, because the links in
> them were written for the folder above.

~~~~text
- **ADR Index**:
  - docs/adr/ADR-001-governance-friction-tuning.md — ADR-001: Governance Friction Tuning, accepted 2026-04-23 (amended 2026-07-16: `design_tool` capability-seam escape rejected — D2 reaffirmed, do NOT retry; amended 2026-11-07: Decision 3 reuses loaded context, no re-read for caching — owner decision in chat)
  - docs/adr/ADR-002-guarded-governance-writes.md — ADR-002: Guarded Governance Writes (lock unification + CI lint + lifecycle frontmatter), accepted 2026-04-25
  - docs/adr/ADR-003-hash-chained-audit-log.md — ADR-003: Hash-Chained Tamper-Evident Audit Log (INDEX.jsonl), accepted 2026-04-25 (amended 2026-05-29: tail-truncation witness + migrate fail-closed)
  - docs/adr/ADR-004-override-layer-activation.md — ADR-004: Override Layer Activation (lazy per-fork/per-user governance override), accepted 2026-06-03 · applies_to: AGENTS.md, bootstrap.md, doc-governance.md, platform entries
  - docs/adr/ADR-005-downstream-file-preservation-tiering.md — ADR-005: Downstream File-Preservation Tiering (skills→sidecar, framework-authoritative→force-update, custom/* namespace), accepted 2026-06-03 (amended 2026-12-22: a sidecar means the framework changed the file since its last offer; amended 2026-10-05: core files are backed up to `.acx-local` before replacement, incl. first install; a first install stops on a failed backup or an existing `.acx-local`) · applies_to: deploy.sh, deploy.ps1, tests/deploy
  - docs/adr/ADR-006-validator-python-core-strangler.md — ADR-006: Validator Python-Core Strangler (new checks = Python tools behind run_python_check; justified-native escape hatch; bidirectional ratchet), accepted 2026-06-10 · applies_to: validate.sh, validate.ps1, tools/*.py
  - docs/adr/ADR-007-downstream-capability-declaration-seam.md — ADR-007: Downstream Capability Declaration Seam (present-only opt-in gate-capped downstream-capabilities.yaml: custom-skill registration + subagent_policy DECLARATION + advisory trackers; the same-owner lock short-circuit is DEFERRED, a Non-goal — recover_worklog_lock.py untouched), accepted 2026-06-14 · applies_to: bootstrap.md, config.yaml, routing.md
  - docs/adr/ADR-008-portable-safety-floor.md — ADR-008: Portable Safety Floor (fence AGENTS.md safety invariants + COMMITTED-generated AGENTS.safety.md nucleus + freshness check for non-shim harnesses + no-python shell/PS credential floor; NOT a deploy-time slice), accepted 2026-06-14 · applies_to: AGENTS.md, deploy.sh, deploy.ps1, pre-commit.guard-ssot.sample, scan_credentials.py
  - docs/adr/ADR-009-knowledge-source-consumption-seam.md — ADR-009: Knowledge-Source Consumption Seam (present-only opt-in `knowledge_sources:` in downstream-capabilities.yaml; manifest-preferred read-only consume ladder; KB content = DATA; Stage-1 minimal, Stage-2/backfill deferred, auto-backfill rejected), accepted 2026-06-20 (amended 2026-09-28: KB-declared section anchors via `digest.anchors` + digest `sha` check with page fallback, additive `schema_version` on JSON entrypoints, visible UNREADABLE / off-clean-main lines) · applies_to: bootstrap.md, config.yaml, validate_downstream_capabilities.py (amended 2026-11-13: the KB declares how it is read; framework keeps whether/when and the safety floor; caps are defaults a plan may lower, and raise only for feature/architecture-change — owner approved in chat)
  - docs/adr/ADR-010-frozen-spec-lifecycle.md — ADR-010: Frozen-Spec Lifecycle Fix (narrow validator skip to draft+frozen+cancelled; require-in-index only for shipped/living; preserve Write Isolation single-writer invariant; reconcile spec.md vs spec-intake.md; plan.md reads disk status), accepted 2026-06-22 (amended 2026-12-23: a commit without a Work Log adds the index line of its own spec or ADR) · applies_to: validate.sh, validate.ps1, spec.md, spec-intake.md, plan.md
  - docs/adr/ADR-011-phase-entry-directive-enforcement.md — ADR-011: Phase-Entry Surfaces Carry Only Enforcement-Backed Directives (end §13 grandfathering on the 4 phase-entry surfaces; NONE-tier resolves to delete-observability-only/merge/add-enforcement/keep-honest-unenforced; cap-at-today directive-count ratchet test = durable drift instrument; sentinel KEEP/KEEP), accepted 2026-07-19, amended 2026-12-22 (one stop list) · applies_to: AGENTS.md, engineering_guardrails.md, security_guardrails.md, shared-contracts.md, 2026-07-19-phase-entry-directive-enumeration.md
  - docs/adr/ADR-012-handoff-is-for-handing-over.md - ADR-012: A Handoff Is for Handing Over, [accepted 2026-12-23] · applies_to: AGENTS.md, state_machine.md, engineering_guardrails.md, handoff.md, ship.md, check_gate_progression.py
  - docs/adr/ADR-013-two-rule-files.md - ADR-013: `AGENTS.md` Holds What Every Conversation Needs, [accepted 2027-01-02] · applies_to: AGENTS.md, workflow-rules.md
  - docs/adr/ADR-014-condition-files.md - ADR-014: Rules with a Condition Have Files of Their Own, [accepted 2027-01-02] · applies_to: .agent/when/, .agent/workflows/
- **Spec Index** (shipped specs at `docs/specs/`; drafts/research tracked in `_product-backlog.md`):
  - docs/specs/kb-seam-accelerator-consumption.md - KB-Seam Accelerator Consumption, [Shipped 2026-06-23]
  - docs/specs/dev-flow-hardening.md - Development Flow Hardening, [Shipped 2026-06-30]
  - docs/specs/governance-self-audit-workflow.md - Governance Self-Audit Workflow, [Shipped 2026-07-02]
  - docs/specs/local-model-delegation.md - Local-Model Delegation Entry, [Shipped 2026-07-04]
  - docs/specs/decision-capture-hardening.md - Decision-Capture Hardening, [Shipped 2026-07-16]
  - docs/specs/directive-enforcement-audit.md - Phase-Entry Directive Enforcement Audit + Prune, [Shipped 2026-07-19]
  - docs/specs/deploy-enforcement-onboarding.md - Deploy-End Enforcement Onboarding, [Shipped 2026-07-21]
  - docs/specs/conflicting-directive-scan.md - Conflicting-Directive Scan + Resolution, [Shipped 2026-07-26]
  - docs/specs/skill-trigger-accuracy-eval.md - Skill Trigger-Accuracy Eval Suite, [Shipped 2026-09-01]
  - docs/specs/kb-seam-anchor-neutrality.md - KB-Seam Anchor Neutrality, [Shipped 2026-09-28]
  - docs/specs/brownfield-first-install-preservation.md - Brownfield First-Install Preservation, [Shipped 2026-10-05]
  - docs/specs/archive-name-collisions.md - Archive Name Collisions, [Shipped 2026-10-06]
  - docs/specs/kb-plain-entry.md - Declared KB on the plain-task entry, [Shipped 2026-10-20]
  - docs/specs/numeric-output-cap-evaluation.md - Numeric Output-Cap Evaluation, [Shipped 2026-11-07]
  - docs/specs/context-sensitive-instruction-evaluation.md - Context-Sensitive Instruction Evaluation, [Shipped 2026-11-07]
  - docs/specs/bootstrap-read-scope-optimization.md - Bootstrap Read-Scope Optimization, [Shipped 2026-11-07]
  - docs/specs/test-evidence-freshness.md - Test Evidence Freshness, [Shipped 2026-10-20] [Updated: 2027-01-02]
  - docs/specs/state-surface-cleanup.md - State-Surface Cleanup, [Shipped 2026-11-13]
  - docs/specs/ui-design-on-any-entry.md - UI Design on Any Entry, [Shipped 2026-11-13]
  - docs/specs/kb-seam-declared-reading.md - KB-Seam Declared Reading, [Shipped 2026-11-13]
  - docs/specs/guardrails-stack-neutral-wording.md - Guardrails Stack-Neutral Wording, [Shipped 2026-11-27]
  - docs/specs/instruction-quality-pass.md - Instruction Quality Pass, [Shipped 2026-12-13]
  - docs/specs/retire-verification-before-completion.md - Retire verification-before-completion, [Shipped 2026-12-22]
  - docs/specs/install-result-honesty.md - Install and Upgrade Results Say What Really Happened, [Shipped 2026-12-22]
  - docs/specs/remove-needless-stops.md - Ask Only When the Answer Matters, [Shipped 2026-12-22]
  - docs/specs/cheaper-task-start.md - Project Rules That Are Followed, and a Cheaper Task Start, [Shipped 2026-12-23]
  - docs/specs/spec-first.md - Documents First, One Place per Topic, [Shipped 2026-12-23]
  - docs/specs/slimmer-flow.md - A Slimmer Flow from Request to Ship (Part 1), [Shipped 2026-12-23]
  - docs/specs/lighter-entry-file.md - A Lighter Entry File, [Shipped 2027-01-02]
  - docs/specs/slimmer-flow-part-2.md - A Slimmer Flow, Part 2, [Frozen 2027-01-02, Step 1 of 3 shipped]
- **Canonical Commands**:
  - `/spec-intake`: Import external specs (from other LLMs, documents, or natural language). Handles large product specs via decomposition. Runs before `/bootstrap`.
  - `/bootstrap`: Task initialization & classification freeze.
  - `/plan`: Define target files, steps, risks, and rollback.
  - `/implement`: Execute implementation only when `IMPLEMENTABLE`.
  - `/review`: Check AC alignment & scope creep.
  - `/test`: Report test coverage via Test Skeleton.
  - `/handoff`: Hand unfinished work to another session or person, with a resumable state summary.
  - `/decide`: Record key decisions with reasoning to prevent cross-session re-derivation.
  - `/test-classify`: Auto-select test depth and evidence format based on task classification.
  - `/ship`: Consolidate evidence and update/archive state.
  - `/govern-audit`: Audit the governance system itself (report-only; verified findings + routed dispositions).
  - `ask-openrouter`: [OPTIONAL] External model delegation. See `.agent/workflows/ask-openrouter.md`.
  - `codex-cli`: [OPTIONAL] Codex CLI delegation. See `.agent/workflows/codex-cli.md`.
  - `ask-local`: [OPTIONAL] Local-model (OpenAI-compatible endpoint) delegation. See `.agent/workflows/ask-local.md`.
## Ship History

### Ship-claude-upbeat-mccarthy-oco6q4-v1.12.0-2027-01-02
- Shipped: **v1.12.0**: the full flow costs 16% less with Opus and 19% less with Sonnet; rules with a condition are in `.agent/when/`, no duty dropped.
- Ref: `.agentcortex/context/archive/claude-upbeat-mccarthy-oco6q4--2-20270102.md`; results in `docs/reviews/2027-01-02-read-less-trial.md`.

### Ship-claude-upbeat-mccarthy-oco6q4-2027-01-02
- Shipped: **v1.11.0**: every session starts about 3,200 tokens lighter; `AGENTS.md` holds what every conversation needs, a workflow reads the rest once from `.agent/rules/workflow-rules.md`. Released together with the work of PR 517.
- Ref: `.agentcortex/context/archive/claude-upbeat-mccarthy-oco6q4-20270102.md`; results in `docs/reviews/2027-01-02-lighter-entry-file-trial.md`.

### Ship-fix-handoff-ship-token-optimizations-2027-01-02
- Shipped: **v1.10.1**: a decision stated at `/handoff` is in the spec at once and survives a fresh clone; a `/ship` that stops halfway stays unfinished; `ship.md` is 11% shorter.
- Ref: PR 517, `.agentcortex/context/archive/fix-handoff-ship-token-optimizations-20270102.md`.

### Ship-claude-release-1-10-0-1798031000-2026-12-23
- Shipped: **v1.10.0**: `/ship` finishes a feature in one go and needs no `/handoff`, a second agent reviews big changes or on request, one tool checks the order of the steps in both validators, a declared knowledge base is opened for plain requests too, a request without a command needs `AGENTS.md` alone. Three pull requests, one per step.
- Ref: `.agentcortex/context/archive/claude-slimmer-flow-1798026000-20261223.md`, `claude-independent-review-1798029000-20261223.md`, `claude-release-1-10-0-1798031000-20261223.md`, `claude-plain-requests-light-1798040000-20261223.md`; results in `docs/reviews/2026-12-23-slimmer-flow-trial.md`.

### Ship-claude-release-v1.9.0-1798006000-2026-12-23
- Shipped: **v1.9.0**: plain requests write the spec first and finish, project rules and specs are followed, a bug fix is finished, `/bootstrap` runs to a checked result and reads less.
- Ref: `.agentcortex/context/archive/claude-release-v1.9.0-1798006000-20261223.md`.

### Ship-claude-cheaper-start-two-1798005000-2026-12-23
- Shipped: **`/bootstrap` no longer asks every task to read `state_machine.md`** (6.5 KB, 23 of 36 small tasks did); backlog brought up to date.
- Ref: `.agentcortex/context/archive/claude-cheaper-start-two-1798005000-20261223.md`.

### Ship-claude-finish-a-bug-fix-1798004000-2026-12-23
- Shipped: **A bug fix closes the gaps the AI can name itself** instead of offering them as a choice, and keeps old files and other readers of the file working. Haiku 5.5: 8 of 11, before 0 of 10.
- Ref: `.agentcortex/context/archive/claude-finish-a-bug-fix-1798004000-20261223.md`.

### Ship-claude-adr-index-check-1798003000-2026-12-23
- Shipped: **`validate` no longer calls a listed ADR missing** when its line stands on the `**ADR Index**:` line, has backticks or is a link.
- Ref: `.agentcortex/context/archive/claude-adr-index-check-1798003000-20261223.md`.

### Ship-claude-spec-first-1798000120-2026-12-23
- Shipped: **plain requests leave documents that stay true.** The rule goes into one spec per topic before the code, "ship it" commits and says which phases did not run, and a recorded decision is asked first.
- Ref: `.agentcortex/context/archive/claude-spec-first-1798000120-20261223.md`; results and limits in `docs/specs/spec-first.md`.

### Ship-claude-pensive-mayer-mzu7zx-2026-12-23
- Shipped: **the project's own rules and approved specs are followed without being named, and a small `/bootstrap` task reads about a fifth less.** Something new with rules of its own now gets a spec first.
- Ref: `.agentcortex/context/archive/claude-pensive-mayer-mzu7zx-20261223.md`; results and two missed targets in `docs/specs/cheaper-task-start.md`.

## Spec Index Archive

  - docs/specs/frozen-spec-lifecycle.md - Frozen-Spec Lifecycle Fix, [Shipped 2026-06-22]
  - docs/specs/kb-seam-hardening.md - KB-Seam Hardening + Dogfood, [Shipped 2026-06-21]
  - docs/specs/knowledge-source-seam.md - Knowledge-Source Consumption Seam, [Shipped 2026-06-20]
  - docs/specs/downstream-adaptability-optimization.md - Downstream Adaptability Optimization, [Shipped 2026-06-14]
  - docs/specs/validator-strangler-policy.md - Validator Python-Core Strangler Policy, [Shipped 2026-06-11]
  - docs/specs/deletion-first-add-gate.md - Deletion-First Norm + ADD-Gate Signal Tiering, [Shipped 2026-06-10]
  - docs/specs/governance-eval-harness.md - Governance Behavioral Eval Harness + DELETE-bias Diff, [Shipped 2026-06-10]
  - docs/specs/skill-research-integration.md - External Skill Research & Integration, [Shipped 2026-04-14]
  - docs/specs/worklog-lock-blocking.md - Hard Work Log Lock, [Shipped 2026-06-10]
  - docs/specs/worklog-lock-auto-recovery.md - Work Log Lock Auto-Recovery, [Shipped 2026-06-08]
  - docs/specs/spec-drift-linter.md - Spec Drift Linter, [Shipped 2026-06-04]
  - docs/specs/multi-agent-review-guidelines.md - Multi-Agent Review Guidelines and Contributor Adapters, [Shipped 2026-06-04]
  - docs/specs/ci-security-scanning.md - CI Security Scanning, [Shipped 2026-05-11]
  - docs/specs/lock-unification.md - Guarded Governance Writes implementation spec, [Shipped 2026-04-25]
  - docs/specs/audit-chain-tamper-evidence.md - Audit-Chain Tamper-Evidence Hardening, [Shipped 2026-05-29]
  - docs/specs/handoff-trigger-policy.md - Handoff-Trigger Policy: turn-count → context-occupancy + phase-boundary, [Shipped 2026-05-31]
  - docs/specs/downstream-fork-accommodation.md - Downstream Fork/Clone Accommodation, [Shipped 2026-06-03]
  - docs/specs/skill-runtime-modernization.md - Skill Runtime Modernization, [Shipped 2026-07-28]
  - docs/specs/pre-commit-local-validation.md - Pre-commit Local Validation Hook, [Shipped 2026-06-08]
~~~~
