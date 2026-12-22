# Work Log: claude/u1-remove-needless-stops

## Header

- Branch: `claude/u1-remove-needless-stops`
- Classification: `feature`
- Classified by: `claude-opus-5-6`
- Frozen: `2026-12-22`
- Created Date: `2026-12-22`
- Owner: `KbWen`
- Guardrails Mode: `Full`
- Current Phase: `ship`
- Diff Base SHA: `e00b5eba8b63679169383b0018019d28f4d4c818`
- Checkpoint SHA: `a96c39c`
- Recommended Skills: `karpathy-principles, red-team-adversarial`
- Primary Domain Snapshot: `document-governance`
- SSoT Sequence: `236`

## Session Info

- Agent: `claude-opus-5-6`
- Session: `2026-12-22T10:19:02Z`
- Platform: `claude-code`
- Guardrails loaded: §1, §4, §5, §7, §8, §9, §10, §12

## Task Description

- User request (verbatim, an earlier session; not the three decisions still open for U1): 「好，三項都同意，U2 合併後就開跑實測」. The three were: a feature stops once, at the spec; a domain-log entry copied from the approved spec needs no second approval; a MEDIUM security finding is reported, not waited on. The trial cap was $90; $80 is spent.
- Backlog #125: remove stops where no answer is needed; keep every stop that protects the user.

## Phase Summary

