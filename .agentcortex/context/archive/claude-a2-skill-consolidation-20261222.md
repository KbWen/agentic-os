# Work Log: claude/a2-skill-consolidation

## Header

- Branch: `claude/a2-skill-consolidation`
- Classification: `feature`
- Classified by: `claude-opus-5-5`
- Frozen: `true`
- Created Date: `2026-12-22`
- Owner: `KbWen`
- Guardrails Mode: `Full`
- Current Phase: `ship`
- Diff Base SHA: `39ae59205bb383f0fb08cd71678e066c0a0667f0`
- Checkpoint SHA: `0052fec`
- Recommended Skills: `karpathy-principles, verification-before-completion`
- Primary Domain Snapshot: `skill-ecosystem`
- SSoT Sequence: `233`

---

## Session Info

- Agent: `claude-opus-5-5`
- Session: `2026-12-22 03:16 UTC`
- Platform: `claude-code`
- Guardrails loaded: §1, §2, §4, §7, §8, §10 (core) + §6 (feature), §13 (governance change)

---

## Task Description

User request (verbatim): 「從 A 批開始」 (batch A of the 2026-12-22 governance review; A2 = items 2–3: "merge skill verification-before-completion into shared-contracts 5-Gate; merge skill test-driven-development into karpathy-principles §4", split out of A1 at bootstrap as feature tier). Later: 「你自行安排推進，然後做到完吧。好好確認就對了 / 記得每次階段都要稍微說明我們獲得的好處，以及要善用subagent」; 「我沒啥意見，總之要讓專案越來越好就對了 / 需要的話可以請其他AI做一些外審」; 「測試過了就合併，然後繼續往下推進」.

Retire two first-party skills whose bodies duplicate text that is already loaded elsewhere, so the AI has one source per rule and fewer skill hops. The 2026-12-22 inventory showed the karpathy §4 target is wrong (phase entry skips §1–§4; each karpathy token costs ~16× in the lifecycle aggregate), so the TDD half targets `implement.md` instead — recorded in the spec.

---

## Phase Sequence

| Phase | Status | Entered | Notes |
|---|---|---|---|
| bootstrap | done | 2026-12-22T03:16Z | feature; primary domain skill-ecosystem |
| plan | done | 2026-12-22T03:37Z | spec frozen (owner approved in chat 2026-12-22) |
| implement | pending | — | — |
| review | pending | — | — |
| test | pending | — | — |
| handoff | pending | — | — |
| ship | pending | — | — |

---

## Phase Summary

- bootstrap: feature (≈40 files, deploy/registry/tests/eval surfaces, downstream skill retirement); primary_domain skill-ecosystem (L2 [CONSTRAINT] "Skill consolidation require separate decisions and tests"). Inventory by read-only subagent, key claims re-verified (shared-contracts.md:40 condition, karpathy SKILL.md:109-115 read note, implement.md:78-79, test_shared_contracts_size_ratchet CAP_CHARS 7306).
- plan: spec `docs/specs/retire-verification-before-completion.md` frozen 2026-12-22 (owner approved in chat; real-token measurement added at owner request). 10 steps:
  (10-step plan list moved verbatim to `.agentcortex/context/archive/work/claude-a2-skill-consolidation-20261222.md`.)
- implement→test: VBC retired into shared-contracts 5-Gate; 2 review rounds (NOT READY→PASS); full suite 1172 passed; A/B + downstream sim parity.
- handoff: Done: AC-1..9 proven, commits 2dd6d08..0052fec. In progress: none. Blockers: none. Next: /ship (SSoT via guard, backlog row for acx preload defect, L2 skill-ecosystem entry, spec status shipped, archive), PR, merge after CI check. Risks: downstream orphan (CHANGELOG documents two-way delete); token margin 610 under 346k. Refs: docs/specs/retire-verification-before-completion.md, .agent/workflows/shared-contracts.md, tests/guard/test_vbc_retirement.py. Closure: Open PR → merge when verified. ⚡ ACX
- ship: PASS; spec shipped (AC-7 wording fixed, owner-approved); L2 skill-ecosystem + governance cross-ref; backlog #249; SSoT 233→234 via guard; archive `.agentcortex/context/archive/claude-a2-skill-consolidation-20261222.md`. ⚡ ACX

---

## Gate Evidence

