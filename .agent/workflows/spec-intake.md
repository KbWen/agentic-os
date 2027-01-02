---
description: Workflow for importing external specs (from other LLMs, humans, or documents) into the Agentic OS governance system.
---
# /spec-intake

Take a spec or an idea in any form, small or large, and turn it into a backlog and specs. The user brings the material; sorting it and judging its quality is the AI's work.

**Another entry**: the request is about features already in `_product-backlog.md` (the next one, another order or priority, defer, cancel, merge, split) → §8, not §1.

## 1. Receive Input

Pasted text, a file path (read it at once), a description in plain words ("我要做一個 X，大概有 A、B、C 功能"), or a mix. Never ask the user to reformat, restructure or shorten it.

**Research files**: if `docs/specs/_research-*.md` exist, list them and ask: `"Found research files: <list>. Load which as background context for this intake? (all / specific / none)"`. Do not load them unasked: they may come from an abandoned session. Use what the user picks, and do not ask again for what is in it. Once the backlog or the single spec is written, delete the files that were used; for each of the others ask `"Delete stale research file <name>? (yes/no)"`.

## 1a. Write First, Then Think

1. Look at what is there:
   - `docs/specs/_raw-intake.md`: rename it to `_raw-intake-<date>.md` first.
   - `docs/specs/_product-backlog.md`: open `.agent/when/backlog.md` §In `/spec-intake` (labels, old columns, declined clusters), ask `"⚠️ Active backlog exists with [N] features. Merge new spec into existing backlog, or start a separate backlog?"` and STOP until the user decides.
2. Write the input at once to `docs/specs/_raw-intake.md`, word for word, also the content of a file the user named:
   ```markdown
   ---
   status: raw
   title: Raw Spec Intake
   source: <inline-paste | file-path | natural-language>
   received: <date>
   ---

   <full original content, unmodified>
   ```
3. From here on read from this file, not from the conversation, and of it only the part you need.
4. **Keep it until the last feature from it has shipped.** It (and a renamed `_raw-intake-<date>.md`) holds the user's own words; a backlog row is one line. `/ship` deletes it when all its features are Shipped or Cancelled. It is no spec and is in no list.

## 2. Size

| Type | Signal | Path |
|---|---|---|
| Single feature | One goal, one set of ACs | §2b, then §3 |
| Several features, a product | Distinct features, epics or modules | §2a |
| Vague | No clear goal or ACs | Ask ONE targeted question, add the answer to `_raw-intake.md`, begin §2 again |

**Kind, Labels, Priority** of every item:
- Kind: what §6 says, by where the item comes from; from a user's spec `feature`, or `quick-win` by its size.
- Labels: 1-2 domain words. Labels are in use already: take the closest one, a new one only if none fits. Unsure which: show the existing labels and ask the user to pick.
- Priority: what others depend on is `P0`, what users mainly come for `P1`, polish `P2`. Unclear: `—`, and ask when you show the result.

### 2a. Several Features

1. Extract a **Feature Inventory**, one row per feature or module, in the columns of §6 (`Tier` is a rough class by `class-in-doubt.md §10.1`).
2. **Clusters**: 3 or more items of this inventory share a label, and the label was not declined (`.agent/when/backlog.md`): ask before saving:
   ```
   ⚠️ Label cluster detected: [N] items share label '[label]' with no parent spec.
   Recommend creating a feature spec to unify them before proceeding?
   yes → create unifying spec first, link items via Dependencies
   no  → proceed with individual items as-is
   never ask again → recorded; asked again after +3 items or 90 days
   ```
3. Save everything to `docs/specs/_product-backlog.md` (§6).
4. Show the inventory and STOP:
   ```
   Spec decomposed into [N] features. Which feature should we start with?
   (Reply with number or name — I'll generate the feature spec and run bootstrap.)
   ```
5. Go on to §3 with **that feature only**. Also in a large product one feature at a time enters the implementation.

