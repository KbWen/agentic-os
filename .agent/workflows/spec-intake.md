---
description: Workflow for importing external specs (from other LLMs, humans, or documents) into the Agentic OS governance system.
---
# /spec-intake

Accept an externally produced spec in any form and integrate it into the project governance system. The AI handles all organization and quality assessment — the user only needs to provide the raw material.

> **Design Intent**: Token-efficient handoff between a "spec-producing" LLM and an "implementing" agent. The spec may be large (full product spec) or small (single feature). The AI adapts automatically.

---

## 1. Receive Input

Accept spec from the user in ANY of these forms — do NOT ask the user to reformat:

- **Inline paste**: Raw text pasted into the conversation
- **File path**: `"Spec is at docs/specs/draft.md"` or similar
- **Natural language**: `"我要做一個 X，大概有 A、B、C 功能"`
- **Mixed**: Partial spec + verbal description

If the spec source is a file path, READ it immediately. Do NOT ask the user to paste it again.

### Pre-flight: Research Artifacts

Before processing any input, glob `docs/specs/_research-*.md`:
- If files exist: list them to the user and ask: `"Found research files: <list>. Load which as background context for this intake? (all / specific / none)"`. Do NOT auto-prepend — stale files from abandoned sessions cause cross-contamination.
- On the user's selection: read the chosen files and use their content as background context. Do NOT ask the user to re-explain findings already captured there.
- **After** the Feature Inventory is written to `_product-backlog.md` (or a single feature spec is generated), delete each **consumed** `_research-*.md` file (only the ones the user selected). Files the user rejected as irrelevant should also be flagged: `"Delete stale research file <name>? (yes/no)"` — delete on confirmation. These files are transient by design.

---

## 1a. Context Budget: Persist Before Processing

**Problem**: A large spec (5K–50K+ tokens) pasted into conversation stays in context history permanently. As the conversation continues through bootstrap → plan → implement, the original spec blob competes for context window space, and context compression may silently discard critical details.

**Rule: Write first, think second.**

1. **Check for existing intake artifacts**:
   - If `docs/specs/_raw-intake.md` already exists, archive it to `docs/specs/_raw-intake-<date>.md` before writing the new one.
   - If `docs/specs/_product-backlog.md` already exists, warn: `"⚠️ Active backlog exists with [N] features. Merge new spec into existing backlog, or start a separate backlog?"` STOP until user decides.

2. **Immediately** write the raw input to `docs/specs/_raw-intake.md`:
   ```markdown
   ---
   status: raw
   title: Raw Spec Intake
   source: <inline-paste | file-path | natural-language>
   received: <date>
   ---

   <full original content, unmodified>
   ```
   - If input was a file path, copy the file content into `_raw-intake.md` so the original path can be ignored later.
   - If input was inline paste, write verbatim. Do NOT summarize or restructure at this stage.

3. **All subsequent steps read from `_raw-intake.md`**, NOT from conversation history.
   - Step 2 (Size Classification): `read docs/specs/_raw-intake.md`
   - Step 2a (Decomposition): read relevant sections of `_raw-intake.md`
   - Step 3 (Feature Spec Generation): read ONLY the section of `_raw-intake.md` relevant to the selected feature

4. **After decomposition is complete** (Feature Inventory saved to `_product-backlog.md` and at least one feature spec generated), `_raw-intake.md` MUST be deleted. It has served its purpose — the structured specs are now the SSoT. `/ship` MUST verify `_raw-intake.md` does not exist for the current intake; if it does, delete it before archival. Previously archived `_raw-intake-<date>.md` files MUST also be deleted by `/ship` once all features from that intake are Shipped or Cancelled.

**Why this matters**:
- Conversation context stays lean: only the Feature Inventory table needs to be in active conversation, not the full spec
- Context compression can safely discard the original paste without data loss — everything is in files
- Cross-session resilience: if the user runs `/handoff` and starts a new conversation, the next session reads `_product-backlog.md` and individual specs, not a lost conversation blob
- Aligns with `context-budget.md` principle: minimize governance reads per turn

---

## 2. Size Classification

After reading the input, classify it as one of:

| Type | Signal | Path |
|---|---|---|
| **Single-feature spec** | One coherent goal, one set of ACs | → Step 2b (label & cluster check), then Step 3 |
| **Multi-feature / product spec** | Multiple distinct features, epics, or modules | → Step 2a (decompose first) |
| **Vague / incomplete intent** | No clear goal or ACs | → Ask ONE targeted question, append answer to `_raw-intake.md`, then re-enter Step 2 |