- Gate: bootstrap | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T03:17:41Z
- Gate: plan | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T03:37:45Z
- Gate: implement | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T04:34:45Z
- Gate: review | Verdict: NOT READY | Classification: feature | Timestamp: 2026-12-22T04:54:49Z | Findings: guard missed tiny-fix/exclusion mutations; Work Log over cap; reference.md drops tiny-fix (acx-reviewer)
- Gate: implement | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T05:04:01Z | Note: round-2 fixes for review NOT READY
- Gate: review | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T05:42:31Z | Reviewer: fresh acx-reviewer round 2 (AC-1..9 PROVEN; 5 LOW)
- Gate: test | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T06:20:26Z
- Gate: handoff | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T06:20:55Z
- Gate: ship | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T06:28:25Z

---

## External References

- Moved verbatim to `.agentcortex/context/archive/work/claude-a2-skill-consolidation-20261222.md` (compaction).

## Known Risk

- Downstream: a retired skill is orphaned, not deleted (deploy.sh `[STALE SKILL]` warning); Codex may still read the orphan body. Mitigation: orphan bodies say the same as the new canonical text, so a stale read is redundant, not contradictory.
- Token ceilings: shared-contracts.md cap 7306 chars (454 free); lifecycle aggregate ceiling 346k (≈345.4k live, ratcheted from 355k in /review). Additions must fit both.
- Rollback: single squash PR — `git revert <merge sha>` restores the skill, registry entry and tests; downstream adopters who already deleted the orphan re-receive it on the next deploy. Detection: validate/pytest red on main, or an agent claiming done without checks in /implement|/test|/ship.
- Observability: no runtime code changed; error path = validator FAIL lines and pytest output (existing sinks). Advisory check satisfied.

---

## Decisions

- Moved verbatim to archive/work (compaction): VBC line dispositions → consolidated: L2 skill-ecosystem; skill-ecosystem L1 review (no edit) → local.

## Conflict Resolution

none

---

## Skill Notes

none

---

## Drift Log