### 2b. A Single Feature

A backlog exists and has items with the same label: ask
```
📎 Related items found in backlog (label: '[label]'): #N <Feature>, #M <Feature>.
Treat this as part of that cluster, or as a standalone feature?
cluster    → a row beside the existing items, no spec of its own
standalone → an independent feature with its own row
```
Cluster, and 3 or more items now share the label with no parent spec: the question of §2a step 2. No match: §3, and keep the label.

## 3. Write the Feature Spec

**Before writing**
- Specs on the same topic: `python .agentcortex/tools/project_lists.py specs`. One exists: change that one (§8b), write no second.
- Dependencies must be `Shipped` or `In Progress`. Else ask: `"⚠️ Feature #N depends on #M which is still Pending. Proceed anyway or pick another?"`
- Read only the part of `_raw-intake.md` (older intake: `_raw-intake-<date>.md`) about this feature. It is gone: `.agent/when/backlog-change.md` §Raw File Gone.
- Of a spec it depends on, read only `## API / Data Contract` and `## Constraints`; keep to them, and mark what comes from there `[FROM-DEPENDENCY: <spec-name>]`.

**Form**: `.agentcortex/templates/spec-app-feature-<project>.md`, where `<project>` is the `Project Name` in `current_state.md`. Name not set or no such file: the only other `spec-app-feature-*.md`; several: ask which. None: `spec-app-feature.md`. Keep only the sections this feature needs (the project ADR says what the project has). No template at all: the form below.

Write `docs/specs/<feature-name>.md`, always as `status: draft`:

```markdown
---
status: draft
title: <Feature Name>
source: external
source_doc: <_product-backlog.md | "user-provided">
created: <date>
primary_domain: <domain>      ← required for feature and architecture-change
secondary_domains: []
---

# <Feature Name>

## Goal
<which problem, for whom>

## Acceptance Criteria
1. [FROM-SOURCE] <one sentence: what holds, with exact values; no file, class or function names>

## Non-goals

## Constraints

## API / Data Contract

## Domain Decisions
- [DECISION] | [TRADEOFF] | [CONSTRAINT] <one line: what, and why>

## File Relationship
INDEPENDENT | REPLACES <existing-spec>
```

`## Domain Decisions`: required for `feature` and `architecture-change`, 1 to 10 entries, each with one of the three tags; `/ship` reads only this section for the Domain Docs.

**Tags**: `[FROM-SOURCE]` the source says it. `[INFERRED]` you derived it. `[NEEDS-CONFIRMATION]` needed, and the source is ambiguous.

**Domain Doc L1 conflict check**: `docs/architecture/<primary_domain>.md` exists with `status: living`: read it before freezing. The source is a proposal, not an authority. Where it contradicts the current design, say so in the report; the user confirms the difference before the freeze.

## 4. Check the Quality

```
## Spec Review Report: <feature-name>
✅ From the source: <goal, AC numbers>
⚠️ Inferred, please confirm: AC #1: assumed X because the source said Y
⚠️ L1 conflict check, Domain Doc <primary_domain>: aligned | conflicting: <what> | none
❌ Missing: <what, or none>
Quality Tier: READY | NEEDS-ADJUSTMENT | INCOMPLETE
```

| Tier | Meaning | Next |
|---|---|---|
| READY | All required fields, no critical guess | §5 |
| NEEDS-ADJUSTMENT | Open `[INFERRED]` or `[NEEDS-CONFIRMATION]` | Questions |
| INCOMPLETE | A critical field is missing | Questions, then write the spec again |

**Questions**: all in one message, at most 3 per round, at most 2 rounds, only about what is missing and about high-risk `[NEEDS-CONFIRMATION]`. Still INCOMPLETE after 2 rounds: `"⚠️ Spec remains incomplete after 2 rounds of Q&A. Options: (1) proceed with [INFERRED] fields marked, (2) defer this feature, (3) provide additional source material."`

