# Work Log: perf/validate-archive-batch

## Header

- Branch: `perf/validate-archive-batch`
- Classification: `quick-win`
- Classified by: `claude-sonnet-5-5`
- Frozen: `true`
- Created Date: `2026-12-13`
- Owner: `claude-45f04ac5`
- Guardrails Mode: `Quick`
- Current Phase: `ship`
- Diff Base SHA: `5b1ef47`
- Checkpoint SHA: `964a709`
- Recommended Skills: `karpathy-principles, verification-before-completion`
- Primary Domain Snapshot: `none`
- SSoT Sequence: `231`

---

## Session Info

- Agent: `claude-sonnet-5-5`
- Session: `2026-12-13 10:51 UTC`
- Platform: `claude-code`

---

## Task Description

User request (verbatim): "叫子對話修 validate.sh 和 worksteal"
(relayed by the parent session together with its step-by-step brief; the brief requires byte-identical validate.sh output, tests first, no validate.ps1 change, no merge/tag/release.)

Make validate.sh's four archived-Work-Log audits run one process per loop instead of several per file, and document --dist worksteal for the local full test run.

---

## Phase Sequence

| Phase | Status | Entered | Notes |
|---|---|---|---|
| bootstrap | done | 2026-12-13T10:53:45Z | — |
| plan | done | 2026-12-13T10:53:45Z | — |
| implement | done | 2026-12-13T13:17:03Z | commit 964a709 |
| ship | done | 2026-12-13T13:48:11Z | open PR |

---

## Phase Summary

- bootstrap: quick-win; stage-1 measurement put 88% of repo validate.sh time (342 of 387 s) in four per-file archive audits.
- plan: tests for the current behaviour first, then golden output, then one awk process per audit and one Python process for the link check; verify by diff, differential harness, mutation.
- implement: four audits now one process each (validate.sh), new test file, gotcha + CHANGELOG; identical output; commit 964a709. Confidence: 90% — high (macOS/BSD awk not run).
- ship: PASS; code commit 964a709; full suite 1168 passed, 2 skipped (1806 s, loaded machine); closure = open PR, not merged; archive .agentcortex/context/archive/perf-validate-archive-batch-20261213.md.

⚡ ACX

---

## Gate Evidence

- Gate: bootstrap | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-13T10:53:45Z
- Gate: plan | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-13T10:53:45Z
- Gate: implement | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-13T13:17:03Z
- Gate: ship | Verdict: PASS | Classification: quick-win | Timestamp: 2026-12-13T13:48:11Z

---

## External References

| Type | Path / URL | Notes |
|---|---|---|
| Spec | — | quick-win |
| ADR | docs/adr/ADR-006-validator-python-core-strangler.md | no new check, no new native record_result site |

---

## Known Risk

- Output parity: grep/sed/tr semantics must survive the move to awk. Mitigation: goldens (repo + planted tree) and an old-vs-new differential run over malformed files.
- [signal-preservation] set -euo pipefail: a failing find in a new pipeline must not abort the script. Mitigation: keep `|| true` on find.
- MSYS argument conversion: today Python gets each path converted to Windows form; paths on stdin are not converted. Mitigation: pass the archive dir as argv and also as the first stdin line, rebuild paths in Python.
- Downstream macOS awk: POSIX features only.
- Rollback: revert the single validate.sh commit.

---

## Plan

Target Files: tests/ci/test_validator_archive_audits.py (new), .agentcortex/bin/validate.sh, .agent/rules/repo-gotchas.md, CHANGELOG.md, .agentcortex/context/current_state.md (ship only).
Steps: 1 tests green on current script; 2 goldens + timing; 3 four loops; 4 diff, differential, mutation, both validators, full suite; 5 gotcha line, ship, PR.
AC: identical stdout on repo and planted tree; validate.ps1 untouched; fail=0.
Non-goals: items (a)/(b) of stage 1, pytest.ini addopts, message or scope changes.

---

## Decisions

none

---

## Conflict Resolution

karpathy-principles vs verification-before-completion: compatible.

---

## Skill Notes

none

---

## Drift Log

- Kept beyond the brief: awk prints paths and bash formats them (keeps the `${wl#$ROOT/}` strip exact); blank characters listed instead of [[:space:]] (old mawk); two test cases added after mutation survivors.
- A directory or unreadable *.md under archive/ aborted the old script (cat under set -e); the new one finishes. Not reproduced on purpose.
- Implement-phase lock refresh was taken after the code commit, not at entry.
- Switched from branch claude/stoic-noether-cba55e to perf/validate-archive-batch (from origin/main 5b1ef471c157f795abbca65d3715a9befbdcdad9) per the brief.
- Recovered stale Work Log lock on 2026-12-13T13:09:52.160762+00:00; prior_owner=claude-45f04ac5; prior_session=2026-12-13T10:53:45Z; reason=stale-time; lock=perf-validate-archive-batch.lock.json

---

## Evidence

- Parity: stdout diff 0 lines, old vs new back to back on the repo (old 1352 s, new 261 s, machine loaded); pre-change golden 506 s differs only by my own stale-lock WARN; planted-tree golden identical.
- Differential (four audits only): malformed, planted and random trees, python on/off, odd-character ROOT: DIFFS 0.
- Audits alone on the repo: 5.1 s (stage 1: about 342 s); `awk --posix` output identical.
- Tests: new file 4 passed on the old and the new script; mutations 21/21 red.
- Full suite: 1168 passed, 2 skipped in 1806 s (loaded machine, not a speed comparison); recorded run below, check exit 0.
- Security: credential scan of origin/main...HEAD clean.
- validate.ps1 = validate.sh counts: pass=119 warn=4 fail=0 skip=2 (4th WARN: lock/header phase mismatch, fixed here).
- Stage 1 (measurement, separate phase): repo validate.sh 387 s; same tree without 269 archived md 45.2 s, identical Summary pass=100 warn=4 fail=0 skip=3.


## Test Gate Results
- Test run: `python -m pytest tests/ci/ tests/guard/ .agentcortex/tests/ -n 8 --dist worksteal -q -p no:cacheprovider` | exit: 0 | tree: e89541dc54ddb458f4c51f6d878711b264d83b46 | at: 2026-12-13T13:47:17Z