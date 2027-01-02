---
name: plan
description: Outputs actionable plan & enforces quality gates. Transitions state to IMPLEMENTABLE.
tasks:
  - plan
---

# /plan

NO CODING YET. Planning phase ONLY. Enter and leave it per `shared-contracts.md §Every Phase` (Phase Verification): lock, `Current Phase: plan`, `Recommended Skills`; at the end the line in `## Phase Summary` and the receipt.

## Gate Engine (Turn 1 — Antigravity Hard Path)

Before producing ANY plan content, output the Minimal Gate Block:

```yaml
gate: plan
classification: <from Work Log>
branch: <current branch>
checks:
  worklog_exists: yes|no
  spec_exists: yes|no|na
  state_ok: yes|no
verdict: pass|fail
missing: []
```

- If `verdict: fail` → output ONLY the gate block with populated `missing` list, plus the question if one is named below. STOP.
- **Frozen specs**: search for them (e.g. `grep -rLE "^status: *cancelled" docs/specs --include="*.md"`). Read the `## Goal` and ACs of any that covers a target file. A covering `shipped` one: name it in the plan and keep its ACs; conflicts per `AGENTS.md §Project Rules`. A `frozen` one not written for this task in this conversation that the request or the plan contradicts → `verdict: fail`, `missing: [unfreeze approval]`, and ask: "⚠️ [file] is governed by Frozen Spec [name]: [the rule it breaks]. Unfreeze? (yes/no)"
- `feature` / `architecture-change` with a spec still at `status: draft`, or a `shipped` one whose rules this task changed and the user has not approved (set it back to `draft`) → `verdict: fail`, `missing: [spec approval]`: show the spec and end the turn. On approval, set `status: frozen` and run this gate again.
- The log of the current `<worklog-key>` is missing but recoverable: create or recover it, warn the user, continue. Only an unresolved one sets `worklog_exists: no`, and that is `verdict: fail`.
- After the gate passes, output the plan in the same turn, with no "gate passed, waiting" line.
- A `verdict: fail` gets its receipt too, with the missing items.

## Pre-Conditions (Existing)

- **Spec Gate**: If task classification is `feature` or `architecture-change`:
  - MUST have a corresponding `docs/specs/<feature>.md` with `status: frozen`; a `draft` goes through the approval step above first.
  - If no spec exists: STOP. Output: "⚠️ No specification found. Run `/spec` first."
- `tiny-fix`, `quick-win`, and `hotfix` are EXEMPT from this gate.

## What This Plan Needs

- **User-visible UI changes**: the Design Gate of `.agent/when/ui.md`. No design artifact (link or `docs/design/<screen>.md`) → `verdict: fail`, `missing: [design_link]`.
- **A repo-external library, external API, package manager change or unfamiliar platform capability**: `.agent/when/external-library.md`. No official source in `## External References` → flag the gap and stop before `/implement`.
- **A skill that lists `/plan`**: its file (`shared-contracts.md §Phase-Entry Skill Loading`) before you shape steps, verification and rollback.

## Pre-Plan Advisory Suggestions (Advisory — never blocks)

One line, `Advisory: <item1> · <item2>`, only when a condition triggers:

- Classification `feature` or `architecture-change` + no `/brainstorm` or `/research` phase in Work Log → `/brainstorm (no exploration)`
- Plan step selects a tech stack component (language, framework, database, infrastructure) → `/adr (tech choice)`
- Plan step reveals a design fork (two valid approaches, OR/Either in step descriptions) → `/decide (design fork)`
- Plan's declared Blast Radius / Target Files exceeds the frozen classification's size ceiling (Ref: `class-in-doubt.md` §10.1) → `re-tier before locking (size vs frozen tier)`

Reasoning goes to `## Drift Log`, not the chat. Skip → `Skipped: <advisory> — <1-line reason>` in `## Drift Log`.

## Expected Output Format

**Chat response is the compact block below. NO section headers when the whole plan is < 15 lines. NO re-narration of the spec or task description.**

```
Target Files: <comma list>
Steps:
  1. <action> — verify: <1-line method>
  2. <action> — verify: <1-line method>
  ...
Risk+Rollback: <1-line risk> / <1-line rollback>
AC Coverage: AC-1→step-N, AC-2→step-M, ...
Non-goals: <comma list or "none">
Confidence: <N>% — <assumption if ≤90%, else "high">
⚡ ACX
```

> **Confidence field** (Ref: `engineering_guardrails.md` §4.1): Always output the number. `<80%`: this gate fails, STOP and clarify. `80–90%`: the assumption on this line.

Rules:
- Each step MUST be **Functionally Atomic** — one logical unit of change (e.g., "Implement Data Schema"), NOT a 2-paragraph explanation.
- Each step MUST have a 1-line verification method (test command, grep, or logic check). No 3-bullet sub-checklists per step.
- List ONLY files being modified (prevent scope creep).
- Detail that belongs in the Work Log (cited spec sections, rejected alternatives, design doc links) goes to `## Known Risk` and `## External References` sections of the Work Log — NOT the chat block. Reference by `Ref: Work Log §<section>`.

## Quality Gates (ALL MUST PASS)

- Steps are at the level of a module, file or function, and the plan names its goal and its Blast Radius (modules). Each verification has an expected result, in the evidence form of the class (`test.md` Step 1).
- Every AC MUST map to at least 1 step; every step MUST be independently verifiable and revertible, small reversible ones first.
- MUST identify at least 1 Risk + viable Rollback.
- MUST explicitly cite documentation (e.g., `Ref: docs/specs/auth.md`).
- No scope crossing without confirmation.
- Implementing this task's own frozen spec needs no unfreeze (§4.2); editing that spec file routes via §Spec Feedback Loop.

## Spec Feedback Loop

- If planning reveals that the Spec's AC, constraints, or boundaries need adjustment:
  1. STOP planning.
  2. Surface: "⚠️ Spec adjustment needed: [reason]. Returning to `/spec`."
  3. Apply §4.2 Unfreeze protocol if spec is frozen.
  4. Update `docs/specs/<feature>.md`, then resume `/plan`.
- The Plan MUST NOT contradict the Spec. If there's a conflict, Spec wins.

## Work Log Update (Mandatory)

After the plan is written, AI MUST append to the current Work Log: each risk with its mitigation under `## Known Risk`, each official doc, API or release note with why it is needed under `## External References`.

The line in `## Phase Summary` MUST carry the confidence, `/ship` reads it there:

```
- plan: [1-line summary — key decisions, target files count] | Confidence: <N>% — <high | 1-line rationale>
```

## State Transition

- Upon passing gates, state transitions from `PLANNED` to `IMPLEMENTABLE`.
- Automatically offer `/test-skeleton` in the same turn.
