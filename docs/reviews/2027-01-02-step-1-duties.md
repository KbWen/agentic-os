---
status: living
title: Where the Rules of the Full Flow Went
created: 2027-01-02
primary_domain: governance
spec: docs/specs/slimmer-flow-part-2.md
---

# Where the Rules of the Full Flow Went

Rule 16 of [`slimmer-flow-part-2.md`](../specs/slimmer-flow-part-2.md), Step 1. The 16 rule files of v1.11.0 that became
shorter have 2890 sentences. A script looked for each of them in the new files:

- **1450** stand word for word where they stood.
- **800** stand word for word in another file (table below).
- **640** do not. Three agents that had not written the change looked up 628 of them, one by one; the last 12, shortened after that, the author. The whole list, sentence by
  sentence, is in [`2027-01-02-step-1-duties.tsv`](2027-01-02-step-1-duties.tsv):

| Result | Sentences |
|---|---|
| The same duty in other words, with the place | 506 |
| No duty: a reason, history, an example, a signpost, "read only these parts" | 115 |
| Weaker or gone at that moment: **put back** | 19 |

**Dropped duties: none.** Four more came from the review of the change and are back too: the Read Plan, the evidence form of the
class in the plan, the Blast Radius, and the size of a step (module, file, function).

Rule 16 asks for the list before the first line changes. The list of sentences was there then, in git; where each one went could
only be written down, and was checked, after the change.

## Word for Word in Another File

| File in v1.11.0 | Now in (sentences) |
|---|---|
| `engineering_guardrails.md` | `when/class-in-doubt.md` (64), `when/framework-files.md` (20), `when/ui.md` (19), `when/external-tool.md` (19), `routing.md` (18), `when/database.md` (5), `AGENTS.md` (1), `when/external-library.md` (1) |
| `skills/karpathy-principles/SKILL.md` | `skills/karpathy-principles/references/principles.md` (64), `skills/doc-lookup/SKILL.md` (2), `when/ui.md` (1) |
| `bootstrap.md` | `when/private-settings.md` (55), `when/knowledge-base.md` (45), `when/resumed-log.md` (27), `when/backlog.md` (21), `when/domain-doc.md` (10), `when/adr-missing.md` (9), `when/given-material.md` (8), `when/old-project.md` (5), `shared-contracts.md` (4) and others, one or two each |
| `ship.md` | `when/domain-doc.md` (45), `when/backlog.md` (19), `when/state-file-full.md` (10), `when/decisions.md` (5), `when/no-python.md` (4), `shared-contracts.md` (3), `decide.md` (1), `test.md` (1), `app-init.md` (1) and others, one or two each |
| `test.md` | `when/no-test-runner.md` (36), `when/bug.md` (8), `when/login.md` (6), `when/api.md` (4), `when/database.md` (4), `when/ui.md` (3), `when/class-in-doubt.md` (2), `ship.md` (1), `AGENTS.md` (1) and others, one or two each |
| `implement.md` | `when/scope-grows.md` (29), `when/ui.md` (24), `when/parallel-work.md` (11), `when/external-library.md` (8), `when/api.md` (7), `when/database.md` (7), `when/login.md` (7), `when/bug.md` (7), `shared-contracts.md` (3) and others, one or two each |
| `review.md` | `when/second-reviewer.md` (25), `when/ui.md` (18), `when/external-library.md` (11), `when/backlog.md` (6), `when/framework-files.md` (4), `when/resumed-log.md` (1), `when/domain-doc.md` (1) |
| `skills/red-team-adversarial/SKILL.md` | `skills/red-team-adversarial/references/beast-mode.md` (17), `review.md` (4), `implement.md` (1), `skills/doc-lookup/SKILL.md` (1), `security_guardrails.md` (1), `when/private-settings.md` (1) |
| `plan.md` | `when/ui.md` (13), `when/external-library.md` (3), `test.md` (2), `spec-intake.md` (1), `when/database.md` (1), `when/login.md` (1), `shared-contracts.md` (1), `workflow-rules.md` (1) |
| `test-classify.md` | `test.md` (4), `codex-cli.md` (2), `brainstorm.md` (2), `skills/database-design/SKILL.md` (1), `when/parallel-work.md` (1), `when/class-in-doubt.md` (1), `worktree-first.md` (1) |
| `workflow-rules.md` | `plan.md` (1), `bootstrap.md` (1) |
| `skill_conflict_matrix.md` | `bootstrap.md` (1) |
| `shared-contracts.md` | `review.md` (1), `retro.md` (1) |

A sentence that stands in several files is counted at the first one found, so a small number can be a chance hit of a common phrase.