### 2b. Label & Cluster Check (for single-feature specs)

Before generating the feature spec, do a quick backlog scan:

1. **Assign Kind, Labels, and Priority**:
   - **Kind**: `feature` (planned by user) · `review-finding` (surfaced by review/audit) · `quick-win` (small, no spec needed) · `hotfix-spawn` (systemic issue from a hotfix). Choose the one that best describes the origin.
   - **Labels**: 1–2 domain words. **Label reuse rule**: if `_product-backlog.md` exists, read the existing label set first and reuse the closest match — do NOT invent a new label when an existing one fits. When ambiguous, show existing labels and ask the user to pick.
   - **Priority**: Infer from context or ask: `P0` (blocking) · `P1` (high value) · `P2` (nice to have) · `—` (defer decision).

2. **Scan existing backlog**: If `docs/specs/_product-backlog.md` exists, check for items sharing the same label.
   - **Match found**: Surface it:
     ```
     📎 Related items found in backlog (label: '[label]'): #N <Feature>, #M <Feature>.
     Treat this as part of that cluster, or as a standalone feature?
     cluster    → adds this item to the backlog alongside the existing items (no new isolated entry)
     standalone → treats this as an independent feature with its own backlog row
     ```
     If cluster → add this item to the backlog under that label instead of creating a new isolated spec entry. Check if 3+ same-label items now exist with no parent spec — if so, suggest creating one (same prompt as §2a step 2). **Suppression**: if the user replies "no, don't ask again" or equivalent, append `<!-- cluster-declined: <label> <YYYY-MM-DD> count:<N> -->` to the backlog's `## Source Summary` section (where `count` is the current same-label item count at decline time). Subsequent cluster checks MUST skip that label UNLESS the same-label item count has grown by ≥3 since decline, OR 90 days have passed — whichever comes first.
   - **No match**: Proceed to Step 3 with the assigned label recorded.

### 2a. Decomposition (for multi-feature / product specs)

When the spec is large, read from `docs/specs/_raw-intake.md` (NOT from conversation memory):

1. Extract a **Feature Inventory** — one row per distinguishable feature/module, assigning Kind, Labels, and rough Priority per item:

   ```
   ## Feature Inventory (extracted from spec)
   | # | Feature | Kind | Labels | Priority | Rough Tier | Dependencies |
   |---|---|---|---|---|---|---|
   | 1 | User Auth | feature | auth | P0 | feature | — |
   | 2 | Dashboard | feature | ui, analytics | P1 | feature | #1 |
   | 3 | DB Schema | feature | infra | P2 | architecture-change | — |
   ```

   Rough Tier uses classification from `engineering_guardrails.md §10.1`.

   **Label reuse rule**: If `_product-backlog.md` already exists, extract the distinct label values currently in use (scan the `Labels` column). Match new items to existing labels first — only create a new label when none of the existing ones fit. This prevents vocabulary drift across sessions (`auth` vs `authentication` vs `login` are the same domain; pick whichever is already in the backlog). When unsure, show the existing label set and ask the user to pick.

   **Kind assignment**: All items extracted from a user-provided spec default to `feature` or `quick-win` based on scope. Items surfaced by a `/review` or `/audit` session should be marked `review-finding`. Items that reveal a systemic issue during a hotfix are `hotfix-spawn`.

   **Priority assignment**: Infer from spec signals (blocking dependencies → P0, core user-facing → P1, polish/optional → P2). When signals are ambiguous, default to `—` and ask the user after presenting the inventory.

2. **Label cluster check**: Scan **the inventory just extracted** for internal clusters (3+ items in the same inventory sharing a label — these are candidates to unify before creating individual specs). Also read any existing `_product-backlog.md` `## Source Summary` for `<!-- cluster-declined: ... -->` markers and skip suppressed/unexpired labels. For each non-suppressed cluster found, surface it before saving:
   ```
   ⚠️ Label cluster detected: [N] items share label '[label]' with no parent spec.
   Recommend creating a feature spec to unify them before proceeding?
   yes → create unifying spec first, link items via Dependencies
   no  → proceed with individual items as-is
   never ask again → records suppression marker; re-prompts if +3 items OR 90 days
   ```
   **Why scan the inventory, not the backlog**: on first import the backlog does not exist yet. Scanning only the saved backlog would make this check a no-op for the most common "first PRD" scenario.

