---
name: plan
description: Outputs actionable plan & enforces quality gates. Transitions state to IMPLEMENTABLE.
tasks:
  - plan
---

# /plan

NO CODING YET. Planning phase ONLY. Enter and leave it per `shared-contracts.md §Every Phase` (Phase Verification, `Recommended Skills`, `step plan`).

## Gate (before any plan content)

A gate that fails: answer as in `workflow-rules.md` Runtime v1 item 5, with the question if one is named below, and STOP. It passes: output the plan in the same turn.

- **No log** `.agentcortex/context/work/<worklog-key>.md` of this branch: `/bootstrap` comes first, in the same turn.
- **Frozen specs**: search for them (`grep -rLE "^status: *cancelled" docs/specs --include="*.md"`). Read the `## Goal` and ACs of any that covers a target file. A covering `shipped` one: name it in the plan and keep its ACs; conflicts per `AGENTS.md §Project Rules`. A `frozen` one not written for this task in this conversation that the request or the plan contradicts → `missing: [unfreeze approval]`, and ask: "⚠️ [file] is governed by Frozen Spec [name]: [the rule it breaks]. Unfreeze? (yes/no)"
- **Spec Gate**, `feature` / `architecture-change`: a `docs/specs/<feature>.md` with `status: frozen`; a `draft` goes through the approval step first.
  - None: `missing: [spec]`, "⚠️ No specification found. Run `/spec` first."
  - Still `draft`, or a `shipped` one whose rules this task changed and the user has not approved (set it back to `draft`): `missing: [spec approval]`: show the spec and end the turn. On approval set `status: frozen` and go on.
  - `cancelled`, because this task takes the topic out as the user said: that is the approved spec; name it with `--removes`, not `--spec`.
- **User-visible UI changes**: the Design Gate of `.agent/when/ui.md`. No design artifact (link or `docs/design/<screen>.md`) → `missing: [design_link]`.
- **A repo-external library, external API, package manager change or unfamiliar platform capability**: `.agent/when/external-library.md`. No official source in `## External References` → flag the gap and stop before `/implement`.
- **The target files exceed the size of the class** → `.agent/when/scope-grows.md` before the plan.

## Suggestions (never block)

One line, `Advisory: <item1> · <item2>`, only when it applies:

- a step selects a tech stack component (language, framework, database, infrastructure) → `/adr (tech choice)`
- two valid approaches are open → `/decide (design fork)`

## Expected Output Format

```
Target Files: <comma list> (modules: <names>)
Steps:
  1. <action> — verify: <1-line method>
  2. <action> — verify: <1-line method>
  ...
Risk+Rollback: <1-line risk> / <1-line rollback>
AC Coverage: AC-1→step-N, AC-2→step-M, ...
Ref: <spec, ADR, official page>
Non-goals: <comma list or "none">
Confidence: <N>% — <assumption if ≤90%, else "high">
⚡ ACX
```

- Each step is **Functionally Atomic**: one logical unit at the level of a module, file or function, with a 1-line verification and its expected result (test command, grep, or logic check; `test.md` Step 1 says what the class needs), small reversible ones first. No paragraph, no sub-checklist.
- List ONLY files being modified. What belongs in the log (rejected alternatives, design links) goes there, not into the chat.
- `<80%` confidence: this gate fails, STOP and clarify (`engineering_guardrails.md` §4.1).

## Quality Gates (ALL MUST PASS)

- Every AC MUST map to at least 1 step; every step MUST be independently verifiable and revertible.
- At least 1 Risk + a viable Rollback, in `## Known Risk`. The documents it rests on are cited.
- No scope crossing without confirmation.

Then:

```bash
python .agentcortex/tools/work_record.py step plan --did "<key decisions, number of target files>" --confidence <N> --spec docs/specs/<feature>.md --risk "<risk: mitigation>" --rollback "<how to undo it>" --ref "<official doc: why it is needed>"
```

## Spec Feedback Loop

The Plan MUST NOT contradict the Spec; the Spec wins. Planning shows that its AC, constraints, or boundaries need adjustment: STOP planning, say "⚠️ Spec adjustment needed: [reason]. Returning to `/spec`.", apply the §4.2 Unfreeze protocol if it is frozen, update `docs/specs/<feature>.md`, then resume `/plan`. Implementing this task's own frozen spec needs no unfreeze.
