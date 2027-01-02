# Agentic OS Runtime — Anti-Drift Engine

## Antigravity Hard-Path Enforcement Overlay

Engine generation: v5 (anti-drift overlay) · Canonical contract: AGENTS.md §Agentic OS Runtime v1
Date: 2026-04-17

> **Two version axes — do not conflate.** "Runtime v5" throughout this file is this
> anti-drift *engine spec's* own generation number; the canonical Antigravity runtime
> **contract** version is **Runtime v1** (see `AGENTS.md §Agentic OS Runtime v1`). The
> framework release version (v1.11.0) is tracked separately in `CHANGELOG.md`.
Scope: **Antigravity environments** (token-generation agents where shell exit codes don’t halt execution)

### Why v5 exists

Agentic OS already enforces strong process gates via workflows:

* `/bootstrap` reads SSoT + Work Log, locks classification, and only allows upward changes via rollback + re-entry
* `/plan` is “NO CODING YET” and requires spec for feature/architecture-change
* `/implement` has a hard gate `state >= IMPLEMENTABLE` and scope escalation checks
* `/ship` does a missing review or test first, requires state TESTED and named references, then updates SSoT via guarded writes. `/retro` is the only non-ship SSoT write exception, and only for structured Global Lessons.
* AGENTS.md is injected every turn and already defines write isolation + evidence requirements
* Handoff timing follows the cross-platform SSoT `workflow-rules.md §Context Pruning` (context occupancy + phase boundary, NOT turn-count); per-platform caching/compaction detail in `.agentcortex/docs/guides/token-governance.md §6.1`. Antigravity/Gemini's large window (1M–2M) + implicit caching means fewer handoffs — reason in occupancy %, not absolute turns.

**Remaining issue:** Antigravity sometimes “continues anyway” even when a workflow says STOP (because STOP is still text).
Runtime v5 adds **hard generation-path checkpoints** that are short, deterministic, and token-cheap.

---

## Architecture Diagram