3. Save full product context to `docs/specs/_product-backlog.md` (see §6 for format). **Merge guard**: if an existing backlog lacks any of the new columns (`Kind`, `Labels`, `Priority`), add those columns and backfill existing rows with `—` before appending new rows. Apply all three together — do not add columns piecemeal across multiple sessions.

4. **Present inventory to user and STOP**:
   ```
   Spec decomposed into [N] features. Which feature should we start with?
   (Reply with number or name — I'll generate the feature spec and run bootstrap.)
   ```

5. After user selects, proceed to Step 3 for **that feature only**.

---

## 3. Feature Spec Generation

Read ONLY the relevant section of `docs/specs/_raw-intake.md` for the selected feature (use offset/limit or targeted search — do NOT re-read the entire file).

**Cross-feature content dependency**: If the selected feature has dependencies (per Feature Inventory), also read the dependency's frozen spec for API contracts, data schemas, or interface definitions that the current feature must conform to. Read only the `## API / Data Contract` and `## Constraints` sections of the dependency spec — do NOT read the full file. Mark fields derived from dependency specs as `[FROM-DEPENDENCY: <spec-name>]`.

**Fallback (if `_raw-intake.md` was deleted)**: This happens during continuation (§8a) when the original raw spec was cleaned up after the first feature. In this case, generate the feature spec from: (1) `_product-backlog.md` Feature Inventory row + Source Summary, (2) any shipped feature specs as style reference, (3) dependency specs for API/contract alignment, (4) targeted questions if critical details are missing. Mark all non-obvious fields as `[INFERRED]`.

**Template Selection**: Before generating, resolve the project-customized template:
1. **Read `Project Name` from SSoT**: If `current_state.md` contains `- **Project Name**: <value>` and the value is not `(set by /app-init)` or empty, use that value as `<project>`. Check `.agentcortex/templates/spec-app-feature-<project>.md`.
2. **Glob fallback** (if Project Name absent or template not found): glob `.agentcortex/templates/spec-app-feature-*.md`, exclude the base `spec-app-feature.md`. If exactly one match, use it. If multiple matches, surface the filenames and ask the user which to use.
3. If no project-customized template found, check `.agentcortex/templates/spec-app-feature.md` (generic APP template).
4. If neither exists, use the default format below.

When an APP template is found, use it as the structure — include only the sections relevant to this feature (API, DB, Frontend, Auth). Remove sections that don't apply. Read the project ADR to determine which sections are applicable.

Generate `docs/specs/<feature-name>.md` using the selected template or the default `/spec` workflow output format:

```markdown
---
status: draft
title: <Feature Name>
source: external              ← marks this spec as externally sourced
source_doc: <origin ref>      ← e.g. _product-backlog.md or "user-provided"
created: <date>
primary_domain: <domain|none> ← when clearly inferable from the source or existing domain docs
secondary_domains: []
---

# <Feature Name>

## Goal
...

## Acceptance Criteria
1. [INFERRED] ...   ← mark fields inferred from context
2. ...

## Non-goals
...

## Constraints
...

## API / Data Contract
...

## File Relationship
INDEPENDENT | EXTENDS <existing-spec> | REPLACES <existing-spec>
```

**Tagging Rules**:
- `[INFERRED]` — AI derived this from context, not stated explicitly in source
- `[NEEDS-CONFIRMATION]` — required field but source was ambiguous
- `[FROM-SOURCE]` — directly stated in the source spec (no inference)

**Domain Doc L1 conflict check**:
- If the generated spec declares `primary_domain` and `docs/architecture/<primary_domain>.md` exists with `status: living`, read that L1 before freeze.
- Treat external source assumptions as candidate inputs, not authority. If the generated spec contradicts the L1 current design, surface the conflict in the Spec Review Report and require confirmation before freeze.

---

## 4. Quality Assessment

After generating the spec, run quality check and output a **Spec Review Report**:

```
## Spec Review Report: <feature-name>

✅ Confirmed (directly from source):
- Goal: clear
- AC #2, #3: verifiable

⚠️ Inferred (AI-derived — please confirm):
- AC #1: [INFERRED] assumed X because source said Y
- Constraints: [INFERRED] assumed no mobile support based on scope

⚠️ L1 conflict check:
- Existing Domain Doc for <primary_domain>: aligned | conflicting | none
- If conflicting: external source stays input-only until the user confirms the divergence

❌ Missing (cannot proceed without):
- (none)

Quality Tier: READY | NEEDS-ADJUSTMENT | INCOMPLETE
```

