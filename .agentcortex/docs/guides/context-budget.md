# Context Budget Guard

## Purpose

Define the **maximum read scope** per task classification to prevent agents from blindly reading all framework documents. This is the single biggest source of token waste — an agent reading 8 files when it only needs 2.

> Ref: `engineering_guardrails.md` Reading Mode (Full/Quick/Lite) defines *which sections* to read.
> This guide defines *which files* to read at all.

## Read Budgets by Classification

### tiny-fix

| Priority | File | Sections |
| --- | --- | --- |
| MUST | `AGENTS.md` | §Core Directives, §Sentinel Check, §vNext State Model (Init Read: limits of a tiny-fix) |
| MUST | Target file(s) | Full read |
| SKIP | `current_state.md`, `engineering_guardrails.md`, Work Logs, Specs, ADRs, all guides | — |

> **Why skip guardrails?** AGENTS.md §Core Directives already provides: scope discipline ("UNAUTHORIZED REFACTORING STRICTLY PROHIBITED"), and the evidence requirement; its Init Read has the limits of a tiny-fix (< 3 files, no semantic change). Reading the full guardrails file for a typo fix spends tokens on rules that do not apply. If the task turns out to be larger than tiny-fix, the agent must escalate and load guardrails at that point.
> **Context Reuse Note**: Reuse applicable guardrails already loaded in this context. Do not read them again solely for caching. Existing Read-Once exceptions and phase-entry reading contracts still apply.

**Max file reads: 1-2** (governance + target files)

### quick-win

| Priority | File | Sections |
| --- | --- | --- |
| MUST | `AGENTS.md` | Full |
| MUST | `.agent/rules/workflow-rules.md` | Full, once per conversation |
| MUST | `current_state.md` | Full |
| MUST | `project_lists.py specs` | Titles only (check existing coverage) |
| MUST | Target file(s) | Full read |
| IF MATCH | Relevant spec from that list | Full read (1 spec max) |
| SHOULD | `.agentcortex/context/work/<worklog-key>.md` | `## Resume` block only (if exists) |
| SKIP | `engineering_guardrails.md`, ADRs, all guides, archived logs, unrelated specs | — |

> **Why skip guardrails?** Essential quick-win rules (Confidence Gate, Bug Fix Protocol, Doc Integrity) are embedded in `bootstrap.md` §1 step 5. The full guardrails file adds tokens with no additional value for contained, single-module changes.
> **Context Reuse Note**: Reuse applicable guardrails already loaded in this context. Do not read them again solely for caching. Existing Read-Once exceptions and phase-entry reading contracts still apply.

**Max file reads: 4-6**

### feature

| Priority | File | Sections |
| --- | --- | --- |
| MUST | `AGENTS.md` | Full |
| MUST | `.agent/rules/workflow-rules.md` | Full, once per conversation |
| MUST | `engineering_guardrails.md` | Full Mode |
| MUST | `current_state.md` | Full |
| MUST | `.agentcortex/context/work/<worklog-key>.md` | Full (create if missing) |
| MUST | `state_machine.md` | Full |
| MUST | Relevant spec(s), found with `project_lists.py specs` | Full |
| MAY | 1 guide (if directly relevant) | Full |
| SKIP | Archived logs (unless cross-branch overlap), unrelated specs, platform guides | — |

**Max file reads: 7-10**

### architecture-change

| Priority | File | Sections |
| --- | --- | --- |
| MUST | All files from `feature` budget | Full |
| MUST | Relevant ADR(s) | Full |
| MAY | `migration.md` guide | Full |
| MAY | `token-governance.md` | If token impact expected |
| SKIP | Platform-specific guides (unless platform is the target) | — |

**Max file reads: 9-13**

### hotfix

| Priority | File | Sections |
| --- | --- | --- |
| MUST | `AGENTS.md` | Full |
| MUST | `.agent/rules/workflow-rules.md` | Full, once per conversation |
| MUST | `engineering_guardrails.md` | Full Mode (§8.1 Bug Fix Protocol critical) |
| MUST | `current_state.md` | Full |
| MUST | `project_lists.py ships --about <word>`: the file name, then its folder or module | Earlier ships of the same files (for regression check) |
| MUST | `.agentcortex/context/work/<worklog-key>.md` | Full |
| MUST | Target file(s) + related modules | Full |
| SKIP | ADRs, guides, archived logs (unless root cause tracing requires them) | — |

**Max file reads: 6-9**

## Enforcement

### At Bootstrap

After classification, the agent MUST output a **Read Plan** as part of the bootstrap report:

```markdown
## Read Plan
- Classification: [tier]
- Files to read: [list with sections]
- Files explicitly skipped: [list with reason]
- Estimated governance reads: [N files]
```

### During Execution

- If an agent needs a file outside its budget, it MUST justify the read in the Work Log delta:
  `Budget extension: reading [file] because [reason]`
- Unjustified reads outside budget are flagged as **Token Leak** in the Drift Log.
- A phase file holds what every task in that phase needs: read it whole, once. What holds only under a condition is in `.agent/when/<condition>.md`: open it when the phase file names it and the condition holds, not before.

### Integration with Token Governance

This guide operationalizes `token-governance.md` §1 (Task-Level Token Budget) by converting turn-count budgets into concrete file-read budgets. The two are complementary:

- **Token Governance**: How many turns and what format.
- **Context Budget**: How many files and which sections.

## Anti-Patterns

| Anti-Pattern | Correct Behavior |
| --- | --- |
| Reading all `.agent/workflows/*.md` at bootstrap | Read ONLY the workflow for the current phase |
| Reading `engineering_guardrails.md` at all for a `tiny-fix` | Skip entirely — AGENTS.md §Core Directives covers tiny-fix needs |
| Re-reading `AGENTS.md` every turn | Read once at session start; it's in context |
| Reading archived work logs "just in case" | Read ONLY those that `project_lists.py ships --about <word>` names for your target files |
| Reading all specs | Read ONLY specs tagged as relevant to current task |
| Reading platform guides for non-platform tasks | Skip unless the task targets that platform |

## Prompt Caching Awareness (Context Reuse)

Provider caching depends on the model, runtime, and eligible prompt boundaries. Retaining existing conversation context is distinct from appending another file read; a duplicate read does not guarantee a cache hit.

- **Fresh context**: Follow classification-based reading requirements, including existing tiny-fix and quick-win exemptions.
- **Ongoing context**: Reuse applicable loaded instructions under Read-Once. Do not reread guardrails solely for caching.
- **Required recovery**: Follow existing recovery and Read-Once rules when context is unavailable or may be stale. Classification escalation and phase-entry contracts, including fresh shared-contracts reads, remain in force.
- **Measurement**: Use actual provider usage when exposed; otherwise cache hits and savings remain unknown. Caching adds no gate and changes no safety, phase, evidence, or handoff requirement.
