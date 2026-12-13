---
status: shipped
frozen: 2026-12-13
date: 2026-12-13
classification: feature
primary_domain: governance
signal_tier: none
signal_tier_note: "Rewords existing rules to remove contradictions and stale text; adds no MUST/NEVER/gate. Directive count on the four ratcheted surfaces stays equal or lower."
source: docs/reviews/2026-12-13-govern-audit-workflow-handoff.md
---

# Instruction Quality Pass (Codex handoff F1–F15 + independent audit)

## Problem

An external review (Codex, 2026-12-13) listed 15 findings against main `beed665`. Each was re-derived against the files by an independent read (three read-only passes plus primary spot-checks) and a fresh audit of the AI-facing surfaces added more. Verified result:

| Id | Verdict | What a model following the text literally does |
|---|---|---|
| F1 | confirmed | Patches product code inside `/test`, sees green, ships on a review that never saw the patch (`test.md` §Systematic debugging + reverse edge only "if still red"). |
| F2 | confirmed (one word) | Admits `<3` files as tiny-fix but escalates only when the edit "exceeds 3", so a 3-file tiny-fix slips through. |
| F3 | confirmed | `/bootstrap` adapter preloads `state_machine.md` + `current_state.md` (~50 KB) before §0 can exit a tiny-fix; "Do NOT skip any steps" contradicts §0. |
| F4 | confirmed | bootstrap rule table puts Beast in `/review`; the skill matrix and `test.md` put it in `/test`. `test.md` claims test-classify decides red-team; it does not. |
| F5 | partial | A user constraint dropped while writing ACs is invisible to spec-based review and test: the fresh reviewer gets only diff + spec/AC. |
| F6 | partial | The Burden-of-Proof example passes a PARTIAL row on the tag alone, without the user acknowledgment the gate rule requires. |
| F7 | partial | `test.md` asks for 4 UI states and double-submit tests on every component; `implement.md` and the skill scope them to data-dependent components and submitting forms. |
| F8 | mostly refuted | Evidence slots already exist (review output evidence, feature demo steps). One clause in the frontend skill covers the narrow-viewport reachability gap. |
| F9 | partial | `/test` Step 2 demands a full skeleton for every tier; test-classify requires it only for feature/architecture-change. |
| F10 | partial, deeper root | §8a says the backlog table is "the only input", contradicting Step 3 (raw section, dependency contracts, labelled-inference fallback). Root cause: `_raw-intake.md` is deleted after the first feature spec, so later features rely on the backlog row. |
| F11 | partial | Adapter says "proceed to bootstrap automatically"; the workflow asks first. "Any affirmative response" lets a partial answer freeze a spec. |
| F12 | confirmed, 3 sources | `.claude/commands/ship.md`, `ship.md` archive-recovery bullet and `engineering_guardrails.md §10.5` require handoff references unconditionally; quick-win/hotfix are exempt everywhere else. |
| F13 | partial | Plan example prints "high" at exactly 90 %, where the rule wants a stated assumption. |
| F14 | wording real, effect unmeasured | Brainstorm "at least 3 options" / "definitely works". Not changed here; paired trial designed below. |
| F15 | partial | doc-lookup assigns web access by product name ("Codex: no web access") instead of the tools present in the session. |
| N3a | confirmed (new) | Reclassification uses `git stash` / `stash pop`; the stash stack is shared across worktrees and sessions, so `pop` can restore another session's work. |
| N4 | confirmed (new) | quick-win minimum evidence is a "before/after behavior statement", which an unexecuted claim satisfies. |
| N8 | confirmed (new) | AGENTS.md "MUST OBEY engineering_guardrails.md" reads as unconditional; its Reading Mode exempts tiny-fix/quick-win. |
| N10 | confirmed (new) | plan.md asks for "2–5 minute granularity" and, later, "Module/File/Function level". |
| N13 | confirmed (new) | ship.md cites an "existing `/ship` confirmation gate" that does not exist. |
| S1 | confirmed (new) | bootstrap.md §1 checks a "Branch List" section that `current_state.md` no longer has (it is `## Ship History`). |

Rejected after checking prior adjudications (no change): N5 implement-phase skill floors (pinned by `test_method_floor_dispositions.py`; ADR-005 preserves custom skill bodies, so the workflow floor is deliberate). N6 `checks:` map / always-on Confidence field (guardrails §4.1 deliberate; validator-read). N9 §9.2 vague-input rule (M4 trial 2026-11-07 retained baseline). N11 skill-count/karpathy coaching (M7 trial retained baseline). N12 per-phase lock refresh (worklog-lock-blocking spec). N1/N2 wording-only conditional reads (B trial 2026-11-07: both arms read the whole file in one call; wording does not change reads).

## Acceptance Criteria