```mermaid
flowchart LR

    %% ==========================================
    %% Styles
    %% ==========================================
    classDef entry fill:#f3f3f3,stroke:#666,stroke-width:1px,color:#333
    classDef gov fill:#fcdede,stroke:#e74c3c,stroke-width:2px,color:#333
    classDef rt fill:#e8daf8,stroke:#9b59b6,stroke-width:2px,color:#333
    classDef wf fill:#d1ecf1,stroke:#31708f,stroke-width:2px,color:#333
    classDef art fill:#d4edda,stroke:#28a745,stroke-width:2px,color:#333
    classDef kl fill:#fff3cd,stroke:#f1c40f,stroke-width:2px,color:#333
    classDef decision fill:#e8daf8,stroke:#9b59b6,stroke-width:2px,color:#333

    %% ==========================================
    %% Entry
    %% ==========================================
    U["User Input<br/>Natural Language or Slash"]:::entry --> IR

    %% ==========================================
    %% Governance
    %% ==========================================
    subgraph GOV ["GOVERNANCE SHELL (Constraint Layer)"]
        direction TB
        A1["AGENTS.md<br/>Runtime v1 (Antigravity Contract)"]:::gov
        A2[".agent/rules<br/>engineering_guardrails.md + others"]:::gov
        A3["Write Isolation<br/>SSoT controlled writes"]:::gov
    end

    %% ==========================================
    %% Runtime
    %% ==========================================
    subgraph RT ["RUNTIME LAYER (Enforcement & Logic)"]
        direction TB
        IR["Intent Router<br/>NL == Slash"]:::rt
        CL{"Classifier<br/>tiny-fix / quick-win /<br/>hotfix / feature / arch-change"}:::decision
        ESC["Escalation Check<br/>rollback + upgrade if scope grows"]:::rt
        GATE["Gate Engine<br/>Minimal Gate Block"]:::rt
        SM["State Machine<br/>Plan→Implement→Review→Ship→Learn"]:::rt
        STOP["STOP<br/>wait for user"]:::entry
        U2(["Done fast path"]):::entry
    end

    %% ==========================================
    %% Workflows
    %% ==========================================
    subgraph WF ["WORKFLOWS LAYER (Operations)"]
        W4["/bootstrap<br/>bootstrap-report ONLY"]:::wf
        W1[".agent/workflows/plan.md"]:::wf
        W2[".agent/workflows/handoff.md"]:::wf
        W3[".agent/workflows/ship.md"]:::wf
    end

    %% ==========================================
    %% Artifacts
    %% ==========================================
    subgraph ART ["ARTIFACTS LAYER (Outputs)"]
        SPECS["docs/specs/&lt;feature&gt;.md"]:::art
        WL[".agentcortex/context/work/&lt;worklog-key&gt;.md<br/>Work Log + Drift + Evidence"]:::art
        SSOT[".agentcortex/context/current_state.md<br/>SSoT (controlled writes)"]:::art
        CODE["src/** + tests/**"]:::art
        GUIDE[".agentcortex/docs/guides/antigravity-v5-runtime.md"]:::art
    end

    %% ==========================================
    %% Knowledge Loop
    %% ==========================================
    subgraph KL ["KNOWLEDGE LOOP (Learning)"]
        EV["Evidence Ledger<br/>tests / verification"]:::kl
        EX["/retro + /ship<br/>lessons + ship refs"]:::kl
        GL["Global Lessons<br/>structured guarded append"]:::kl
    end

    %% ==========================================
    %% Governance injection (dotted)
    %% ==========================================
    U -.-> A1
    U -.-> A2
    U -.-> A3
    GUIDE -. "reference" .-> A1
    A3 -. "controls" .-> SSOT

    %% ==========================================
    %% Intent + classification
    %% ==========================================
    IR --> CL --> ESC

    %% ==========================================
    %% /bootstrap special path
    %% ==========================================
    ESC -->|"/bootstrap alone"| W4 --> STOP
    STOP -->|"Next: /plan or tiny-fix"| IR

    %% ==========================================
    %% tiny-fix fast path (skip gate/worklog)
    %% ==========================================
    ESC -->|"tiny-fix"| CODE
    ESC -->|"tiny-fix"| U2
    A2 -. "guardrails apply" .-> CODE

    %% ==========================================
    %% non-tiny-fix paths
    %% ==========================================
    ESC -->|"quick-win / hotfix"| GATE
    ESC -->|"feature / arch-change"| GATE

    %% Gate results
    GATE -->|"FAIL"| WL --> STOP
    STOP -->|"User fixes missing → rerun"| IR

    %% Gate PASS: continue to the next legal phase
    GATE -->|"PASS + feature/arch-change"| W1
    GATE -->|"PASS + quick-win/hotfix"| SM
    W1 -->|"spec approved by user"| SM
    SM -->|"user asks for /ship"| W3

    %% Workflow outputs
    W1 --> SPECS
    W1 --> WL
    SM --> CODE --> EV --> WL
    SM --> W2 --> WL
    SM --> W3 --> EX --> GL --> SSOT --> IR
    W3 --> EV
```

---

## 1) Runtime v5 Contract (Minimal, Always-On)

### 1.1 NL == Slash intent equivalence

Natural language must map to canonical workflows **before any output**.
This is consistent with AGENTS.md being loaded every turn.

**Trigger examples:**

| Trigger example                             | Route      |
| ------------------------------------------- | ---------- |
| “help me design”, “幫我規劃”, “plan this”       | `/plan`    |
| “ship this”, “完成了”, “finalize”              | `/ship`    |
| “typo”, “rename variable”, “comment change” | `tiny-fix` |

If unclear: default to `/plan` and record “NL fallback” in Work Log Drift Log.

---

## 2) Minimal Gate Block (Antigravity proof)

