---
description: Workflow for spec
---
# /spec

Convert requirements into verifiable specs and verify consistency with existing `docs/specs/`.

Output Format:

1. Goal: which problem, for whom
2. Acceptance Criteria (AC): one sentence each, what holds, with exact values. Keep the layers apart: no file, class or function names here; how it is built belongs in the plan or the Domain Doc.
3. Non-goals
4. Constraints
5. API / Data Contract (Optional)
6. State Metadata: Output YAML frontmatter with `status: draft`. Transitions to `status: frozen` when user approves. **When freezing**: update the spec's OWN frontmatter `status: draft→frozen` ONLY.
   - **Primary Domain** (AC-12, REQUIRED for feature/architecture-change): Include `primary_domain: <domain-noun>` in frontmatter. `/ship` consolidates into that Domain Doc.
   - **Secondary Domains** (AC-12, optional): `secondary_domains: [<domain>, ...]` if the spec touches several; they get cross-reference pointers only.
7. File Relationship: one topic, one spec. An existing spec on this topic is changed in place (back to `status: draft` until approved), not extended by a second file (`AGENTS.md §Project Rules` step 3). Else: INDEPENDENT, or REPLACES `<spec>` (the old one gets `status: cancelled` and `REPLACED-BY <new>`).
8. **Domain Decisions** (AC-9, MANDATORY for feature/architecture-change): Include a `## Domain Decisions` section.
   - `/ship` reads ONLY this section for the Domain Docs.
   - Each entry MUST use one of: `[DECISION]`, `[TRADEOFF]`, or `[CONSTRAINT]`.
   - Hard cap: **10 entries maximum** (AC-11). More: ask the user to prune before freezing; exceeding it requires their acknowledgment.
   - One line each: why this was chosen over the alternatives, what was traded off and why it is acceptable, or a rule that all future work in this domain must respect.
   - `tiny-fix` and `quick-win` are EXEMPT from requiring this section.

Checkpoints:

- AC MUST be objectively verifiable.
- **Saved data is deleted, imported or bulk-changed**: every rule of the other specs goes on holding, also one that holds only through what is saved now. Your default stores the value it needs. Only the user's words about that very rule change it: "ids are free again" means the ids no rule protects. A person who is to be forgotten leaves no trace, no hash; say which rule that breaks.
- MUST check for conflicting legacy specs, and correct the old value wherever `docs/` or `README.md` still states it.
- Say what holds ("closes at 22:00"), not what to avoid. The code can be wrong: in a spec written after it, a rule that only the code shows gets `(from the code, to confirm)`.
- Non-goals MUST prevent scope creep.
- Each constraint in the Work Log's `User request (verbatim)` is an AC or a Non-goal; ask about one that fits neither.
- MUST NOT modify any existing spec with `status: frozen` frontmatter (Ref: §4.2 Spec Freezing).
- For `feature` / `architecture-change`, before freezing: `primary_domain` MUST be set, and `## Domain Decisions` present with at least one tagged entry.

## Output Location (Hard Rule)

- Write spec to: `docs/specs/<feature-name>.md`.
- This file is the ONLY artifact that satisfies the Spec Gate in `/plan`. Antigravity's `implementation_plan.md` (in brain/) does NOT replace it.
