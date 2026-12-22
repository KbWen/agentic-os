# Work Log: claude/u2-install-result-honesty

## Header

- Branch: `claude/u2-install-result-honesty`
- Classification: `feature`
- Classified by: `claude-opus-5-6`
- Frozen: `2026-12-22`
- Created Date: `2026-12-22`
- Owner: `KbWen`
- Guardrails Mode: `Full`
- Current Phase: `ship`
- Diff Base SHA: `fdfd436e2e7ae4a7278faef287772b195ac3e852`
- Checkpoint SHA: `f5a0280`
- Recommended Skills: `test-driven-development, karpathy-principles, red-team-adversarial, systematic-debugging`
- Primary Domain Snapshot: `document-governance`
- SSoT Sequence: `235`

## Session Info

- Agent: `claude-opus-5-6`
- Session: `2026-12-22T08:17:02Z`
- Platform: `claude-code`
- Guardrails loaded: §1, §4, §5, §7, §8, §10, §12

## Task Description

- User request (verbatim): 「同意，開始做」, answering "Do you approve freezing the U2 spec and making the matching change to ADR-005, so I can start building it?"
- Install, upgrade and validate output tells the truth about whether the rules load, and a sidecar means there is something to merge.

## Phase Summary

- bootstrap: feature; spec `docs/specs/install-result-honesty.md` frozen with owner approval; ADR-005 amended.
- plan: (1) failing tests; (2) deploy.sh sidecar baseline, counters, manifest, banner; (3) entry-state check in deploy.sh, validate.sh, validate.ps1; (4) INSTALL + zh-TW README + CHANGELOG; (5) full suite, independent review, ship. Rollback: revert the squash commit; old manifests stay readable. AC-1..5 -> steps 1,3; AC-6..11 -> steps 1,2; AC-12 -> 4; AC-13 -> 1,3.
- implement: sidecar baseline, entry-state check (one bash function in two scripts, PowerShell twin), counters, manifest kept when unchanged, banner, docs. Own test run found an endless loop on blank lines in the first version; fixed, cases added.
- review (independent, read-only, 4 real deploys, 1,538-file detector comparison): READY; no overwrite or lost-offer path. F1-F4, F6 and the test gaps applied; F5 kept as a known limit.
- test: 15 new cases, 2 updated; first full run 1183 passed, 2 failed, both errors in new tests (line endings), fixed and rerun green. Real upgrade v1.8.41 -> branch: 1 offer, 2 edits kept; second run 0 updated.
- handoff: see Resume. Spec `docs/specs/install-result-honesty.md`, code `.agentcortex/bin/deploy.sh`, `validate.sh`, `validate.ps1`.
- ship: SSoT 235 -> 236 through the guard; backlog #193 closed; L2 entry added as the owner approved in chat 2026-12-22. ⚡ ACX

## Gate Evidence

- Gate: bootstrap | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T08:17:02Z
- Gate: plan | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T08:17:02Z
- Gate: implement | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T08:48:22Z
- Gate: review | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T09:23:41Z
- Gate: test | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T09:23:41Z
- Gate: handoff | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T09:23:41Z
- Gate: ship | Verdict: PASS | Classification: feature | Timestamp: 2026-12-22T09:23:41Z

## External References

| Type | Path / URL | Notes |
|---|---|---|
| Spec | docs/specs/install-result-honesty.md | frozen |
| ADR | docs/adr/ADR-005-downstream-file-preservation-tiering.md | amended |
| Doc | https://code.claude.com/docs/en/memory | import rules, read 2026-12-22 |

## Known Risk

- An offer lost or an adopter file overwritten. Covered by tests on every branch that writes a sidecar.
- A false "not active" notice annoys users. Import detection follows the documented parser; cases tested in all three scripts.
- Known limit (review F5): an import inside an HTML comment, an indented code block or a multi-line code span counts as an import; AC-1 names only code spans and fences.

## Decisions

none

## Conflict Resolution

none

## Skill Notes

none

## Drift Log

- ADR Coverage Check: ADR-005 (deploy.sh) amended with approval; ADR-006 (validators): an existing native notice changes its condition, no new recorded check; must work without Python.
- tests/ci/test_brownfield_entry_notice.py deleted: its cases, including Summary parity, are in tests/ci/test_install_result_honesty.py.
- Worktree: built in a scratchpad worktree while the A3 suite ran in the session worktree.

## Review Feedback

- F1 (medium): kept files are now named in the summary. F2-F4, F6: fixed. F5: known limit above.

## Red Team Findings

- Overwrite, lost offer, hang, detector disagreement: none reproduced after the fixes.

## Security Findings

- none: no new input is executed, no network, no credentials; entry files are only read.

## Design Reference

none

## Observability

- Deploy summary and validate notice are the user-visible signals; no logging added.

## Resume

- State: shipped. Next: backlog #125 and #251 (plan in progress). Context: a sidecar now means the framework changed the file.

## Test Gate Results

- `python -m pytest tests/ci/test_install_result_honesty.py`: 15 passed after the fixes; full suite on the ship commit recorded in the PR.

## Evidence

- validate.sh and validate.ps1 (PowerShell 5.1): pass=117 fail=0, same summary.
- Detector: 23 cases in bash, pwsh 7 and PowerShell 5.1.
