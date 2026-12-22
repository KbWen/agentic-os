# U3.3 obligation ledger: bootstrap.md rewrite (backlog #251)

Old: `.agent/workflows/bootstrap.md` at 45612ce (48,196 bytes). New: about 24.0 KB. The 21,000-byte target was **not** met.
Tiers: T tiny-fix, Q quick-win, H hotfix, F feature, A architecture-change; "all" = QHFA. "§" is the new file unless a file is named.
Status: K kept (same words), S shortened, M moved, D deleted. "Cover" files are loaded in the same session when the rule matters.

| Obligation (old file) | Tiers | Now | St |
|---|---|---|---|
| Human decides scope; accommodate by reclassify | all+T | AGENTS.md §Core Directives, Governance Boundary | D |
| Never cite these rules to refuse a legitimate scope change | all+T | §0 (AGENTS.md does not say it) | S |
| Classify with table before loading context, first match; no guardrails read for it | all+T | §0 | S |
| Supply-chain/provenance logic: min hotfix; docs exempt | all | §0 row | K |
| Backlog file edit: /spec-intake | all | §0 | K |
| specs, architecture, templates, validate.*, frozen files: min quick-win | all | §0 (one row) | S |
| Governance files: min quick-win; read guardrails §13 before editing | all | §0 | S |
| Tiny-fix definition, PR scope, ADR glob, escalate and re-enter | T | §0 row | K |
| Unclear scope: continue | all | §0 | S |
| No guardrails for tiny/quick; sole §13 exemption | T,Q | §0 intro | S |
| Reading-mode table (which sections per tier) | all | each section states its condition | D |
| ADR check: no-ADR for all, coverage/partial only F/A, never tiny | all | §0a, §5 | S |
| Run check_adr_coverage.py; no-Python fallback; never fail bootstrap | all | §0a | S |
| Exit 2: ask (A) or report line; log it; not again | all | §0a, asks verbatim | S |
| Exit 1: ask (A) or name files (F); log it; retro-fit applies_to | F,A | §0a | S |
| Exit 0: ADRs to External References | F,A | §0a, **plus** a "covered" Drift Log line (defect 1) | S |
| Partial [TBD] escalation | F,A | §0a | S |
| "init app" intent at any time: /app-init | all | §0a | S |
| Read SSoT | all | §1 step 1 | S |
| Legacy structure warning | all | §1 (continued) | S |
| Recent-ship overlap: search archive index, open matches only | all | §1 (continued) | S |
| SSoT repair only via guard | all | AGENTS.md §vNext, /bootstrap write exception | D |
| ADR advisory "Found N ADR(s)" | F,A | §1 (continued) | S |
| Override files: order, apply, invariants refused, log, record | all | §1a; step 1 points to it, so it runs after the SSoT read and before the Work Log | M |
| Override and capability files read once | all | AGENTS.md Read-Once Discipline | D |
| Capabilities: path, absent record, untrusted, malformed skip, gate cap, role advisory | all | §1b | S |
| Bind skills (cap, clamp), subagent_policy, trackers | all | §1b | S |
| knowledge_sources: resolve, readability, UNREADABLE line, DATA only, record, WARN | all | §1b | S |
| Work Log key algorithm; raw branch stored | all | §1 step 2 (examples dropped) | S |
| Look for owner-prefixed / archived log before creating; recovery log entry | all | §1 step 2 | S |
| Existing log: resume; next command per phase; no re-bootstrap from handoff | all | §1 step 2 | S |
| Same Owner+Branch resumes (new Session appends Session Info); only another Owner gets an owner-prefixed log; no prompt, lock decides (old text forked on a new Session) | all | §1 step 2; resume order in §1 | S |
| Legacy metadata warning; append missing sections | all | §1 step 2 | S |
| Lessons, Known Risk on resume | all | §1 step 2 | S |
| Confirm inherited Decisions; never relax gates | all | §1 step 2 | K |
| Spec scope: mapped only, no scans, L1 over shipped spec | all | §1 (continued) 2a; every tier reads the L1 when an AC and the code disagree | S |
| Do not open `[Shipped]` specs | all | **reversed** by Part 3 of the spec: their ACs hold (2a, guardrails §4.2) | D |
| Surface [MERGE-PROPOSED] | all | dead: nothing writes the tag (plan U3.2 item 7) | D |
| Unsure spec applies: read Goal | all | 2a | S |
| Domain docs: presence gate, L1 contract, backfill, adoption advisory | F,A | 2b | S |
| Primary Domain Snapshot | F,A | 2b, §2 | S |
| SSoT Sequence recorded | was F,A; now all | §2 (defect 3) | M |
| Private dir scan; research notes | all | step 3 | S |
| Migration: plan, await OK | all | step 4 | S |
| Backlog: table only, progress line, route, status advance, Kind, Priority | all | step 5 under §1 (continued); step 7 sends a matching row there before classifying | M |
| Label cluster check and suppression | Q | step 5 | S |
| No backlog: skip | all | implied by the condition | D |
| Raw material: Bootstrap Lite, else spec-intake first | all | step 6 under §1 (continued); step 7 sends it there before classifying | M |
| External authority rule | all | step 6 (two example phrasings dropped) | S |
| Orphaned raw intake: ask, resume at Step 2 | all | §1 (continued) | S |
| Extract ACs yourself; never ask user to restructure | all | spec-intake.md Hard Rule 1 (loaded when intake runs) | D |
| Classify per guardrails | all | §1 step 7: triggers, tier order quick-win < hotfix < feature < architecture-change, auth logic raises only quick-win (defect 4); added after the trial, also in guardrails §10.1: something new with several rules of its own is a `feature` | S |
| specs/ADR paths; never .agentcortex/specs, adr | all | §1 end | S |
| Tier definitions; quick-win receipts | all | §1 step 7 | S |
| Quick-win Confidence Gate, Bug Fix Protocol, Doc Integrity | Q | §1 step 7, shorter; a shipped spec gets an `## Amendments` line | S |
| F/A: Work Log before planning | F,A | §1 step 7 | S |
| Header fields, Owner default, Guardrails Mode | all | §2 (Lite dropped: tiny-fix has no log) | S |
| Checkpoint SHA | all | §2, `none` (defect 2) | S |
| Session Info incl. Guardrails loaded, Override; Drift seeds | all | §2 | S |
| Runtime sections; verbatim request; bootstrap receipt; evidence placeholder | all | §2; sample Phase Summary now has the sentinel (defect 6) | S |
| Acquire lock; command; exit 2 Gate FAIL; exit 3; pid | all | §2a | S |
| No-Python manual lock checklist | all | §2a | S |
| Refresh lock each phase | all | shared-contracts.md §Phase-Entry Lock | D |
| Set Current Phase on entry; refresh Checkpoint SHA | all | §2b one line; Phase Verification line in plan/implement/review/test/handoff/ship | S |
| Verify transition, STOP if illegal | all | §2b names state_machine.md and the stop; same six lines | S |
| Exact illegal-transition message | all | none (lines say "STOP") | D |
| Bootstrap never blocks on transition | all | §2b | S |
| May trust in-memory phase (permission) | all | removed; stricter | D |
| Chat block only, line caps, details to log | all | §3; Read line now lists specs | S |
| Skill table; record; no metadata reads | all | §3.6 table unchanged except kb-consult pointer to the shipped guide (defect 5) | K |
| Recommend all; conflict pass | all | §3.6 ("4-8 skills" heuristic dropped) | S |
| Preference merge: parse, validate, pin, force ceiling, disable, protected, advisory, tags, both | all | §3.6a | S |
| Context Read Receipt, Read Plan in log | all | §3.7 | S |
| Next-step map, brainstorm-first, /decide on fork | all | §3.7 | S |
| Classification lock, no silent downgrade | all | AGENTS.md §Classification Freeze | D |
| Tiny evidence; quick-win plan + diff evidence | T,Q | AGENTS.md Runtime v1 item 2 and the §0 tiny-fix row; §1 step 7 (Plan -> Execute -> Evidence) | D |
| Create/resume Work Log before proceeding | all | §5 (now near the top) | S |
| SSoT sequence compare before ship/handoff | all | §5b | S |
| After report: continue or stop; no commit; no code | all | §6 | K |

## Unsure

- The illegal-transition message text is gone; only "STOP" remains in the phase files.
- §5b runs before `/ship`, `/handoff`, but its only home is bootstrap.md; a resumed session may not reload it. Not moved (plan asks to move it into ship.md and handoff.md).
- Deleted "tiny evidence / quick-win brief plan" relies on AGENTS.md wording, which does not say "brief plan"; validate requires the plan receipt.
- Size: `kb-consult` row, skill tables, pinned rows and verbatim asks are about a quarter of the file.
- No model was run on the new text.

## Contradictions with other files (not resolved here)

- `decide.md §4` says do not re-evaluate settled decisions; bootstrap asks when one conflicts with request, code or rule.
- `state_machine.md` auth escalation had no UI-only exemption; fixed after the independent review.
- `spec-intake.md §1a` archives an existing `_raw-intake.md`; bootstrap resumes it (kept "skip §1/§1a").
- `AGENTS.md` Work Log Resolution says only "replace / with -"; bootstrap's algorithm is wider.