| Quality Tier | Meaning | Next Action |
|---|---|---|
| **READY** | All required fields present, no critical inference | → Step 5 (confirm & freeze) |
| **NEEDS-ADJUSTMENT** | Some `[INFERRED]` or `[NEEDS-CONFIRMATION]` fields | → Ask targeted questions (max 3, batched) |
| **INCOMPLETE** | Critical fields missing, cannot proceed | → Targeted Q&A, then regenerate spec |

**Targeted Q&A Rules**:
- Batch all questions into ONE message — never ask one at a time
- Maximum 3 questions per round
- Maximum 2 Q&A rounds total. If still `INCOMPLETE` after 2 rounds, escalate: `"⚠️ Spec remains incomplete after 2 rounds of Q&A. Options: (1) proceed with [INFERRED] fields marked, (2) defer this feature, (3) provide additional source material."`
- Ask ONLY about `❌ Missing` and high-risk `[NEEDS-CONFIRMATION]` fields
- Do NOT ask about non-goals, nice-to-haves, or already-clear fields

---

## 4.5 Clarification Pass (≤3 questions, optional)

> Borrowed from spec-kit's Clarify gate, integrated as an in-step hook (not a new phase) to minimize governance friction.

After Quality Assessment but **before** §5 Confirm & Freeze:

1. Self-check: scan the generated spec for fields whose ambiguity would cause `/plan` to ask the user the same question later. Examples:
   - Failure-mode policy that the spec leaves unspecified (e.g., "on validation error, retry / fail-fast / queue?")
   - Boundary that affects API surface (e.g., "max payload size?")
   - Cross-cutting policy (e.g., "logging required at boundary X?")
2. If you find ≥1 such gap AND your `Confidence` for the spec is < 90%, batch up to **3** questions in a single message and STOP. Tag each question to the spec section it would resolve.
3. If your `Confidence` for the spec is ≥ 90% (no critical ambiguity), SKIP this step entirely — do NOT ask theatrical questions. Proceed to §5.
4. After user answers, write resolutions into a new spec section:
   ```markdown
   ## Clarifications Resolved
   - <Q1 topic>: <answer applied to AC/Constraint/...>
   - <Q2 topic>: ...
   ```
5. Hard cap: **one** Clarification Pass round per spec. If after answering, more questions surface, classify the spec as `INCOMPLETE` and route to existing §4 Q&A protocol (max 2 rounds, batched).

**Anti-pattern**: do not use this pass to re-ask anything already answered in source material, dependency specs, or `current_state.md` Global Lessons. The pass exists to reduce `/plan` churn, not to perform interrogation.

## 5. Confirm & Freeze

After the user approves the spec (an answer to one open item resolves only that item; keep the other tags until answered):

1. Remove all `[INFERRED]` / `[NEEDS-CONFIRMATION]` tags (incorporate answers)
2. Set `status: frozen` in frontmatter
3. If multi-feature: update `_product-backlog.md` Feature Inventory `Spec File` column to point to the frozen spec. (Spec Index in `current_state.md` is updated during `/ship` per Write Isolation rules.)
4. Output confirmation:
   ```
   ✅ Spec frozen: docs/specs/<feature-name>.md
   Continuing to /bootstrap.
   ```

---

## 6. Product Backlog Format (`docs/specs/_product-backlog.md`)

```markdown
---
status: living          ← never frozen; updated as features are selected
title: Product Backlog
source: <origin>
created: <date>
last_updated: <date>
---

# Product Backlog

## Source Summary
<1-3 sentence summary of the original product spec>

## Feature Inventory
| # | Feature | Kind | Labels | Priority | Spec File | Tier | Status | Dependencies |
|---|---|---|---|---|---|---|---|---|
| 1 | User Auth | feature | auth | P0 | docs/specs/user-auth.md | feature | In Progress | — |
| 2 | Dashboard | feature | ui, analytics | P1 | — | feature | Pending | #1 |
| 3 | DB Schema | feature | infra | P2 | — | architecture-change | Pending | — |
| 4 | Fix N+1 query in UserList | review-finding | api | P1 | — | quick-win | Pending | — |

## Column Reference
- **Kind**: `feature` (planned) · `quick-win` (small planned) · `review-finding` (surfaced by review/audit) · `hotfix-spawn` (systemic issue from hotfix)
- **Priority**: `P0` (blocking, do now) · `P1` (high value, next batch) · `P2` (nice to have) · `—` (not yet prioritized)

## Status Key
- Pending: not yet started
- In Progress: spec generated, bootstrap running
- Shipped: feature shipped (see Ship History in current_state.md)
- Deferred: explicitly deferred
```

