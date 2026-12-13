---
description: Workflow for spec
---
# /spec

Convert requirements into verifiable specs and verify consistency with existing `docs/specs/`.

Output Format:

1. Goal
2. Acceptance Criteria (AC)
3. Non-goals
4. Constraints
5. API / Data Contract (Optional)
6. State Metadata: Output YAML frontmatter with `status: draft`. Transitions to `status: frozen` when user approves. **When freezing**: update the spec's OWN frontmatter `status: draft→frozen` ONLY — do NOT write to `current_state.md` (Write Isolation: the Spec Index is written by `/ship` only; pre-ship SSoT writes are forbidden per `AGENTS.md §Write Isolation`).
   - **Primary Domain** (AC-12, REQUIRED for feature/architecture-change): Include `primary_domain: <domain-noun>` in frontmatter. This routes knowledge consolidation to the correct Domain Doc at `/ship`.
   - **Secondary Domains** (AC-12, optional): Include `secondary_domains: [<domain>, ...]` if the spec touches multiple domains. Secondary domains receive cross-reference pointers only — no full content consolidation.
7. File Relationship: Declare if this spec EXTENDS, REPLACES, or is INDEPENDENT from any existing `docs/specs/*.md` file.
8. **Domain Decisions** (AC-9, MANDATORY for feature/architecture-change): Include a `## Domain Decisions` section.
   - This is the ONLY section `/ship` reads for knowledge consolidation into Domain Docs.
   - Each entry MUST use one of: `[DECISION]`, `[TRADEOFF]`, or `[CONSTRAINT]`.
   - Hard cap: **10 entries maximum** (AC-11). If you have more than 10, ask the user to review and prune before freezing. Exceeding 10 requires user acknowledgment.
   - Format example:
     ```
     ## Domain Decisions
     - [DECISION] <why this architectural choice was made over alternatives>
     - [TRADEOFF] <what was traded off and why it is acceptable>
     - [CONSTRAINT] <a rule that all future work in this domain must respect>
     ```
   - `tiny-fix` and `quick-win` are EXEMPT from requiring this section.

Checkpoints:

- AC MUST be objectively verifiable.
- MUST check for conflicting legacy specs.
- Non-goals MUST prevent scope creep.
- Each constraint in the Work Log's `User request (verbatim)` is an AC or a Non-goal; ask about one that fits neither.
- MUST NOT modify any existing spec with `status: frozen` frontmatter (Ref: §4.2 Spec Freezing).
- For `feature` / `architecture-change`: `primary_domain` frontmatter field MUST be set before freezing.
- For `feature` / `architecture-change`: `## Domain Decisions` section MUST be present with at least one tagged entry before freezing.

## Output Location (Hard Rule)

- Write spec to: `docs/specs/<feature-name>.md`.
- Do NOT write to `current_state.md` at draft-creation or freeze-time (Write Isolation: Spec Index is written by `/ship` only — see `AGENTS.md §Write Isolation` and `spec-intake.md §5 Confirm & Freeze`).
- This file is the ONLY artifact that satisfies the Spec Gate in `/plan`.

> Note: Antigravity's `implementation_plan.md` (in brain/) is a per-conversation ephemeral artifact. It does NOT replace `docs/specs/<feature>.md` as the persistent specification SSoT.
