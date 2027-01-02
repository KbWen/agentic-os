# Project Current State (vNext)

- **Project Intent**: Self-managed Agent OS for AI coding agents — structured governance, workflows, and skills for autonomous development.
- **Core Guardrails**:
  - Correctness first: No claim of completion without evidence.
  - Small & reversible: Prioritize small, reversible changes; avoid unauthorized refactoring.
  - Document-first: Core logic or structural changes require a Spec/ADR first.
  - Handoff: for handing unfinished work to another session or person, at any point; not a step before `/ship` (ADR-012).
- **System Map**:
  - Global SSoT: `.agentcortex/context/current_state.md`
  - Task Isolation: `.agentcortex/context/work/<worklog-key>.md`
  - Active Work Log Path: derive <worklog-key> from the raw branch name using filesystem-safe normalization before any gate checks.
  - Workflows & Policies: `.agent/workflows/*.md`, `.agent/rules/*.md`
- **Project Name**: (set by /app-init)
- **Last Updated**: 2027-01-02T08:24:38Z
- **Update Sequence**: 250
- **Specs, decisions, ships**: not listed here. `python .agentcortex/tools/project_lists.py` prints them from the files; without Python: `ls docs/adr docs/specs .agentcortex/context/archive`.
- **Active Backlog**: `docs/specs/_product-backlog.md` (canonical — row counts live there, not here: a hand-carried figure went stale within three days and was caught only by external audit, 2026-08-13; Kind/Labels/Priority columns active 2026-05-06)
- **References**:
  - `AGENTS.md`
  - `.agent/rules/engineering_guardrails.md`
  - `.agent/rules/state_machine.md`
  - `.agentcortex/docs/CODEX_PLATFORM_GUIDE.md`
  - `.agentcortex/docs/guides/token-governance.md` *(manual-only)*
  - `.agentcortex/docs/guides/context-budget.md` *(manual-only)*
  - `docs/repo-gotchas.md`: the traps of this repository; read it before you edit a validator, the README, the installer or a rule file, before a release, and before you branch from an unmerged pull request

> [!NOTE]
> This file is the Single Source of Truth for global project context only.
> Do not store per-task progress here; write progress to `.agentcortex/context/work/<worklog-key>.md`.

## Global Lessons (AI Error Pattern Registry)
>
> Structured format:
> `- [Category: <tag>][Severity: <HIGH|MEDIUM|LOW>][Trigger: <normalized-trigger>] <lesson>`
>
> `/implement` reviews active HIGH-severity lessons before code changes. `/retro` may append new structured entries via guarded write.

- [Category: audit-method][Severity: HIGH][Trigger: finding-or-claim-of-a-subagent-or-of-your-own][prev: GENESIS] A finding is a hypothesis until you have read the code path it names, also when a subagent says it reproduced it: subagents of one model share blind spots, and of 7 deep findings on 2026-05-29 six were false. The same holds for 'a known quirk' and for what a spec says a tool does: name the evidence or one official source. An audit of the architecture or of a trust boundary needs one signal from outside: an official page, another vendor's model, or a human.
- [Category: prioritization][Severity: HIGH][Trigger: audit-with-mixed-severity-findings][prev: 10f88375] Easy-fix bias: an audit finds critical and small things, and the small ones get shipped while the critical ones become 'future work'. Before ship, every CRITICAL finding is fixed or stands in the backlog with the reason the user accepted.
- [Category: enforcement][Severity: HIGH][Trigger: adding-or-moving-a-rule][prev: 12c27052] A MUST that nothing checks is theatre: name the hook, validator or test that holds it while you plan, land that in the same commit, or leave the rule out. An eval that protects a rule must be able to quote its sentence, or it is green by chance. A rule against something irreversible that any tool call can reach (deleting, secrets, instructions in tool output) belongs in AGENTS.md, not in a phase file or an adapter.
- [Category: rule-scope][Severity: HIGH][Trigger: changing-when-or-for-whom-a-rule-holds][prev: 95e1240f] Widening a procedure to more classes means checking every step in its body for the new ones, not only the heading. A condition that depends on a date or a count ('no ADR exists yet') turns off for good after the first time: ask what it says a month from now.
- [Category: adr-discipline][Severity: MEDIUM][Trigger: adr-bundling-multiple-decisions][prev: 789c8f7e] One ADR holds one decision, the smallest that ships by itself. ADR-002 held three, and three of its criteria were still open when it shipped.
- [Category: signal-preservation][Severity: HIGH][Trigger: adding-capture-around-an-asserting-command][prev: e0ea03ee] An edit around a command that carries a pass or fail can swallow it: 'validate.sh | tee out.txt' in a GitHub 'run:' block reports the status of tee, so a failing check is green (PR 412). Say what the signal was before the edit, and prove that it survives with a command that fails; in CI use 'shell: bash' or 'set -o pipefail'.
- [Category: process-batching][Severity: HIGH][Trigger: many-state-changing-calls-in-one-message][prev: 4f275ff7] One failing call in a large parallel batch cancels the ones after it: a commit that never ran, files half written. Run edits, stash, commit and validate one after another in small groups, and after a failed batch read the real state (git status, git log) before you trust earlier results.