Update this file each time a feature moves status.

---

## 7. Hand Off to Bootstrap (Lite)

After spec is frozen, run `/bootstrap` with these pre-filled values (skip re-deriving them):

- Spec path: already known from Step 3
- Task classification: derived from Feature Inventory tier
- Goal / AC / Constraints: read from frozen spec

Bootstrap Step 2a (Spec Scope) MUST reference the frozen spec file. It does NOT re-generate the spec.

Run `/bootstrap` in the same turn: approving the spec was the user's decision (`AGENTS.md` Runtime v1 item 7a).

---

## 8. Feature Lifecycle (Continuation, Amendment, Reorder)

After the first feature is shipped, the product backlog becomes the long-term coordination point. This section defines how subsequent features are selected, how specs evolve, and how errors decrease over time.

### 8a. Continuation: Selecting the Next Feature

**Trigger**: User says "next feature", "下一個", "繼續", or any intent indicating continuation of multi-feature work.

**Flow** (skips decomposition — already done):

```
AI reads _product-backlog.md
    ↓
Shows remaining Pending and Deferred features with dependency status:
  "Pending: #2 Dashboard (blocked by #1 ✅), #3 DB Schema (ready)
   Deferred: #4 Notifications (deferred — say 'un-defer #4' to resume)"
    ↓
User selects → AI runs Step 3 (feature spec generation)
    ↓
Normal flow: spec → freeze → bootstrap → the classification's required phases → ship
    ↓
/ship updates _product-backlog.md: feature status → Shipped
```

**Token savings**: The backlog table selects the feature; Step 3 then builds its spec from that feature's raw section and dependency contracts, or from Step 3's Fallback when `_raw-intake.md` is gone (label inferences). No full re-read of the product spec. Each subsequent feature costs LESS context than the first because:
- Of the shipped specs only the ones that cover the next feature are read
- Backlog narrows → fewer rows to evaluate
- Lessons from prior features accumulate in Work Log / Global Lessons

**Dependency check**: Before generating a feature spec, verify all dependencies are `Shipped` or `In Progress`. If blocked, warn: `"⚠️ Feature #N depends on #M which is still Pending. Proceed anyway or pick another?"`

### 8b. Spec Amendment (Changing an Existing Spec)

Specs will change. How they change depends on when:

| Timing | Spec Status | Action |
|---|---|---|
| **Before implementation** | `draft` | Edit directly. No ceremony needed. |
| **During implementation** | `frozen` | Unfreeze per §4.2 (user approval required), edit, refreeze. Update Work Log: `"Spec amended: [reason]"`. |
| **After shipping** | `shipped` | Do NOT edit the old text. Create a NEW spec with `File Relationship: EXTENDS <old-spec>`: it wins where the two differ, the other old ACs stay in force (`engineering_guardrails.md §4.2`). One changed value in a quick-win: a line under `## Amendments` instead. No longer wanted at all: with the user's OK set only `status: cancelled`; the next `/ship` drops its Spec Index line. |

**Why not modify shipped specs?** They record what was promised and why. Editing them after the fact destroys traceability. Instead:

```
Original: docs/specs/user-auth.md [Frozen] [Shipped]
    ↓ user wants to add SSO
Amendment: docs/specs/user-auth-sso.md [Draft]
  └─ File Relationship: EXTENDS docs/specs/user-auth.md
```

**Backlog update**: If the amendment is significant enough to be a new feature, add it to `_product-backlog.md` as a new row.

### 8c. Reorder, Defer, Cancel