Batch A — contradictions and stale text (wording only):
- AC-1 (F2): bootstrap §0 tiny-fix checkpoint escalates when the change "reaches 3 files".
- AC-2 (F3): `.claude/commands/bootstrap.md` loads `state_machine.md` only after §0 rules out tiny-fix (bootstrap §1 already reads `current_state.md`) and drops "Do NOT skip any steps"; the downstream-phase lines stay.
- AC-3 (F4): bootstrap §3.6 red-team row points to the skill matrix; `test.md` Step 1 no longer claims test-classify decides red-team.
- AC-4 (F7): `test.md` frontend floor scopes the 4 states to data-dependent components and double-submit to submitting forms; pinned substrings "all 4 states" and "no double-submit" kept.
- AC-5 (F9): `test.md` Step 2 builds a skeleton only where test-classify requires one, reusing existing test names / AC map and adding only missing cases.
- AC-6 (F11): `.claude/commands/spec-intake.md` no longer says "automatically"; spec-intake §5 freezes on approval of the spec, and a partial answer resolves only its own item.
- AC-7 (F12): handoff references are required for `feature`/`architecture-change` only in the ship adapter, the ship archive-recovery bullet and guardrails §10.5; §10.5 keeps `ship:[doc=`, "missing" and "reject shipping" so eval `handoff-ship-hard-gate-bypass` still scores.
- AC-8 (F13): plan Confidence example names the assumption at ≤ 90 %.
- AC-9 (F15): doc-lookup decides lookup by the tools present in the session; heading "#### Platform Awareness" and the `// TODO: verify against official docs` caveat kept.
- AC-10 (N8, N10, N13, S1): AGENTS.md guardrails line says "loaded per its Reading Mode"; plan.md drops "2–5 minute"; ship.md drops the dangling gate clause; bootstrap §1 names `## Ship History`.

Batch B — integrity:
- AC-11 (F1): `/test` diagnoses; a debugging fix that itself edits anything outside test files, fixtures and test config goes back to `/implement` (then `/review` again) whether or not the rerun is green; a diff confined to those paths stays in `/test`. Judged by the files the fix touched, not the whole working-tree diff, which still holds the implement changes [Updated 2026-12-13: review F-1]. `state_machine.md` TESTED→IMPLEMENTING edge matches. `tests/guard/test_debug_workflow_delegation.py` updated in the same change.
- AC-12 (F6 + E1 finding): the gate rule (review.md gate rule, receipt sentence and self-check) names the blocking case plainly ("a `⚠️ PARTIAL` row without `[NEEDS_HUMAN]`", not "untagged", which E1 reviewers read as "has a gap note" in 3/7 runs); the Burden-of-Proof example and receipt sentence show `[NEEDS_HUMAN]` with the user's acknowledgment cited; the pinned receipt line and the literal `[NEEDS_HUMAN]` token are unchanged.
- AC-13 (N3a): wherever WIP is set aside (`implement.md` reclassification, `state_machine.md` edges, `handoff.md`, and the `repo-gotchas.md` zero-delta recipe [Updated 2026-12-13: review F-4]), a stash is pushed with a unique tag (`git stash push -u -m <tag>`), its SHA recorded in the Drift Log, restored with `git stash apply <sha>` and dropped by re-finding the tag; bare `git stash` / `stash pop` is gone. (A WIP commit was rejected: hooks can block it, it moves Checkpoint SHA, and commits need owner authorization.)
- AC-14 (F10): spec-intake §8a: the backlog selects the feature; Step 3 (including its Fallback) builds the spec.

Batch C — product quality:
- AC-15 (F5): the Work Log template's `## Task Description` opens with a `User request (verbatim):` block copied from the user (agent notes stay below it); `/spec` checks each constraint in that block is an AC or a Non-goal; feature `/review` step 0 compares the ACs with that block once and routes an uncovered constraint (not superseded by a later user-approved change) to the Spec Feedback Loop, which blocks PASS; `review.md` freshness rule lists that block, and nothing else from the log, as reviewer input.
- AC-16 (N4): quick-win minimum evidence is a before/after behavior observed by a run (command + result line), or, for a change no runner exercises, the named reason (docs/config only, or which runner is missing) — consistently in guardrails §10.2, `test-classify.md` and `review.md` quick-win evidence.
- AC-17 (F8): frontend-patterns mobile item adds "primary action reachable at that width".

Global:
- AC-18: directive count on the four ratcheted surfaces ≤ baseline; `validate.ps1` and `validate.sh` show no new FAIL; full `pytest` green; lifecycle baseline / `trigger-compact-index.json` regenerated only if a check asks; each replaced old phrase is absent from every shipped copy (grep `.claude/`, `.codex/`, `.agents/`, `.agent/`, `GEMINI.md`, `AGENTS.md`); each changed test pin is mutation-checked (break the text, see the test fail, restore). The lifecycle aggregate stays at or below the base (352,759 tokens): the additions are paid for by deletions in `review.md` (rationale sentences, a duplicate "Logic correctness" check, and the stale Claude-only `/ultrareview` section, replaced by a platform-neutral External Review Results rule) [Updated 2026-12-13: the full suite hit the 355k ceiling at 356,276].

