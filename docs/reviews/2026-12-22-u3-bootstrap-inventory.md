# bootstrap.md inventory (U3, backlog #251)

Source: `.agent/workflows/bootstrap.md` at fdfd436, 447 lines, 49,299 bytes, 48,730 characters. Sizes are Python `len()` of the text including newlines. Every line belongs to exactly one block; the block sizes add up to 48,730.

How to read it: "Core" is the estimated size left in `bootstrap.md`. These targets were not drafted, only estimated per block, so plan for about 15% more. "Needs": Q quick-win, H hotfix, F feature, A architecture-change. tiny-fix leaves at §0. A DUPLICATE or ENFORCED entry names the place I opened to check it; anything not checked says UNVERIFIED. "Loaded" means the agent already has that text when bootstrap runs. Quotes in RULE rows are proposed short forms (25 words or fewer), not the present wording.

## 1. Blocks

| Lines | Block | Chars | Class | Needs | Action | Core | Other file | Quote / where else / condition |
|---|---|---:|---|---|---|---:|---|---|
| 1-7 | Frontmatter | 136 | RULE | QHFA | keep | 130 | - | Structural; workflow metadata. |
| 8-11 | Title + state machine pointer | 85 | RULE | QHFA | keep | 70 | - | "Canonical state & transitions: Ref: .agent/rules/state_machine.md". For a quick-win on a non-Claude platform this pointer is the only route to the auth escalation rule. |
| 12-15 | Governance Boundary Reminder | 464 | DUPLICATE | QHFA | delete | 0 | - | AGENTS.md §Core Directives, "Governance Boundary" (loaded). Same effect; only the clause "MUST NOT cite these rules to refuse" is extra. |
| 16-19 | §0 heading, first match wins | 237 | RULE | QHFA | shorten | 110 | - | "Before loading any context, classify with this table; first match wins." |
| 20-21 | §0 table header | 36 | RULE | QHFA | keep | 52 | - | Structural. `\| IF the task` is pinned. |
| 22-22 | §0 supply-chain row | 310 | RULE | QHFA | keep | 380 | - | "Installer/updater source selection or provenance logic: minimum hotfix; docs-only exempt." Also in state_machine.md §Classification Escalation Rules and guardrails §10.4, neither loaded yet. Nine tokens and the first-row position are pinned, so it cannot shrink much. |
| 23-23 | §0 backlog row | 88 | RULE | QHFA | keep | 85 | - | "Modifies docs/specs/_product-backlog.md: route to /spec-intake." Also guardrails §10.3, not loaded here. |
| 24-24 | §0 specs/architecture row | 106 | DUPLICATE | QHFA | shorten (merge with 26-27) | 60 | - | AGENTS.md §Runtime v1 rule 2 exclusions (loaded). Table tokens pinned by the 4-way mirror test. |
| 25-25 | §0 governance files row | 218 | DUPLICATE | QHFA | shorten | 190 | - | AGENTS.md rule 2 (loaded), plus one unique clause to keep: "read engineering_guardrails.md §13 before editing". |
| 26-27 | §0 templates/validate + frozen rows | 215 | DUPLICATE | QHFA | shorten (merge with 24) | 130 | - | AGENTS.md §Runtime v1 rule 2 (loaded). |
| 28-28 | §0 tiny-fix row + misclassification checkpoint | 510 | RULE | QHFA | shorten | 330 | - | "<3 files per PR, non-semantic, no ADR applies_to match: tiny-fix. Turns semantic, crosses modules, or reaches 3 files: stop, escalate, create Work Log." AGENTS.md rule 2 has only the first half; PR-scope counting, the ADR glob and the checkpoint are unique. |
| 29-30 | §0 unclear-scope row | 84 | HOWTO | QHFA | shorten | 45 | - | Fall-through row. |
| 31-32 | TOKEN LEAK BLOCK | 558 | DUPLICATE | Q | shorten | 120 | - | AGENTS.md §Core Directives "tiny-fix and quick-win skip it" (loaded); guardrails §Reading Mode. Unique: the §13 exemption, for which guardrails points back here. |
| 33-58 | §0b Reading Mode Table | 1921 | DUPLICATE | QHFA | delete | 0 | - | Restates the SCOPE comments and "ONLY" labels of this same file; footnote 1 restates lines 62-64. In the recorded trial (12 Haiku runs, backlog #231) the file was read whole in one call, so an in-file index saved nothing. |
| 59-64 | §0a heading, who runs which check | 435 | RULE | QHFA | shorten | 120 | - | "All non-tiny-fix run the no-ADR check; only feature/architecture-change run coverage and partial-ADR checks." |
| 65-66 | §0a command | 204 | RULE | QHFA | shorten | 115 | - | "Run .agentcortex/tools/check_adr_coverage.py --paths <task-target-files>." The tool docstring documents exit codes 0/1/2. |
| 67-68 | §0a no-Python fallback | 336 | CONDITIONAL | QHFA | shorten | 130 | - | Condition: no Python. Empty or absent docs/adr/ counts as exit 2; otherwise log the skip, never fail. |
| 69-75 | §0a exit 2 (no ADR at all) | 419 | RULE | QHFA | shorten | 200 | - | "Exit 2: offer /app-init (yes/skip); record the answer; do not ask again this session." |
| 76-81 | §0a exit 1 (no covering ADR) | 739 | CONDITIONAL | FA | shorten | 300 | - | Condition: feature/architecture-change. A missing record is caught by validate.sh:1916, reported at :2038 (WARN). |
| 82-83 | §0a exit 0 (covered) | 163 | RULE | FA | shorten + fix | 130 | - | "Write covering ADRs to ## External References." DEFECT 1 below: this path satisfies nothing the validator looks for. |
| 84-85 | §0a why coverage, not existence | 294 | RATIONALE | - | delete | 0 | - | Already in the check_adr_coverage.py docstring. |
| 86-87 | §0a cost note | 231 | RATIONALE | - | delete | 0 | - | Cost claim. |
| 88-92 | §0a partial-ADR escalation | 482 | CONDITIONAL | FA | shorten | 190 | - | Condition: feature/architecture-change and the covering ADR has [TBD]. The flow is app-init.md §8. |
| 93-96 | §0a user-initiated /app-init | 259 | DUPLICATE | QHFA | delete | 0 | - | routing.md §1 Architecture & Setup; app-init.md §9. AGENTS.md rule 1 sends intent lookup to routing.md. UNVERIFIED that every agent opens it. |
| 97-100 | §1 heading + read SSoT | 98 | DUPLICATE | QHFA | shorten | 95 | - | AGENTS.md §vNext Init Read (loaded). Keep one line so the order stays visible. |
| 101-101 | Legacy detection | 287 | CONDITIONAL | QHFA | shorten | 120 | - | Condition: current_state.md missing and docs/context.md or agent/ exists. Recommend guides/migration.md. |
| 102-103 | Cross-branch awareness, archive index | 506 | RULE | QHFA | shorten | 240 | - | "If a recent ship overlaps your module, search archive/INDEX.jsonl (else INDEX.md); open only matching logs." Backlog #251 asks for "search", not "read" (138 KB). |
| 104-104 | SSoT repair through the guard | 144 | DUPLICATE | QHFA | delete | 0 | - | AGENTS.md "Non-ship SSoT write exceptions", /bootstrap item, and §Write Isolation (loaded). Same effect. |
| 105-106 | ADR auto-discovery advisory | 324 | DUPLICATE | FA | delete | 0 | - | §0a ran on the same tasks and prints covering ADRs (stdout) or declared ADRs (stderr). Differs: this also lists ADRs that do not cover the task. Advisory only. |
| 107-112 | §1a Load Override Layer | 1235 | CONDITIONAL | QHFA | shorten | 430 | - | Condition: AGENTS.override.md at project root or in ~/.agentcortex/. Full contract: guides/doc-governance.md §Override Layer (shipped, not loaded). Core keeps both paths and order, the sections an override cannot touch, the log line. Phrase pinned. |
| 113-114 | §1b presence check | 440 | RULE | QHFA | shorten | 260 | - | "Load Downstream Capabilities if the configured file exists; absent: record `Downstream-Capabilities: none`, read nothing." |
| 115-115 | §1b untrusted data | 303 | DUPLICATE | QHFA | move to extensions | 0 | extensions 130 | AGENTS.md §Untrusted Tool Output (loaded). Unique: collapse line breaks and control characters before echoing a free-text field. |
| 116-116 | §1b malformed file | 229 | CONDITIONAL | QHFA | move to extensions | 0 | extensions 110 | Condition: file exists but does not parse. Warn once, skip all of it. The validator rejects it too; the runtime skip is agent discipline. |
| 117-117 | §1b gate cap | 518 | ENFORCED | QHFA | move to extensions, one line | 0 | extensions 160 | validate_downstream_capabilities.py: custom-* (:260), on-match (:264), forbidden keys (_forbidden :225); called at validate.sh:692. It checks the file, not what the agent does, so keep "do not honor a declaration that violates the schema". |
| 118-118 | §1b bind: skills, subagent_policy, trackers, knowledge_sources | 1544 | CONDITIONAL | QHFA | move to extensions / kb | 0 | extensions 430, kb 650 | Condition: the file declares each block. subagent_policy meaning is also in routing.md §3b. The KB part mostly repeats guides/connecting-a-knowledge-base.md (shipped). DEFECT 5 below. |
| 119-119 | §1b record line | 513 | CONDITIONAL | QHFA | move to kb | 0 | kb 420 | Condition: file exists. Backlog #251 adds: record kb_version only if it matches ^[0-9a-f]{12}$. |
| 120-120 | §1b Read-Once | 162 | DUPLICATE | QHFA | delete | 0 | - | AGENTS.md §Core Directives, Read-Once Discipline (loaded). |
| 121-122 | §1.2 read/create Work Log | 237 | DUPLICATE | QHFA | shorten | 110 | - | AGENTS.md §Work Log Resolution (loaded). Unique: store the raw branch string in `Branch:`. |
| 123-128 | Key normalization algorithm | 494 | RULE | QHFA | shorten | 215 | - | "Chars outside [a-zA-Z0-9._-] become -, collapse runs, strip leading/trailing - and ., lowercase, truncate to 100." AGENTS.md says only "replace / with -". validate.sh:1236-1246 recomputes the key, but a mismatch raises nothing: it silently turns current-branch FAILs into WARNs. |
| 129-129 | Normalization examples | 143 | HOWTO | - | delete | 0 | - | - |
| 130-130 | Recoverable missing log | 920 | CONDITIONAL | QHFA | shorten + move to resume | 150 | resume 330 | Condition: no active log. AGENTS.md says missing logs are recoverable, not where to look. Core keeps "try <owner>-<key>.md, then the archive root, before creating". |
| 131-139 | Existing-log branch check | 1680 | CONDITIONAL | QHFA | move to resume | 0 | resume 850 | Condition: the Work Log exists. Next-phase answers follow from state_machine.md. Unique: do not re-bootstrap from handoff; a different owner defers to the lock verdict and uses <owner>-<key>.md; append missing sections to old logs. |
| 140-142 | Lessons / Known Risk / Decisions on resume | 692 | CONDITIONAL | QHFA | move to resume | 0 | resume 330 | Condition: the log has those blocks. The Decisions confirmation is a trust control. decide.md §4 differs in effect: it says do not re-evaluate settled decisions and asks for no confirmation. |
| 143-145 | §1.2a spec scope | 254 | RULE | QHFA | shorten | 160 | - | "Read only specs the Spec Index maps to this task; never scan docs/specs/." AGENTS.md bans blind scans of .agentcortex/context/, so this is wider. |
| 146-146 | Do not open Shipped specs | 209 | RULE | QHFA | shorten | 130 | - | "Do not open [Shipped] specs except to trace a specific past bug." guardrails §4.2 says they are not authoritative, not that they stay closed. |
| 147-147 | [MERGE-PROPOSED] tag | 234 | RULE | QHFA | delete | 0 | - | "Surface MERGE-PROPOSED specs before starting." Dead rule: git grep finds the tag on this line only, so nothing writes it. |
| 148-148 | Ask one clarifying question | 72 | HOWTO | QHFA | delete | 0 | - | Judgement; guardrails §9.2 covers vague input. |
| 149-151 | Shipped spec, use Domain Doc L1 | 402 | DUPLICATE | QHFA | shorten | 90 | - | guardrails §4.2 "Shipped Status" (loaded for hotfix/feature/architecture-change, not quick-win). |
| 152-155 | §1.2b domain docs: presence, primary_domain | 317 | CONDITIONAL | FA | shorten | 190 | - | Condition: feature/architecture-change AND docs/architecture/ exists. test_deploy_tiering.py:1212 protects its absence meaning zero reads. |
| 156-156 | Primary Domain Snapshot | 250 | CONDITIONAL | FA | shorten | 130 | - | Condition: feature/architecture-change. ship.md:226-231 reads it and can fail the ship gate. Phrase pinned. |
| 157-157 | L1 contract (living + domain) | 439 | CONDITIONAL | FA | shorten | 190 | - | Condition: as 152. validate.sh:1017 WARNs on bad L1 files; the reading limit itself is honor-system. Two strings pinned. |
| 158-158 | Domain doc backfill prompt | 341 | CONDITIONAL | FA | shorten | 150 | - | Condition: as 152, and no L1 yet. |
| 159-159 | Partial adoption advisory | 282 | CONDITIONAL | FA | shorten to one line | 110 | - | validate.sh:1002 reports the same condition repo-wide (WARN). Phrase pinned. |
| 160-161 | SSoT Sequence record | 212 | RULE | QHFA | keep, move out of 2b | 95 | - | "Record `SSoT Sequence: <Update Sequence>` in the Work Log header." DEFECT 3 below. |
| 162-164 | §1.3 private scan, research notes | 736 | CONDITIONAL | QHFA | shorten | 230 | - | Condition: .agentcortex/context/private/ exists. "Offer to resume any research-*.md" has no other reader; research.md §Persist Before Browse only writes the note. |
| 165-167 | §1.4 migration | 248 | CONDITIONAL | QHFA | shorten | 120 | - | Condition: migration task. guides/migration.md:46,50,89 holds the plan and the confirm-before-move rule; keep "confirm before any move" in the pointer. |
| 168-175 | §1.5 backlog detection | 299 | CONDITIONAL | QHFA | shorten | 190 | - | Condition: docs/specs/_product-backlog.md exists. Read the Feature Inventory only; report one progress line. |
| 176-177 | Backlog continuation route | 127 | DUPLICATE | QHFA | shorten | 80 | - | routing.md §1 Spec & Intake "next feature". Differs: this fires on a matching pending row without the user saying it. |
| 178-178 | Pending -> In Progress | 243 | DUPLICATE | QHFA | shorten | 85 | - | AGENTS.md §Write Isolation (loaded) names the advance and cites "bootstrap.md §1 step 5". Unique: Pending -> Shipped directly is invalid (validate.sh:2847 checks the enum only). |
| 179-181 | Kind and Priority | 691 | DUPLICATE | QHFA | shorten to pointer | 95 | spec-intake 170 | spec-intake.md §2b step 1 and §6 Column Reference (not loaded). Unique, move there: the precedence order, and "a quick-win from a review stays review-finding". |
| 182-187 | Label cluster check | 1086 | CONDITIONAL | Q | shorten to pointer | 140 | - | Condition: quick-win AND the backlog has a Labels column. Prompt and suppression rules: spec-intake.md §2b/§2a; threshold: config.yaml cluster.threshold. |
| 188-188 | No backlog: skip | 43 | HOWTO | - | delete | 0 | - | - |
| 189-192 | §1.6 raw material before bootstrap | 537 | RULE | QHFA | shorten | 230 | - | "Frozen external spec exists: use it, skip spec generation. Otherwise finish /spec-intake before continuing." AGENTS.md Spec Intake Gate covers multi-feature input only. |
| 193-193 | External authority rule | 613 | RULE | QHFA | shorten | 270 | - | "Substantial external material with requirements is /spec-intake input even if called background context; it never overrides a Domain Doc L1." Two phrases pinned. |
| 194-194 | Orphaned raw intake recovery | 402 | CONDITIONAL | QHFA | shorten + move to spec-intake | 95 | spec-intake 160 | Condition: _raw-intake.md exists without a backlog or frozen spec. Differs from spec-intake.md §1a, which archives an existing raw file instead of resuming it. Keep the trigger in core. |
| 195-196 | Burden of organization on the AI | 189 | DUPLICATE | QHFA | delete | 0 | - | spec-intake.md Hard Rule 1; matters only inside spec-intake. |
| 197-198 | §1.7 classify per guardrails | 51 | RULE | QHFA | EXPAND | 430 | - | "Classify by the guardrails §10.1 escalation triggers." DEFECT 4 below. Put the seven §10.1 triggers and the auth-logic -> hotfix rule here. |
| 199-200 | Write Path Guard | 290 | DUPLICATE | QHFA | shorten | 110 | - | guardrails §5, a conditional section not loaded until /implement and never by quick-win. |
| 201-203 | Tier list: tiny-fix | 69 | DUPLICATE | QHFA | delete | 0 | - | §0 has already exited. |
| 204-204 | Tier: quick-win | 180 | ENFORCED | Q | shorten | 150 | - | validate.sh:1640,1647 FAILs a shipped quick-win without bootstrap + plan + implement receipts. |
| 205-205 | Quick-win Confidence Gate | 153 | DUPLICATE | Q | shorten | 85 | - | plan.md §Expected Output "Confidence field"; implement.md §Pre-Execution step 4 (both loaded later). guardrails §Reading Mode names bootstrap.md as its quick-win home. |
| 206-206 | Quick-win Bug Fix Protocol | 136 | RULE | Q | keep | 125 | - | "Reproduce first (MFR); 2 failed patches: stop, defer to user." guardrails §8.1 is off-limits to quick-win. |
| 207-207 | Quick-win Doc Integrity | 134 | RULE | Q | keep | 95 | - | "If an existing spec covers the area, update it." guardrails §10.4 is off-limits to quick-win. |
| 208-211 | Tiers: feature, architecture-change, hotfix | 370 | DUPLICATE | HFA | shorten | 150 | - | guardrails §10.2 (loaded). Unique: create the Work Log before planning (plan.md gate field `worklog_exists` checks it). |
| 212-227 | §2 header field list | 1262 | DUPLICATE | QHFA | shorten + fix | 420 | - | templates/worklog.md §Header, if opened to create the log. Keep: Owner = git config user.name, else session id; Guardrails Mode mapping; Current Phase. DEFECT 2 below. |
| 228-243 | §2 Session Info and Drift Log block | 498 | DUPLICATE | QHFA | shorten | 170 | - | templates/worklog.md §Session Info. Unique here: `Guardrails loaded:` (validate.sh:1991 WARN for hotfix/feature/architecture-change) and `Override:`. No reader found for the three Drift Log seed lines. |
| 244-275 | §2 runtime sections block | 726 | DUPLICATE | QHFA | shorten + fix | 260 | - | templates/worklog.md has every section; AGENTS.md §Work Log Contract (loaded). Keep the verbatim user request and the receipt line. DEFECT 6 below. `## Gate Evidence` pinned. |
| 276-279 | §2a lock intro | 579 | DUPLICATE | QHFA | shorten | 120 | - | shared-contracts.md §Phase-Entry Lock. Its phase list omits bootstrap, so core must say "acquire the lock now". |
| 280-291 | §2a lock command | 331 | DUPLICATE | QHFA | shorten | 190 | - | Same command in shared-contracts.md. Tool path + "ensure" pinned in this file. |
| 292-293 | §2a helper semantics | 649 | DUPLICATE | QHFA | shorten | 130 | - | shared-contracts.md, exit codes 0/2/3 (more precise there). Keep "exit 2 = Gate FAIL, stop". |
| 294-295 | §2a pid note | 267 | RATIONALE | - | delete | 0 | - | Explains why the command omits --pid; it already does. |
| 296-303 | §2a manual fallback | 853 | CONDITIONAL | QHFA | move to resume | 0 | resume 330 | Condition: no Python AND another session holds a lock. shared-contracts.md points here by name. |
| 304-305 | §2a on phase transitions | 306 | DUPLICATE | QHFA | delete | 0 | - | shared-contracts.md §Phase-Entry Lock, loaded at every later phase entry. |
| 306-315 | §2b phase tracking fields | 663 | DUPLICATE | QHFA | delete | 0 | - | The Phase Verification line in plan/implement/review/test/handoff/ship, and implement.md "Checkpoint SHA". All six opened. |
| 316-322 | §2b phase verification steps | 516 | DUPLICATE | QHFA | delete | 0 | - | Same six lines: read, verify, STOP if illegal, update. Lost: only the exact message text. validate.sh:881-900 checks all six carry it. Repoint their "per bootstrap §2b" to state_machine.md. |
| 323-324 | §2b bootstrap exemption | 333 | RULE | QHFA | move to resume | 0 | resume 90 | "Bootstrap never blocks on transition legality; any Current Phase is a valid start." |
| 325-326 | §2b session caching | 432 | RULE | QHFA | delete | 0 | - | "Within one conversation, in-memory phase may replace re-reading the header; still write it." A permission; the six workflows say to read the header, so deleting it only makes behaviour stricter. |
| 327-330 | §3 compact block note | 374 | DUPLICATE | QHFA | delete | 0 | - | shared-contracts.md §Phase Output Compression, /bootstrap line. AGENTS.md does not list bootstrap among the phases that load it, so keep the template itself. |
| 331-343 | §3 chat template | 383 | RULE | QHFA | keep | 400 | - | "Reply with this block only: ≤10 lines quick-win, ≤15 feature/architecture." |
| 344-345 | §3 everything below goes to the log | 309 | RATIONALE | - | delete | 0 | - | - |
| 346-349 | §3.6 intro | 795 | RULE | QHFA | shorten | 230 | - | "Record matches in Recommended Skills; read no skill metadata now." One sentence pinned word for word. |
| 350-357 | §3.6 mandatory skills | 543 | RULE | QHFA | keep, trim | 430 | - | "Activate these three when their condition holds." The red-team row can point to the SKILL.md matrix, which review.md:149 and test.md:95 read anyway. |
| 358-368 | §3.6 scope-detected skills (7 rows) | 1117 | RULE | QHFA | keep, trim | 1010 | - | "Activate when the task touches the domain, for the listed classifications." Quick-win can match only auth-security and doc-lookup (~600 chars are for others); the ≥10-row test wants the table in one place. |
| 369-370 | §3.6 kb-consult row | 1431 | CONDITIONAL | QHFA | shorten + move to kb | 230 | kb 1450 | Condition: knowledge_sources declared AND task in a KB-routed domain. AGENTS.md §vNext sends plain tasks to this row too, so a small file makes that path cheaper as well. `kb-consult` pinned. |
| 371-378 | §3.6 complexity skills | 500 | CONDITIONAL | FA | keep, trim | 390 | - | Condition: feature/architecture-change. implement.md §Pre-Execution step 5 re-detects the same three from the plan. Kept because of the ≥10-row test. |
| 379-379 | §3.6 recommend all | 143 | DUPLICATE | QHFA | shorten | 60 | - | AGENTS.md §Skill Safety item 4 "recommend ALL matching skills" (loaded). No support found for "4-8 skills"; drop it. |
| 380-381 | §3.6 conflict pass | 335 | CONDITIONAL | FA | shorten | 150 | - | skill_conflict_matrix.md has two rows, both needing dispatching-parallel-agents (feature/architecture-change only). Read it only when that skill is chosen; the preferences file covers force-pins. |
| 382-403 | §3.6a user skill preferences | 3015 | CONDITIONAL | QHFA | move to extensions | 130 | extensions 1150 | Condition: context/private/user-preferences.yaml exists. templates/user-preferences.yaml and routing.md §4 rule 7 cover pin/force/protected. Unique: ask on a full conflict, pin beats disable, provenance tags. |
| 404-407 | §3.7 intro | 279 | DUPLICATE | - | delete | 0 | - | AGENTS.md §Work Log Contract (loaded). |
| 408-411 | §3.7 Context Read Receipt | 267 | RULE | QHFA | delete | 0 | - | "Log what was read: SSoT date, Work Log status, spec scope." The chat `Read:` line carries the first two; add spec scope to it. No reader found for the log copy. |
| 412-412 | §3.7 Read Plan | 212 | DUPLICATE | QHFA | delete | 0 | - | guides/context-budget.md §At Bootstrap (not loaded). No validator, test or workflow reads it. |
| 413-420 | §3.7 next step map | 1104 | RULE | QHFA | shorten | 420 | - | "quick-win: /plan. No frozen spec: /brainstorm first (skip = log), then /spec; architecture-change adds an ADR. hotfix: /research, /plan." Phase order repeats state_machine.md; brainstorm-first with a logged skip is unique. |
| 421-426 | §4 hard checkpoints | 424 | DUPLICATE | QHFA | delete | 0 | - | AGENTS.md §Classification Freeze and §Delivery Gates (loaded). Same effect. |
| 427-431 | §5 hard gate | 184 | DUPLICATE | QHFA | delete | 0 | - | §1.2 of this file; plan.md gate field `worklog_exists`. |
| 432-440 | §5b sequence check before ship/handoff | 476 | RULE | QHFA | move to ship.md and handoff.md | 0 | ship+handoff 250 | "Before /ship or /handoff, compare Update Sequence with the logged value; warn if different." DEFECT 3 below. ship.md:175 Ship Guard is stronger (asks for confirmation) but names no value to compare. |
| 441-447 | §6 hard stop | 816 | DUPLICATE | QHFA | shorten | 120 | - | AGENTS.md §Runtime v1 rules 3, 6, 7 (loaded); .claude/commands/bootstrap.md. Keep one line: "No code in bootstrap; continue only if the user asked for the next phase, else stop." |

## 2. Totals

| Class | Blocks | Chars today | Share | Left in core |
|---|---:|---:|---:|---:|
| RULE | 32 | 11,893 | 24% | 6,462 |
| DUPLICATE | 38 | 15,505 | 32% | 2,870 |
| ENFORCED | 2 | 698 | 1% | 150 |
| RATIONALE | 4 | 1,101 | 2% | 0 |
| HOWTO | 4 | 342 | 1% | 45 |
| CONDITIONAL | 26 | 19,191 | 39% | 3,765 |
| Total | 106 | 48,730 | 100% | 13,292 |

Deleted outright: 8,782 characters. Blocks that only feature, architecture-change or hotfix need: 4,542 characters today, 2,080 after shortening.

## 3. What a quick-win needs at minimum

About 10,600 of the 48,730 characters (allow 12,000 once drafted), roughly 2,700-3,000 tokens at the repo's own characters / 4 estimate, against 12,200 today:

1. §0 classification table with the misclassification checkpoint, and "do not read the guardrails, except §13 for governance edits".
2. The no-ADR check (exit 2 only).
3. Read SSoT; load an override file if present; presence check for downstream capabilities.
4. Work Log: key rule, create or resume, header, verbatim request, bootstrap receipt, lock.
5. Spec scope, private notes, backlog row, raw-material rule: one line each.
6. Classification triggers (today missing, defect 4), and the quick-win rules: Confidence, reproduce first / 2 strikes, update an existing spec, required receipts.
7. Skill rows that can match a quick-win: systematic-debugging, karpathy-principles, auth-security, doc-lookup, kb-consult.
8. Chat template, "Next: /plan", no code in bootstrap.

## 4. Proposed split

| File | Read when | Est. chars |
|---|---|---:|
| `.agent/workflows/bootstrap.md` | every non-tiny-fix task | 13,300 (plan for 15,000) |
| `.agent/workflows/bootstrap-resume.md` | a Work Log, live or archived, already exists; or no Python and a lock is held | 1,930 |
| `.agent/workflows/kb-consult.md` | `knowledge_sources` is declared and the task is in a KB-routed domain, on any entry | 2,520 |
| `.agent/workflows/bootstrap-extensions.md` | `downstream-capabilities.yaml` or `user-preferences.yaml` exists | 1,980 |
| existing `spec-intake.md` | Kind/Priority precedence, orphan recovery | +330 |
| existing `ship.md` and `handoff.md` | §5b sequence check | +250 |

A project that uses everything and resumes a log would read about 19,700 characters, still 60% less than today.

- **Do not split by classification.** After trimming, the text only feature, architecture-change or hotfix need is about 2,080 characters, plus about 600 of skill rows. A separate feature file would cost another read to save that, and would break six pinned strings. The gain comes from deleting and from splitting by "does this file exist".
- An in-file reading index does not help: agents read the file whole (backlog #231, 12 runs).
- `deploy.sh:971` copies every `.agent/workflows/*.md`, so new files ship by themselves. `check_command_sync.py` uses a fixed command list, so a non-command file needs no stub (`shared-contracts.md` is the precedent).
- Do not move text into `shared-contracts.md` or `AGENTS.md`: both have growth ratchets (`test_shared_contracts_size_ratchet.py`: 7,052 of 7,306 characters used; `test_directive_count_ratchet.py`).

## 5. Ten riskiest cuts, worst first

1. **kb-consult row (369) and KB binding (118-119) become a pointer.** Haiku already ignored a declared KB in all 6 framework runs, including `/bootstrap` ones (`docs/reviews/2026-10-18-release-sim.md:64`). One more hop could lower the rate further, or a shorter core could raise it. Must be measured. Keep the trigger as an instruction naming the file, not as background.
2. **Create the Work Log from the template instead of the inline sample (212-275).** A model that writes the log from memory gets the receipt format wrong, and that is a validator FAIL. Keep the receipt line verbatim in core.
3. **Tiny-fix row (28).** A looser wording lets semantic or 3-file changes leave governance entirely. Keep PR scope, the ADR glob and the stop-and-escalate clause.
4. **Quick-win rules (205-207).** This file is their only readable home for a quick-win. Losing "2 failed patches: stop" or "update the existing spec" would go unnoticed.
5. **Resume rules (130-142).** Unique behaviour: look for the owner-prefixed log and the archive before creating one, confirm inherited decisions with the user, do not re-bootstrap from handoff. The core trigger must fire before a new log is written.
6. **External authority rule (193) and raw-material rule (189-192).** Models tend to treat a pasted PRD as background. Keep the "even if called background context" clause.
7. **Lock semantics (276-303).** Without "exit 2 = Gate FAIL", an agent may continue or delete the lock. The full text loads only at `/plan`, after bootstrap has written the log.
8. **§5b sequence check (432-440).** Deleting it before ship.md and handoff.md carry it removes the only place that says to compare the two numbers. Do both in one change.
9. **Next-step map (413-420).** "/brainstorm first, log a skip" is stated as a step only here; plan.md has an advisory only.
10. **Gate cap and untrusted-data lines (115-117), and the override exclusions (109).** Security text. Keep in core that an override cannot relax gates, and keep the cap lines at the top of the extensions file.

Lower risk than they look: §0b, §2b and §4-§6. I opened each other location and the effect is the same.

## 6. Defects found while checking

Fix these in the same change; copying the present text would carry them over.

1. **A covered ADR check produces a warning (82-83).** The validator (`validate.sh:1916`) looks for words such as "ADR ... coverage". I ran its pattern on the tool's own `covered_by:ADR-...` output, on an ADR reference line and on "App-init skipped by user": none match, so a compliant log is reported as undocumented. The two "skipped" texts do match.
2. **`Checkpoint SHA: N/A` is rejected (224).** I ran `_acx_check_sha_field`: `N/A` gives 1 violation, `none` gives 0. The template already uses `none`.
3. **The SSoT Sequence is recorded only for feature/architecture-change (inside step 2b)**, but §0b makes the later comparison REQUIRED for quick-win and hotfix. Neither ship.md nor handoff.md mentions the comparison.
4. **A quick-win is told to classify "per engineering_guardrails.md" (197), a file line 31 forbids it to read.** The auth-logic -> hotfix escalation is also absent here. It is in state_machine.md, which only the Claude command stub orders the agent to read.
5. **"Detail: ADR-009 + docs/specs/k*seam*.md" (118, 369) is not in the deploy manifest**, so downstream it points at nothing. The adopter guide `.agentcortex/docs/guides/connecting-a-knowledge-base.md` is shipped.
6. **The Phase Summary sample (267) has no sentinel**, which `validate.sh:1726` counts and `:1974` WARNs about; the template says to include it.
7. **`[MERGE-PROPOSED]` (147)** is written by nothing.

Stale pointers elsewhere: `context-budget.md:36` ("bootstrap.md §7"), `repo-gotchas.md:254` ("bootstrap.md:363"), `validate.sh:881` ("bootstrap §2a", means §2b).

## 7. What pins the text

### Strings that must stay in bootstrap.md, or the check must change

| String or property | validate.sh | validate.ps1 |
|---|---|---|
| `Load Override Layer` | 663 | 832 |
| `Load Downstream Capabilities` | 671 | 834 |
| `kb-consult` | 679 | 836 |
| `<worklog-key>` present, old branch-name path absent | 779 | 765, 781 |
| `Recommended Skills` | 841 | 830 |
| `## Gate Evidence` | 905 | 925 |
| `Partial adoption advisory` | 915 | 927 |
| `status: living` | 920 | 928 |
| ``BOTH `status: living` and `domain:` `` (no space before the last backtick) | 925 | 929 |
| `External authority rule` | 930 | 930 |
| `background context` | 935 | 931 |
| `Primary Domain Snapshot` | 940 | 932 |
| file exists; Claude stub exists | 229; 271 | 314; 356 |

If kb-consult becomes a pointer, the `kb-consult` check would still pass on the pointer alone. Add a check on the new file, in both validators (`test_validator_twin_parity.py`, `validator_native_baseline.json`).

### Tests

- `tests/guard/test_classification_escalation.py:186-233`: nine supply-chain tokens; that row is the first data row and comes before any quick-win row; rows start with `| modifies `.
- `tests/guard/test_classification_escalation.py:264-277`: `| IF the task` table lists all nine governance tokens (list at :31-41).
- `tests/guard/test_bootstrap_phase_column.py:18-52`: at least 10 skill rows in this file, Phases column equal to skill metadata, `plan` for database-design and auth-security.
- `.agentcortex/tests/test_skill_notes_contract.py:167-169`: the sentence "embedded rule table is the canonical low-token trigger source".
- `tests/guard/test_worklog_lock_recovery.py:320-323`: `.agentcortex/tools/recover_worklog_lock.py ensure` and `Drift Log`.
- `tests/ci/test_deploy_tiering.py:1246`: `Load Override Layer`. `:1032`: every tool named in any workflow file must be deployed (new files included).
- `tests/guard/test_vbc_retirement.py:92`: the retired skill name must stay absent.
- `tests/ci/test_worklog_section_naming.py:90`: file name present; no `## Risks` heading in any workflow file.
- `tests/ci/fixtures/deploy_manifest_golden.txt:15`: add a line per new file.
- `.agentcortex/tests/test_lifecycle_token_consumption.py:439, 503`: upper limits 30,000 and 346,000. Today 28,726 and 345,390. Lower them after the cut.
- `.agentcortex/tests/test_lifecycle_skill_activation.py:25-46`: a hand-copied skill table; it does not read this file, so it will not notice a change.

### Metadata and tools

- `.agentcortex/tools/analyze_token_lifecycle.py:29-38` counts `bootstrap.md` only. Text moved to new files disappears from the numbers and the saving looks larger than it is; add the new files or report them separately.
- `.agentcortex/metadata/lifecycle-baseline.json`: re-baseline after the cut.
- `.agentcortex/metadata/trigger-registry.yaml`: 11 anchors `bootstrap.md#3.6`, mirrored in 10 `.agent/skills/*` files and their `openai.yaml`. `validate_trigger_metadata.py:87,96` compares the strings with each other and does not check that §3.6 exists. Keep the number 3.6.
- `trigger-compact-index.json`: the bootstrap entry has no content hash, so editing bootstrap.md does not make it stale; editing AGENTS.md does (repo-gotchas §9 says both).
- `trigger-registry.yaml:10` and `trigger_runtime_core.py:60`: need the path only.

### Prose that cites section numbers (nothing checks these)

- `AGENTS.md` lines 34 (§3.6), 39 (§1 step 5), 98-99 (§3.6), 117 (§1a).
- `engineering_guardrails.md:10` (§0, §1 tiers); `state_machine.md:31` and `implement.md:147` (§0-§3).
- §2b: `plan.md:33`, `implement.md:10`, `review.md:10`, `test.md:10`, `handoff.md:23`, `ship.md:14`.
- `shared-contracts.md:34` (§2a); `routing.md:67, 155, 165, 173` (§3.7, §1b, §0, §3.6a); `app-init.md:269, 275, 287` (§1, §0a).
- `config.yaml:80, 101, 116`; `doc-governance.md:58, 62, 66` (§1a); `connecting-a-knowledge-base.md:152, 186` (§1b); `templates/user-preferences.yaml:6` (§3.6a).
- Line-number citations `bootstrap.md:123-131`: `validate.sh:1236`, `validate.ps1:1335`, `test_validator_false_positives.py:1642`.
- ADR-004, ADR-007 and ADR-009 name §1a, §1b and §3.6 as the load points. Keeping a load step at those numbers satisfies ADR-004 and ADR-007 as written; ADR-009's surface tables name the row itself, so decide whether the move needs an amendment note.

## 8. Not verified

- Section 4 sizes are estimates; nothing was drafted.
- No model was run. Whether a pointer is followed as reliably as inline text is the main open question. Backlog #251 asks for tokens and missed obligations on the same tasks before and after.
- Whether every platform opens routing.md or templates/worklog.md in practice.
- validate.ps1 was matched by string and line, not run. No test suite was run.
