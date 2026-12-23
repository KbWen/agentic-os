# Work Log: claude/release-v1.9.0-1798006000

## Header

- Branch: `claude/release-v1.9.0-1798006000`
- Classification: `quick-win`
- Classified by: `AI agent (claude-code)`
- Frozen: `2026-12-23`
- Created Date: `2026-12-23`
- Owner: `KbWen`
- Guardrails Mode: `Quick`
- Current Phase: `ship`
- Diff Base SHA: `b348f69`
- Checkpoint SHA: `1d2ae0c`
- Recommended Skills: `none`
- Primary Domain Snapshot: `document-governance`
- SSoT Sequence: `243`

## Session Info

- Agent: `AI agent`
- Session: `2026-12-23T05:41:35Z`
- Platform: `claude-code`
- Guardrails loaded: skipped (quick-win)

## Task Description

- User request (verbatim): 「同意發布 v1.9.0。」 (to: merge #253 on green CI, then release v1.9.0: merge the release PR, tag, GitHub release)
- Cut v1.9.0: U1 to U4 (#125, #193, #251, #212), #252, #253, #254 and the changes on main since v1.8.41.

## Phase Summary

- bootstrap: quick-win: version banners in 8 files, release notes, ship history; the owner chose the version ⚡ ACX
- plan: banners, CHANGELOG section with a summary, costs, limits and upgrade notes, upgrade test from v1.8.41; after the merge the tag and the GitHub release (repo-gotchas §12) | Confidence: 95% ⚡ ACX
- implement: 8 files, CHANGELOG 1.9.0 above the entries collected under Unreleased, CITATION date ⚡ ACX
- ship: PASS; SSoT 243 -> 244 through the guard, queue line updated; PR to main, merged on green CI by the owner's order. ⚡ ACX

## Gate Evidence

- Gate: bootstrap | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-23T05:41:35Z
- Gate: plan | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-23T05:43:35Z
- Gate: implement | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-23T06:03:35Z
- Gate: ship | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-23T06:06:35Z

## Decisions

- v1.9.0: four changed rules, no migration step (owner, 2026-12-23) → none

## External References

none

## Known Risk

- The tag and the GitHub release are made after the merge. Rollback: revert the squash commit; an unpublished tag can be deleted, a published release is superseded by a patch release.

## Drift Log

- Skip Attempt: NO
- Gate Fail Reason: N/A
- Token Leak: NO
- Log written at ship; the work ran while the PR before it waited for CI.

## Evidence

- tests/ci/test_release_version_consistency.py: 2 passed
- Upgrade of a project from v1.8.41 with this text: 74 updated / 0 skipped / 0 new / 3 removed from the template (kept in the project); own files unchanged; its validate.sh fail=0
- Full suite (tests/ci, tests/guard, .agentcortex/tests): 1208 passed, 52 skipped, 0 failed
- validate.sh: fail=0
- Last review of a0aedce..1602bcf by a reviewer on another model: GO. Three corrections to the release notes made (drafts count, source of the costs, what changes on an upgrade); the rest is #255 and #256
- v1.8.41 against v1.9.0, 24 Haiku sessions and 4 follow-ups, $0.31: table in docs/specs/cheaper-task-start.md
- `validate.sh` under load: a list lookup through `printf | grep -q` with pipefail answered wrong in 21 of 9000 tries, and one full run failed for it; 24 lookups now use a here-string, 0 of 9000 and 379 full runs without a false FAIL; guard test added
- A bug whose full fix goes against a spec rule, 6 Haiku sessions, $0.06: spec kept and unchanged in 6 of 6
