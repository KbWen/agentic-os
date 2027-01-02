---
template: true
description: The form of a Work Log, every section it can have. Tracks session context, phase progress, gate evidence, and handoff state.
usage: Written by work_record.py, which opens a section when there is something to write (without Python - .agent/when/no-python.md). This file says what belongs where; it is not copied.
---

# Work Log: <branch-name>

## Header

- Branch: `<raw-branch-name>`
- Classification: `<tiny-fix | quick-win | hotfix | feature | architecture-change>`
- Classified by: `<model-name or human>`
- Frozen: `<YYYY-MM-DD or true>`
- Created Date: `<YYYY-MM-DD>`
- Owner: `<session-id or username>`
- Guardrails Mode: `<Full | Quick | Lite>`
- Current Phase: `<bootstrap | plan | implement | review | test | ship>`
- Diff Base SHA: `<git-sha or none>` <!-- immutable: set once on first /implement -->
- Checkpoint SHA: `<git-sha or none>` <!-- mutable: refresh each commit -->
- Recommended Skills: `<comma-separated skill IDs or none>`
- Primary Domain Snapshot: `<domain | none>`
- SSoT Sequence: `<N>`
- Reviewed Tree: `<git tree of the code at the last review PASS>` <!-- written by the command -->

---

## Session Info

> Written at the start; a later session adds its lines.

- Agent: `<model-name>`
- Session: `<YYYY-MM-DD HH:MM UTC>`
- Platform: `<claude-code | codex-app | codex-web | gemini-cli | antigravity | api>`

---

## Task Description

> Start with `User request (verbatim):` — the user's own words for the request and every constraint they stated (quote, do not summarize). Then 1-3 sentences: what is being done and why.

none

---

## Phase Sequence

> Logs from before v1.14.0. The order is in `## Gate Evidence` now.

| Phase | Status | Entered | Notes |
|---|---|---|---|
| bootstrap | pending | — | — |
| plan | pending | — | — |
| implement | pending | — | — |
| review | pending | — | — |
| test | pending | — | — |
| ship | pending | — | — |

---

## Phase Summary

> One paragraph per completed phase. Delta-oriented: what changed, what was decided.
> End this section with the `⚡ ACX` sentinel at least once — `validate.sh` checks for it here so the runtime marker has a persistent audit trail (chat output is ephemeral).

none

---

## Gate Evidence

> Gate receipts written by each phase. Format: `- Gate: <phase> | Verdict: PASS | Classification: <type> | Timestamp: <ISO>`
> **Critical**: `|` pipe separators are mandatory. Receipts placed inside markdown code fences are silently masked and NOT counted by validate.sh — always write receipts as plain list lines.
> Receipt order-of-appearance is authoritative for phase progression. `Timestamp` is written by the agent that writes the receipt and nothing verifies it: read it from the clock (`date -u +%Y-%m-%dT%H:%M:%SZ`) when the phase ends; never pre-fill or estimate it. Validators check only that it is present and parseable. A receipt records a phase that ran — never add one to satisfy a validator.

none

---

## External References

> Links to specs, ADRs, issues, PRs, or design docs relevant to this task.

| Type | Path / URL | Notes |
|---|---|---|
| Spec | — | — |
| ADR | — | — |
| Issue | — | — |
| PR | — | — |

---

## Known Risk

> List risks identified during planning or implementation. Include mitigation.

none

---

## Decisions

> Optional (`/decide` §2): record trade-offs/constraints as `### D-N: <title>` with Decision/Reason/Alternatives/Impact lines. At `/ship`, every entry gets one disposition marker: `→ promoted: ADR-<id>` / `→ consolidated: L2 <domain>` / `→ local`.

none

---

## Conflict Resolution

> Record skill conflicts resolved during bootstrap (from skill_conflict_matrix.md). Format: `<skill-A> vs <skill-B>: <chosen approach>`.

none

---

## Drift Log

> Record deviations from the original plan, reclassifications, or unexpected scope changes.

none

---

## Review Feedback

> Written by /review (fix suggestions + NOT READY findings). Read by /implement on resume-after-review — scope is ONLY the UNPROVEN/blocking rows.

none

---

## Red Team Findings

> Written by /review and /test when adversarial testing runs. HIGH findings do not block but MUST record a risk decision here.

none

---

## Design Reference

> Populated by /plan for UI tasks. If not a UI task, write `none`.
> Format: `Link: <DSoT URL or file path> | Tool: <Stitch | Figma | Pencil | other>`

none

---

## Observability

> Populated by /ship for feature/architecture-change tasks. Document the production error sink used in changed code.
> Format: `Sink: <logger name or API> | Scope: <files> | Verified: <yes/no>`

none

---

## Resume

> Populated by /handoff, only when work is handed over. Required: `State`, `Completed`, `Next`, `Context` fields; then `### Read Map`, `### Skip List`, `### Context Snapshot`; optionally `### Backlog Status`. The validators ask for the three `###` headings once a handoff receipt is there. Otherwise leave `none`.

none

---

## Test Gate Results

> Test-phase gate outcome for `feature`/`architecture-change` logs (required at ship once an implement receipt exists; ref: `engineering_guardrails.md §12.2`). Record pass/fail counts + the test command. Leave `none` until `/test` runs.

none

---

## Evidence

> Reproducible evidence for completed phases. Commands, outputs, versions. "It should work" is NOT evidence.
> **Terse format** (Ref: `engineering_guardrails.md` §5.2b Evidence Truncation Rule): success ≤ 3 lines per claim, failure ≤ 10 lines per claim with the most diagnostic context (root error + bottom of stack), strip passing-test noise. Multiple bullet entries preferred over one long paste.

none
