---
description: "Write down one architecture decision: why, and what was turned down."
---
# /adr - Architecture Decision Record Workflow

AI autonomously creates standardized architectural decision records. These capture the reasoning behind significant technical choices so future sessions understand not just what was decided, but why.

## When to Create an ADR

Create an ADR when a decision:
- Affects >1 module or crosses architectural boundaries
- Is hard to reverse (data model changes, API contracts, dependency choices)
- Was contentious or had multiple viable alternatives
- Was promoted from a `/decide` entry (decision too significant for inline recording)

For smaller decisions, `/decide` is sufficient — don't create ADRs for every choice.

## Execution Steps

1. **Check existing ADRs**: `ls docs/adr/`. One topic has one ADR. It exists: with the user's OK, change its Decision in place so that it says what holds now, and add a line under `## History` (date, what held before, why); skip step 2. Only a new topic gets the next ID.

2. **Allocate ID**: Use sequential numbering (e.g., ADR-005). Keep the kebab-case suffix descriptive.

3. **Generate content**: Create `docs/adr/ADR-[ID]-[name].md` with:
   - **Its head** (mandatory, in exactly this form; `check_adr_coverage.py` and `project_lists.py` read it, and it is the ADR's only entry): `---`, `status: accepted` (or `proposed`, `deprecated`, `superseded`), `date: <YYYY-MM-DD>`, `applies_to: ["<glob-or-module>"]` with the quotes, `---`; then the heading `# ADR-[ID]: <title>`. With `superseded`, the line under the heading is `Superseded by ADR-[N]`.
   - **Context**: What problem prompted this decision? What constraints apply?
   - **Decision**: What exactly are we doing? Be specific enough that someone can verify compliance.
   - **Alternatives Considered**: What other options existed and why were they rejected?
   - **Consequences**: Both positive and negative impacts of this decision.

4. **Link from affected code**: Add references in relevant specs, code comments, or the Work Log. An unlinked ADR is an invisible ADR.