| Action | Trigger | What AI does |
|---|---|---|
| **Reorder** | "先做 #5" | Update `_product-backlog.md` order. Check dependency conflicts. |
| **Reprioritize** | "這個 P0", "升到優先", "#3 改成 P1" | **Before updating**: if upgrading to P0, count existing P0 pending items. If count ≥ 3, ask: `"You currently have N P0 items (#A, #B, #C). Confirm adding another P0, or tell me which to downgrade?"` — wait for user reply before writing. Then update `Priority` field for the named item(s). Append an audit line to backlog `## Source Summary`: `- <YYYY-MM-DD>: #N Priority <old>→<new>`. If multiple items conflict (two P0s with dependency), warn: `"⚠️ Both #N and #M are P0 but #M depends on #N — confirm ordering?"` |
| **Defer** | "先不做 #3" | Set status → `Deferred` in backlog. If spec was already generated, leave it as `draft` (not frozen). |
| **Un-defer** | "恢復 #3", "un-defer #3" | Set status → `Pending` in backlog. If spec exists as `draft`, it remains usable. |
| **Cancel** | "不做 #3 了" | Set status → `Cancelled` in backlog. If spec exists, add `status: cancelled` to frontmatter; the next `/ship` removes it from the Spec Index. |
| **Merge** | "把 #2 和 #3 合成一個" | **Pre-check**: If any source feature is `In Progress` or has a Work Log, warn: `"⚠️ #N is in progress with existing work. Merge will require re-bootstrap. Proceed?"`. Create new combined spec. Old specs get `File Relationship: REPLACED-BY <new>`. Archive affected Work Logs. Update backlog. |
| **Split** | "把 #2 拆開" | **Pre-check**: If feature is `In Progress`, warn: `"⚠️ #N is in progress. Split will require re-bootstrap for both new features. Proceed?"`. Create two new specs. Old spec gets `REPLACED-BY <new-a>, <new-b>`. Archive affected Work Log. Update backlog with new rows. |

### 8d. Cross-Feature Learning (Error Reduction Over Time)

Each shipped feature produces lessons (via `/retro` → Work Log `## Lessons` → `current_state.md` Global Lessons). These lessons compound:

```
Feature #1: ship → lesson: "API contract needs explicit error codes"
Feature #2: bootstrap reads Global Lessons → AI applies lesson to spec generation
Feature #3: fewer [NEEDS-CONFIRMATION] tags because AI has learned the project's patterns
```

**Spec quality improves over time** because:
1. Each feature spec generation references Global Lessons from prior features
2. The AI's `[INFERRED]` accuracy improves as more project context exists
3. Shipped specs serve as pattern references for new specs (same style, same depth)

**Rule**: When generating a spec for feature N, AI MUST read `current_state.md` Global Lessons AND check ONE shipped feature spec (most similar to current feature) as a style reference. Cost: ~100 extra tokens. Value: significantly fewer amendment cycles.

### 8e. Product Lifecycle Phases

| Phase | Backlog State | Spec Behavior | Token Profile |
|---|---|---|---|
| **Early (0-30% shipped)** | Mostly Pending | Frequent amendments, reorders common, specs are rough | Higher — more Q&A, more inference |
| **Mid (30-70% shipped)** | Mixed | Dependencies surface, cross-feature issues emerge, amendments to frozen specs | Medium — lessons reduce inference |
| **Late (70-100% shipped)** | Mostly Shipped | Bug fixes (EXTENDS), refinements, scope trimming | Lower — patterns established, specs stable |

**AI behavior adapts by phase**:
- **Early**: Expect spec changes. Be lenient on [INFERRED] fields. Ask more questions upfront.
- **Mid**: Flag dependency conflicts proactively. When amending a frozen spec, check if downstream features are affected.
- **Late**: Default to `EXTENDS` for any changes. Discourage scope expansion. Focus on completion.

---

## Hard Rules

1. **Burden on AI**: The user must never be asked to reformat, restructure, or pre-process the spec.
2. **One feature at a time**: Even for large product specs, only ONE feature enters the implementation workflow at a time.
3. **Draft before frozen**: Spec MUST start as `status: draft`. Never write `status: frozen` before user confirmation.
4. **Backlog is living**: `_product-backlog.md` is never frozen. It is updated throughout the product lifecycle.
5. **Conflict check**: Before writing a new spec, check `current_state.md` Spec Index for existing specs that overlap. If overlap found, output: `⚠️ Existing spec [file] may overlap. Extend, replace, or keep independent?`
6. **`living` status**: `_product-backlog.md` uses `status: living` in frontmatter. This is a distinct status from `draft`/`frozen` — it signals a persistent tracking document that MUST NOT be frozen or treated as a spec artifact by §4.2 Spec Freezing rules. AI MUST NOT attempt to freeze or review `living`-status documents for freeze compliance.
7. **`raw` status**: `_raw-intake.md` uses `status: raw` in frontmatter. This is a temporary artifact — unprocessed input that exists only until decomposition is complete. It is NOT a spec and MUST NOT appear in the Spec Index. MUST be deleted (not archived) after all relevant feature specs are generated. Any lingering `_raw-intake*.md` files are dead data and `/ship` MUST clean them up.
8. **`cancelled` status**: Set by §8c Cancel action. A cancelled spec is permanently inert — the next `/ship` removes it from the Spec Index, it MUST NOT be read during bootstrap Spec Scope, and MUST NOT be frozen or unfrozen. It exists only as historical record.
