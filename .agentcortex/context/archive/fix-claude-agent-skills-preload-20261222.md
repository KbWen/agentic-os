# Work Log: fix/claude-agent-skills-preload

## Header

- Branch: `fix/claude-agent-skills-preload`
- Classification: `quick-win`
- Classified by: `AI agent (claude-code)`
- Frozen: `2026-12-22`
- Created Date: `2026-12-22`
- Owner: `KbWen`
- Guardrails Mode: `Quick`
- Current Phase: `ship`
- Diff Base SHA: `70805fa820a753e600372f6207a9add6eceb60f2`
- Checkpoint SHA: `34878b5f56e7a95003dba2a349f736d02f569079`
- Recommended Skills: `none`
- Primary Domain Snapshot: `skill-ecosystem`
- SSoT Sequence: `237`

## Session Info

- Agent: `AI agent`
- Session: `2026-12-22T16:47:51Z`
- Platform: `claude-code`

## Task Description

- User request (verbatim): 「合併後把 PR 501 剩下的步驟做完，測試全過也合併。」
- Backlog #249. This log continues the one of the session that wrote the change; that log stayed on another machine. Its receipts below are copied from the PR 501 description, with their times.

## Phase Summary

- bootstrap, plan, implement (earlier session): remove the `skills:` lists, reword shims, guide and `review.md`, and make both validators FAIL a preload that Claude Code cannot resolve.
- review (earlier session): independent read-only reviewer, PASS with six fixes, all applied.
- this session: main with the U1 change merged in (CHANGELOG was the only conflict, both entries kept), diff read again, full suite run.
- ship: SSoT 237 -> 238 through the guard; row #249 archived as Shipped. Rollback: revert the squash commit. ⚡ ACX

## Gate Evidence

- Gate: bootstrap | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-22T07:34:36Z
- Gate: plan | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-22T07:35:14Z
- Gate: implement | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-22T13:40:28Z
- Gate: review | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-22T13:40:48Z
- Gate: ship | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-22T16:47:51Z

## External References

none

## Known Risk

- An adopter who keeps a same-named skill in `~/.claude/skills/` loses a preload that did resolve. Named in the CHANGELOG. Rollback: `git revert`.

## Conflict Resolution

none

## Skill Notes

none

## Drift Log

- Follow-up log: receipts before `ship` come from the PR description, not from this session's clock.

## Evidence

- Full suite on this tree: 1181 passed, 41 skipped, 0 failed. validate.sh: fail=0, warn=3 (historical).
- validate.ps1: parses with 0 errors under pwsh; its run is covered by the Windows CI jobs.
- tests/ci/test_acx_shim_skills.py: shipped shims, no-injection wording, sh and ps1 FAIL and PASS on a deployed fixture.