- /review round 2 fixes: guard pins tiny-fix exemption + `(not /plan, /review, /handoff)` clause + exact phase count (7 mutations red); reference.md tiny-fix; skills.yaml:45 14→13; shim "mirrors codex" restored (spec AC-5 wording — round-1 removal was a mistake); implement.md hook label "with or without Recommended Skills"; platform guide "intended to inject; not observed 2026-12-22". validate.sh + validate.ps1 fail=0.
- /review round 2 PASS; LOWs: L1 "fix is open" → backlog row at /ship; L2 baseline + L4/L5 guard hardening in /test; L3 Known Risk updated; AC-7 spec wording vs CHANGELOG two-way note → ship notes.
- Ship checks: spec-test trace AC-1/2/3/4/6 → tests/guard/test_vbc_retirement.py (Spec: header), AC-5 → validate_trigger_metadata + test_trigger_registry_format, AC-8 → test_lifecycle_token_consumption + baseline drift; AC-7 (downstream sim) and AC-9 (docs) exempt: manual/doc evidence recorded. Review Snapshot Routing: docs/reviews/2026-12-13-govern-audit-workflow-handoff.md F4/F7/F8/F9 pending → skill-ecosystem.md, unrelated to this change (adversarial mode, skill test cases, UI eval, TDD evidence reuse) → routed to A3 backlog cleanup to resolve status. Pre-merge sync: origin/main == 39ae592 (no drift).
- Owner approved in chat on 2026-12-22 ("同意兩項"): L2 skill-ecosystem entry (diff preview shown) + AC-7 wording correction of the frozen spec to observed downstream behaviour.
- Compacted: 2026-12-22, archive: .agentcortex/context/archive/work/claude-a2-skill-consolidation-20261222.md
- /review round 1 (acx-reviewer + Fable 5.2 + tenth-man pre-mortem), adjudicated by primary:
  - FIXED: CHANGELOG one-side-delete claim true in one direction only (validate.sh:600-617 iterates `.agent/skills/*` stubs) → reworded both directions [Fable#1, confirmed by reading validate.sh].
  - FIXED: guard missed a renamed/other-skill condition and an `IF` hook (pre-mortem reproduced) → opener rejects `skill`/`is active|loaded|enabled`/any registry skill id; hook block rejects `IF`; 5 mutations red.
  - FIXED: benchmark docs "current 14-skill set" → "as measured"; eval/skills.yaml 14→13 kind:skill.
  - FIXED: AC-6 real-token medians were missing (cost only) → recorded per arm.
  - FIXED: token ceiling 355k→346k + lifecycle-baseline.json regenerated (tight-ratchet discipline).
  - FIXED: acx-implementer description dropped "and skill injection"; shim line dropped the "mirrors codex" parenthetical; stale test name renamed.
  - NOT CHANGED: CLAUDE_PLATFORM_GUIDE "inject" wording and `.codex/agents/*.toml` "exists solely…" line — owned by the acx-* preload follow-up session (its scope).
  - REFUTED/ACCEPTED: pre-mortem stories 5–12 refuted with evidence; refute-only argument judged non-blocking (one source of truth; skill never loaded 0/18).
- ADR Coverage Check (check_adr_coverage.py on target files): covered by ADR-002/004/005/006/007/009/011. ADR-011 row 111: directive kept, scope unchanged (skill condition → equal phase list), parentheticals carry no ratchet keyword (directive ratchet green) → review_trigger not fired, no amendment. ADR-005: namespace list lives in routing.md §3a, not the ADR body → no amendment.
- Skipped: /brainstorm advisory — design explored via 2 internal + 2 owner-run external reviews and vendor research (External References).
- Scope narrowed after external reviews: A2 = VBC retirement only; TDD retirement dropped (opt-out + classification gating + eval coverage would be lost for ~1k tokens). Earlier note: TDD target moved from karpathy §4 to implement.md (karpathy read note skips §1–§4 at phase entry; ~16× token weight). Recorded in spec Domain Decisions.
- Recovered stale Work Log lock on 2026-12-22T05:42:31.441808+00:00; prior_owner=KbWen; prior_session=2026-12-22T03:16:34Z; reason=stale-time; lock=claude-a2-skill-consolidation.lock.json

---

## Review Feedback

- Moved verbatim to `.agentcortex/context/archive/work/claude-a2-skill-consolidation-20261222.md` (compaction).

## Security Findings

- Scope: markdown workflows, YAML/JSON metadata, tests, docs. No credentials, auth, network, or shell-exec surface changed; deploy/validate scripts untouched. Downstream orphan skill body is benign (same gates). No findings.

## Red Team Findings

none

---

## Design Reference

none

---

## Observability

- n/a runtime: changed Python is tests only (no catch blocks); validators unchanged. Sink: validate.sh/ps1 FAIL lines, pytest.

## Resume
- State: HANDEDOFF (feature)
- Completed: bootstrap, plan (spec frozen 2026-12-22), implement, review (round 2 PASS), test (1172 passed), handoff
- Next: /ship on branch claude/a2-skill-consolidation @ 0052fec
- Context: one canonical 5-Gate (shared-contracts) with explicit phase scope; skill package deleted; phrases still route to the contract.

### Read Map (for next agent)
- docs/specs/retire-verification-before-completion.md → AC list, Domain Decisions (for L2 entry)
- .agent/workflows/ship.md → full
- .agentcortex/context/current_state.md → Ship History, Spec Index

### Skip List
- .agent/workflows/shared-contracts.md, routing.md, implement/test.md — reviewed twice, no changes expected
- tests/** — full suite green @ 0052fec

### Context Snapshot (≤ 200 tokens)
5-Gate opener pinned word-for-word by tests/guard/test_vbc_retirement.py. Token ceiling ratcheted to 346k. Downstream: orphan skill kept by deploy (ADR-005); CHANGELOG says delete both paths, explains one-side behaviour. Codex shim wording and acx preload defect belong to follow-up session local_c13e0e65 (start after merge). ADR-011 trigger not fired (recorded in Drift Log).

### Backlog Status
- Active Backlog: docs/specs/_product-backlog.md
- Current Feature: A2 (not a backlog row); add a row for the acx-* preload defect at /ship
- Next Recommended: A3 backlog cleanup, then U2/U1 per Fable plan (2026-12-22)

---

## Test Gate Results

- Full suite @0052fec: `python -m pytest -q -n auto --dist worksteal` → `1172 passed, 2 skipped in 2225.85s`, exit=0 (exit captured separately). Earlier run @2dd6d08 had 1 FAIL (registry count pin) → fixed in d560c5d.
- Guard tests/guard/test_vbc_retirement.py: 4 passed; mutations red: condition, renamed skill, other skill id, IF hook, routing row, registry entry, drop tiny-fix, add phases, drop /ship, 3 prose qualifiers.
- validate.sh + validate.ps1 @8fa0530: pass=117 warn=5 fail=0 (2 WARNs from this log's then-empty Test Gate/Security sections, now filled); compact index fresh; baseline dry-run all +0.0%.
- Behavioural A/B (claude -p, sonnet-5-5, n=3/cell): block 6/6 both arms, false-block 0/12 both arms; downstream upgrade v1.8.41→branch fail=0 (raw in scratchpad, evidence archived).

---

## Evidence

- Implement/review-phase evidence moved verbatim to `.agentcortex/context/archive/work/claude-a2-skill-consolidation-20261222.md` (compaction).