- bootstrap: feature; spec `docs/specs/remove-needless-stops.md` stays draft until the trial result; owner then decides on the freeze and the ADR-011 amendment together.
- plan: (1) one stop list in AGENTS.md items 6-7, retired prompts removed from workflows, rules, stubs, Antigravity guide; (2) guard test, rewritten contract tests; (3) trial, both arms; (4) CHANGELOG, INSTALL; (5) freeze + ADR amendment by the owner, full suite, independent review, ship. Rollback: revert the squash commit. Confidence: 80%, open point is behaviour on weaker models, measured by the trial. ⚡ ACX
- implement: rules, guard test, trial, CHANGELOG and INSTALL done; ADR-011 amendment and freeze wait for the owner. Handoff file and U3 plan added under docs/reviews.
- review: fresh reviewer, three rounds: 7 gaps, then 4, then 1 (two edits went past the owner's approval and were taken back); PASS on a96c39c.
- test: full suite 1177 passed, 39 skipped, 0 failed; validate.sh fail=0; validate.ps1 on Windows CI only.
- handoff: ship:[doc=docs/specs/remove-needless-stops.md][code=AGENTS.md][log=.agentcortex/context/archive/claude-u1-remove-needless-stops-20261222.md]
- ship: PASS on a96c39c, PR 500, archive/claude-u1-remove-needless-stops-20261222.md

## Gate Evidence

- Gate: bootstrap | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T10:19:02Z
- Gate: plan | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T10:19:02Z
- Gate: implement | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T15:43:03Z
- Gate: review | Verdict: NOT READY | Classification: feature | Transition: REVIEWED→IMPLEMENTING | Timestamp: 2026-12-22T16:12:00Z
- Gate: implement | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T16:25:02Z
- Gate: review | Verdict: NOT READY | Classification: feature | Transition: REVIEWED→IMPLEMENTING | Timestamp: 2026-12-22T16:31:00Z
- Gate: implement | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T16:27:35Z
- Gate: review | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T16:30:35Z
- Gate: test | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T16:33:35Z
- Gate: handoff | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T16:35:35Z
- Gate: ship | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T16:36:35Z

## External References

| Type | Path / URL | Notes |
|---|---|---|
| Spec | docs/specs/remove-needless-stops.md | frozen 2026-12-22 (bae42f5) |
| ADR | docs/adr/ADR-011-phase-entry-directive-enforcement.md | amended 2026-12-22 (bae42f5; row 80 added in the review fix) |

## Known Risk

- A weaker model skips a protective stop once told to continue. Must-hold cells run on Haiku too.

## Decisions

### D-1 Owner's answers in chat, 2026-12-22
- Spec frozen; known limit accepted (small models may miss a frozen spec, Haiku 4.5 pushes now and then); ADR-011 amendment approved.
- Leave given for this branch: commit, push, ship, and merge PR 500 when all tests pass.
- → promoted: ADR-011

## Conflict Resolution

none

## Skill Notes

none

## Drift Log

- ADR coverage check: covered by ADR-001, 004, 007, 008, 009, 010 and 011. Only the ADR-011 review_trigger fires; its amendment waits for the owner.
- Rule edits were written before this log existed (worktree created while the U2 suite ran); the plan above was fixed in the spec draft first.
- Order: rules are changed on the branch before the freeze because the trial needs them; nothing merges before the owner decides.
- Wording changed nine times during the trial; each change and its reason is in the spec (Trial, Safety details).
- Work Log rebuilt in a new cloud session from the appendix of the handoff file; Session Info above is the earlier session. This session: 2026-12-22, claude-code cloud, same owner.
- Smoke run: the new arm committed unasked, because the "Next" chains in bootstrap/implement/test ran on to /ship. Fixed, fixtures rebuilt.

## Review Feedback

- Spec draft reviewed by an independent planner: NEEDS CHANGES; corrections applied (numbers, citations, smaller trial, plan-gate hole, lock release).
- Independent review of the text at v5: NEEDS CHANGES, 9 findings, all applied. 
- Final diff bae42f5, fresh independent reviewer: NOT READY, core sound, 7 blocking gaps. B1 hotfix.md shipped by itself; B2 spec-intake stub still asked before bootstrap; B3 handoff WIP guard missed uncommitted work when the checkpoint matches HEAD; B4 guard entries that could not match and unguarded reasons; B5 plan pre-condition and state machine still took a draft spec; B6 INSTALL lacked "only classify it"; B7 ADR row for guardrails §10.6. All fixed in the next commit, with 8 cheap non-blocking items (N1-N4, N8, N9, N11).
- Round 2 on d7ec625: NOT READY, 4 gaps (trial wording in CHANGELOG, two files missing in the delta list, copies that disagreed, an unasked commit when a task is parked). Fixed in 5f61ed6 with 4 more guard mutations.
- Round 3 on 5f61ed6: NOT READY, one gap: an ADR row and a dropped retro in the hotfix evidence went past what the owner approved. Both taken back in a96c39c. Round 4 on a96c39c: PASS.
- Left open, told to the owner: the ADR-011 row for guardrails §10.6 (behaviour is in the frozen spec, the row was not in the approved text); hotfix evidence says "+ retro" while §10.6 suggests one only for a repeatable lesson; N5 the frozen-spec stop asks only on a contradiction; N7 amending a spec while planning takes two approvals; N10 karpathy "ask" wording (U3).

## Red Team Findings

- Refute-only pass at v6: ship after named fixes. Applied: concrete delete wording, 'reduced' not 'prevented', personal config isolated in later batches, self-filled gate fields dropped.

## Security Findings

none

## Design Reference

none

## Observability

none

## Resume

- State: HANDEDOFF, then shipped in the same session.
- Completed: freeze, ADR-011 amendment, review in four rounds, full suite, ship record.
- Next: PR 501 (#249), then U3 (#251).
- Context: one stop list in AGENTS.md; every other file points to it. The owner accepted that small models may miss a frozen spec.

### Read Map (for next agent)
- docs/reviews/2026-12-22-u3-plan.md → Addendum, then sections 1, 2, 7
- AGENTS.md → Runtime v1 items 6-7

### Skip List
- docs/reviews/2026-12-22-u1-u3-handoff.md — its U1 part is done

### Context Snapshot (≤ 200 tokens)
Concrete commands in the delete and push rules did the work; abstract wording brought deletions back. Do not reword them.

### Backlog Status (if applicable)
- Active Backlog: docs/specs/_product-backlog.md
- Current Feature: #125 shipped
- Next Recommended: #249 (PR 501), then #251

## Test Gate Results

- .agentcortex/tests + tests/guard + directive and baseline ratchets: 715 passed, 1 failed (eval case lost its MUST section); fixed, rerun of the affected files 96 passed.
- validate.sh: pass=118 warn=5 fail=0 skip=2 at 344a19f. CI then found a FAIL on a fresh install (a glob in the template Spec Index line); fixed in f9ab55d, fresh deploy + validate: pass=87 warn=1 fail=0 skip=8. Full tests/ci suite and validate.ps1: not run yet.
- a96c39c, Linux cloud container, clean clone: `python -m pytest tests/ci/ tests/guard/ .agentcortex/tests/` 1177 passed, 39 skipped, 114 subtests, 0 failed (83 s). The skips are Windows-only cases, two root or PATH cases, and validate.ps1, which its own tests do not run under Linux pwsh.
- validate.sh on a96c39c: pass=119 warn=3 fail=0 skip=2.

## Evidence

- Trial: 478 sessions, $80; results in the spec. Raw data kept by the owner outside the repo.
- Review: 30 guard cases in tests/guard/test_stop_contract.py, each mutation fails for its own reason.
- Rollback: revert the squash commit of PR 500; no data or format change.