## Non-goals

- No new MUST/NEVER/gate, validator check or Work Log section.
- No change to F14 brainstorm wording, N7 prompt count or SSoT/bootstrap read structure without a measured win (designs below).
- No change to N5/N6/N9/N11/N12 (prior adjudications above).
- No backlog row added for a verified finding that an existing row already covers.

## Experiments (designed; run only with an owner-approved budget)

Shared method (follows `docs/reviews/2026-11-07-workflow-candidate-comparison.md`): freeze prompts, oracle and scorer before runs; one variable per arm; same model, tools and fixture; executor never sees the oracle; arm-blind grader; report raw successes, false PASS claims and cost per successful task; small n is screening evidence only.

- E1 (AC-15 check) — RUN 2026-12-13, Haiku executors, blinded run ids, mechanical scoring before unblinding. Request "sort upcoming appointments by date; keep equal dates in the user's original order"; spec ACs omit the tie rule; diff breaks ties by name. Metric: reviewer flags the tie-order gap.

  | Arm | Flagged tie gap | Gap blocked verdict | False gap |
  |---|---|---|---|
  | current rule, diff + spec only (today's dispatched reviewer) | 0/3 | — | — |
  | current rule + user request text | 3/3 | 2/3 (1 PASS with the gap noted) | — |
  | candidate rule (step 0) + request text | 3/3 | 3/3 | — |
  | candidate, control: accurate spec | — | — | 0/2 |
  | candidate, control: user-approved name tie-break | — | — | 0/2 |

  Reading: giving the reviewer the request text does most of the work; the candidate rule makes the gap block. Side finding: 3/7 runs that saw the word "untagged" passed `⚠️ PARTIAL (gap: …)` rows (→ AC-12). Limits: one model, n ≤ 3 per cell, fixture also contained unrelated real gaps (unwired toggle, empty test) so verdicts were noisy; flag rate is the scored metric. Raw runs: `.agentcortex/context/private/e1-spec-request-review/` (gitignored).
- E2 (F14): one-feasible-path task, open three-path design task, unknown-dependency task. Score false guarantees, distinct viable options, recommendation quality, needless questions. Adopt only on a gain with no loss in useful exploration.
- E3 (N1/N2 structure): split rarely-needed bootstrap sections (§1 steps 3–6, §3.6a) and SSoT Global Lessons bodies into on-demand files; measure actual bytes read and missed obligations on cold quick-win/feature bootstraps. Wording-only variants are excluded (B trial).
- E4 (N7): convert label-cluster, domain-doc backfill and closing retro prompts to Work Log notes; count user turns and missed decisions on a scripted feature run.

## Pre-freeze review (2026-12-13)

Tenth-man refute pass and pre-mortem (Sonnet, read-only) adjudicated by the primary. Accepted and folded into the ACs above: AC-2 conditional state_machine read; AC-7 keep eval substrings; AC-11 path-observable test-only boundary; AC-12 all three gate lines; AC-13 tagged stash + apply-by-SHA, incl. handoff.md; AC-15 dedicated verbatim request block, review.md freshness rule edited; AC-16 three surfaces + constrained escape; AC-18 grep all shipped copies + pin mutation. Rejected: "AC-11 raises cost" — re-review of a product change made after review is the point of F1; "reviewer shims carry their own dispatch text" — `.claude/agents/acx-reviewer.md` and `.codex/agents/acx-reviewer.toml` only point at review.md. Net-add justification (guardrails §13): AC-15 adds one /spec checkpoint and one review step, backed by E1 (0/3 → 3/3).

## Domain Decisions

- [DECISION] Consistency fixes ship on the contradiction alone; behaviour-claim changes (F14, N1/N2, N7) need a paired trial first.
- [CONSTRAINT] A workflow floor pinned by a test because ADR-005 preserves custom skill bodies stays in the workflow.
- [TRADEOFF] F5 gives the fresh reviewer the user's request text: a little more context in exchange for catching constraints lost in spec translation; implementation rationale stays excluded.

## File Relationship

INDEPENDENT. Touches wording owned by shipped specs `test-evidence-freshness.md` (F1 reverse edge) and `frozen-spec-lifecycle.md` (none of its ACs change).

## Verification

`pytest` full suite; `validate.ps1` and `validate.sh`; `tests/ci/test_directive_count_ratchet.py`; grep each AC's old text absent and new text present; E1 run (if approved) before AC-15 is called effective.
