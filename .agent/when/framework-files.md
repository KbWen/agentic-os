# Changing the Framework Itself

**Open when** the change modifies `AGENTS.md`, `.agent/`, `.agents/` or `.agentcortex/` outside `context/`, or adds a MUST/NEVER/gate.

## Governance Change Norms (Deletion-First + ADD-Gate)

**Applies to**: changes that modify `AGENTS.md`, `.agent/rules/*`, `.agent/when/*`, `.agent/workflows/*`, `.agent/config.yaml`, or add any MUST/NEVER/gate. Conditional read — skip for all other work.

- **Deletion-First Norm**: a change to an always-loaded instruction surface (`AGENTS.md`, `.agent/rules/*.md`, `.agent/workflows/shared-contracts.md`) MUST cite a deletion/trim in the same change, OR record a 1-line net-add justification in the Work Log. Every line on these surfaces costs tokens in every future session.
- **ADD-Gate**: a NEW rule (MUST/NEVER/gate) anywhere under `.agent/**` requires a declared signal tier — pick the STRONGEST feasible:
  - **T1 machine-enforced**: a validator/test/hook exists or is added in the same change.
  - **T2 eval-backed**: a guarding case is added to `.agentcortex/eval/governance.yaml` (the eval coverage WARN then tracks it). Available only for rules inside the eval harness's governance files; workflow gates use T1.
  - **T3 named human observer**: name the consumer + record a 1-line unmeasurable-rationale.
- External citations (standards, research) are supporting metadata on any tier — never a tier by themselves. No feasible tier → do NOT add the rule; prefer deletion.
- Governance-rule-introducing specs declare `signal_tier:` in frontmatter (`none` when the spec adds no new rule) — an advisory validator WARN checks presence.
- Per ADR-011, grandfathering has ENDED for the five phase-entry surfaces (AGENTS.md, workflow-rules.md, engineering_guardrails.md, security_guardrails.md, shared-contracts.md): each directive there carries an explicit tier in the ADR-011 enumeration, and growth is capped by a ratchet test. Elsewhere, rules stay grandfathered — retrofit opportunistically.

## Before `/ship`

- The change touches deploy, validator output or README: a `Demonstration:` line in `## Evidence`, recipe command and captured output (our CI: `test_deploy_manifest_snapshot`).
- After the ship: `Next: /govern-docs (governance changed)`.

## In `/review`

- **Governance-doc diffs** (advisory): verify Deletion-First compliance (a deletion cited in the change, or a 1-line net-add justification in the Work Log) and that any NEW MUST/NEVER/gate declares its signal tier.
- ACX shim enforcement: if the phase being reviewed has a corresponding `.claude/agents/acx-<phase>.md` shim AND the implementation dispatched subagents, verify that `subagent_type` used the correct `acx-*` shim name. A subagent spawned without the shim is not told by a shim to run that phase's workflow — flag as **MEDIUM** defect requiring a follow-up fix in the calling workflow.