## 4.5 Clarification Pass

Once per spec, before §5. Look for what `/plan` would have to ask later: what happens on a failure (retry, stop, queue), a limit that shapes the API, a rule across the whole product. There is such a gap and your `Confidence` in the spec is below 90%: ask at most **3** questions in one message, each with the section it settles, and STOP. Otherwise ask nothing. Do not ask what the source, a dependency's spec or the Global Lessons already answer. Write the answers into the ACs and constraints. More questions come up: the spec is INCOMPLETE, §4.

## 5. Confirm & Freeze

Only after the user approves the spec. An answer to one open item settles only that item; the other tags stay until they are answered.

1. Take out the `[INFERRED]` and `[NEEDS-CONFIRMATION]` tags, with the answers worked in.
2. Set `status: frozen`.
3. A backlog exists: put the spec in the `Spec File` column of its row.
4. Say `✅ Spec frozen: docs/specs/<feature-name>.md. Continuing to /bootstrap.`

## 6. Product Backlog Format (`docs/specs/_product-backlog.md`)

Update it each time a feature changes status.

```markdown
---
status: living
title: Product Backlog
source: <origin>
created: <date>
last_updated: <date>
---

# Product Backlog

## Source Summary
<1-3 sentences on the original product spec>

## Feature Inventory
| # | Feature | Kind | Labels | Priority | Spec File | Tier | Status | Dependencies |
|---|---|---|---|---|---|---|---|---|
| 1 | User Auth | feature | auth | P0 | docs/specs/user-auth.md | feature | In Progress | — |
| 2 | Dashboard | feature | ui, analytics | P1 | — | feature | Pending | #1 |

## Column Reference
- **Kind**: `feature` (planned) · `quick-win` (small, needs no spec) · `review-finding` (from a review or audit) · `hotfix-spawn` (systemic issue from a hotfix)
- **Priority**: `P0` (blocking, do now) · `P1` (high value, next batch) · `P2` (nice to have) · `—` (not decided)

## Status Key
- Pending: not yet started
- In Progress: spec generated, bootstrap running
- Shipped: feature shipped (`python .agentcortex/tools/project_lists.py ships`)
- Deferred: put off by the user
- Cancelled: not wanted any more, or merged or split into other rows
```

`living` means: always up to date, never frozen, no spec in the sense of `engineering_guardrails.md §4.2`.

## 7. Hand Off to Bootstrap

Run `/bootstrap` in the same turn: approving the spec was the user's decision (`AGENTS.md` Runtime v1 item 7a). It gets the path of the frozen spec and the class from the inventory, takes goal, ACs and constraints from the spec, and does not write the spec again.

## 8. Later Changes

### 8a. The Next Feature

"Next feature", "下一個", "繼續": `.agent/when/backlog-change.md` §The Next Feature, then §3.

### 8b. Change an Existing Spec

| Status | What to do |
|---|---|
| `draft` | Edit it. |
| `frozen` | Only with the user's approval (`engineering_guardrails.md §4.2`): unfreeze, edit, freeze again, and write `"Spec amended: [reason]"` in the Work Log. Check whether features that depend on it are affected. |
| `shipped` | Same topic: add or change the ACs in place, `(changed <date>: <why>)`; the text says what holds now, git keeps the old text. A `feature`-size change: back to `status: draft` until the new ACs are approved. Another topic: a new spec that points to the rules of this one and does not repeat them. |
| No longer wanted | With the user's OK set only `status: cancelled`. |

A `cancelled` spec is a record: in no list, not read as a rule, never frozen or unfrozen.

### 8c. Reorder, Reprioritize, Defer, Cancel, Merge, Split

Open `.agent/when/backlog-change.md` first. It asks the user before a `P0` beyond the third, before two `P0` of which one depends on the other, and before a feature in progress is merged or split.