Before **any** `/plan` or `/ship` execution (non-tiny-fix), the agent MUST output the following YAML **and nothing else**:

```yaml
gate: plan|ship
classification: tiny-fix|quick-win|hotfix|feature|architecture-change
branch: <git_branch_or_worklog_name>
checks:
  worklog_exists: yes|no
  spec_exists: yes|no|na
  state_ok: yes|no
  references_ok: yes|no|na
verdict: pass|fail
missing: []
```

### 2.1 Detection rules

* **Branch**: use git branch if available; else infer from `.agentcortex/context/work/<worklog-key>.md` naming convention.
* **Work Log resolution**: normalize the branch into a filesystem-safe `<worklog-key>` before checking `worklog_exists`. If the active log is recoverable, create or recover it before returning `verdict: fail`.
* **Spec**: for `feature` / `architecture-change`, spec must exist per `/plan` “Spec Gate” behavior.
* **State**:
  * `/implement` hard gate requires `state >= IMPLEMENTABLE`
  * `/ship` requires state `TESTED`
* **References**: for `feature` / `architecture-change`, `/ship` names doc, code and Work Log. `/handoff` is not needed for it.

### 2.2 Fail behavior (Instructional Rejection)

If `verdict: fail`:

* output **only** the gate block (with `missing` populated)
* STOP (no plan, no code, no doc edits)

This keeps the agent inside a deterministic “verify first” path.

---

## 3) Continue or stop

When to continue and when to stop: Runtime v1 items 6 (`workflow-rules.md`) and 7 (`AGENTS.md`); no `PROCEED-*` reply is needed. Before writing code, cite the Work Log plan section (path + heading).

---

## 4) After /bootstrap

* No code inside bootstrap. The next phase follows in the same turn (`workflow-rules.md` Runtime v1 item 6).

---

## 5) Docs-first requirement (front-load documentation)

For `feature` / `architecture-change`, plan output MUST include:

```text
Docs:
- <at least one path in docs/specs/ or .agentcortex/context/>
```

---

## 6) Scope rule (reduce classification ambiguity)

To avoid the model “choosing tiny-fix because it’s easiest,” add this deterministic boundary:

* `< 3 files` and **no semantic change** → `tiny-fix` (canonical threshold — see `workflow-rules.md §Agentic OS Runtime v1` rule 2 / `engineering_guardrails.md §10.1, §10.3`)
* **bug fix** isolated to one area/module → `hotfix`
* **new behavior** / cross-file / new module → `feature`

If “tiny-fix” touches logic or multiple files, escalate to `hotfix`.

---

## 7) Evidence discipline remains canonical

Agentic OS already enforces “NO EVIDENCE = NO COMPLETION” at the AGENTS.md level and in shipping.
Runtime v5 clarifies the minimum:

* At least **one** test command OR verification output must be recorded (Work Log Evidence section).
* If evidence is empty, `/ship` must be rejected.

---

## 8) Sentinel Check (Injection Diagnostic)

**Canonical sentinel: `⚡ ACX`** (defined in `AGENTS.md §Agentic OS Runtime v1` rule 9).

Every response MUST end with `⚡ ACX`. If this marker is missing, the prompt injection is broken or truncated. `validate.sh`/`validate.ps1` accept the emoji form `⚡ ACX` or the plain `ACX` tag when auditing Work Log Phase Summaries.

---

## 9) Definition of Done for Runtime v5

In Antigravity, for any high-risk task:

1. Gate YAML printed first
2. PASS → the next legal phase in the same turn (Runtime v1 items 6, `workflow-rules.md`, and 7, `AGENTS.md`)
3. `feature` / `architecture-change`: spec approved by the user before the plan
4. code changes (scoped)
5. evidence recorded
6. `/ship` when the user asks: ship package + SSoT update

If any required artifact is missing, output MUST be limited to:

* gate block + missing list

---

## End of Runtime v5 Spec
