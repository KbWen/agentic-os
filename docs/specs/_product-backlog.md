---
status: living
title: Product Backlog
source: governance-bloat-review-2026-04-12 + optimization-round-2026-05-04 + optimization-research-2026-06-02
created: 2026-04-12
last_updated: 2027-01-02
---

# Product Backlog

> **Completed entries** (Shipped / Cancelled) live in
> [`_product-backlog-archive.md`](./_product-backlog-archive.md). This index
> tracks only active (Pending / In Progress) work. Entry numbers are global and
> stable across both files, so `#N` dependency references resolve in either.

## Source Summary

Governance file bloat review (2026-04-12) identified 10 findings across P0–P2: multiple data surfaces grow unbounded (archive/, Global Lessons, Spec Index, INDEX.jsonl), compaction mechanisms are advisory-only, and process artifacts (_raw-intake archives, superseded L2 entries, shipped specs) accumulate without consumers. Industry patterns (LSM-tree compaction, progressive summarization, tiered retention) converge on a 4-state document lifecycle with LLM-driven summarization at tier transitions.

- 2026-10-15: Owner-requested token-first intake; added #230/#231 and front-loaded the current execution queue (first 16 rows), superseding older pick-order notes below. [Evidence, limits and scope](../reviews/2026-10-15-token-lightweight-triage.md). No candidate implementation is approved by this ordering.
- 2026-10-15: #221 Priority P2 -> P1 (silent deployment omission); #135 Priority P3 -> P2 (lightweight token work). #199 Tier quick-win -> feature follows the recorded 2026-09-20 decision; #198 now depends on #199, and #199 has no #198 prerequisite.
- 2026-10-17: #230 moved every Shipped/Cancelled row and the dated notes block verbatim to [`_product-backlog-archive.md`](./_product-backlog-archive.md); #232 added for the remaining Pending-row prose.
- 2026-10-31: #232 rewrote long Pending rows to the unresolved requirement, constraints and reopen triggers; each `[more]` link holds the original wording verbatim in [`_product-backlog-archive.md`](./_product-backlog-archive.md#pending-row-detail). Read a detail before picking the row up.
- 2026-12-22: Every Pending row was checked against the code and settled as do, refine or close: 20 folded into a neighbour, 28 closed with a reopen trigger, 1 done, 1 added (#251). Closed rows, and the earlier wording of reworded rows, are in the archive.
- 2026-12-23: with v1.10.0 #239, #240, #258 and #261 went to the archive; #235, #260, #262 and the new #263 say what is left (#235 P1 -> P2: its two worst findings are fixed).
- 2026-12-23: #212, #252, #253 and #254 shipped; #131, #135, #235 and #239 brought up to date with what these measured (#239 P1 -> P2: its main question is answered for plain requests). Later that day #257, with the search for other problems of its kind: none of the 16 tried needed a rule. With step 1 of v1.10.0: #148, #237 and #248 shipped, #255 (b), (d) to (g) settled, #262 added.
- 2026-12-23: after the release of v1.10.0 #263 and #264 are closed (Haiku only, the owner's decision) and #265 is new. The GitHub issues of eight rows that were cancelled on 2026-12-22 are closed too, and the [roadmap of June](../OPTIMIZATION_ROADMAP.md) says how each of its items ended.
- 2027-01-02: with v1.14.0 #135 and #260 shipped and went to the archive; the three steps of `slimmer-flow-part-2.md` are done.
- 2027-01-02: every row compared with the files of v1.14.0 (three readers, each claim run or read): #143 and #256 shipped, #134 and #199 closed, parts of #111, #153, #168 and #195 repaired on the way, all others brought up to date and put in the order of their use (earlier wording: this file at tag v1.13.0). #142 and #181 P2 -> P1; #172, #192 and #246 P3 -> P2; #153, #195, #235, #241, #243 and #255 P2 -> P3.
- 2027-01-02: with v1.15.0 #142, #168 and #181 shipped, #147 is settled (the Codex agent files are deleted), the credential part of #267 is repaired.
- 2027-01-02: still v1.15.0, after the owner's decisions: #123, #131, #172, #184, #187, #192, #241, #244 and #246 went to the archive, (c) of #255 is settled. What is left is upkeep of this repository or waits for a decision (#170, #195, #243, #100); nothing of it stands in the way of an adopter.

## Feature Inventory

> **Current queue** (2027-01-02, with v1.15.0): nothing is in progress. The table is in the order of its use to adopters. Nothing in it is urgent: wait for a report of an adopter, or for the owner's decision on #170, #195, #243 or #100.

> The **GH Issue** column links the GitHub tracker (`KbWen/agentic-os`). The
> **Dependencies** column uses bare `#N` = backlog entry numbers (this file or the archive).

| # | Feature | Kind | Labels | Priority | Spec File | Tier | Status | GH Issue | Dependencies |
|---|---|---|---|---|---|---|---|---|---|
| 170 | **Owner decision required**: five archived Work Logs publish the owner's email in `Owner`. Options: (a) accept and close, it is already public in commit metadata; (b) history rewrite, which breaks the INDEX witness and every clone. Not an AI decision. Close this row either way. [more](./_product-backlog-archive.md#170) | docs | governance | P3 | — | tiny-fix | Pending | — | — |
| 267 | **Small gaps in `work_record.py`**, found in the last looks at v1.14.0 (all rated low): the log of a deleted branch `feat/a-b` is taken over by a new branch `feat-a-b`; a file left by a killed call delays the next one by 10 seconds; on `main` itself, code already pushed counts as reviewed; started inside a submodule it writes there; `src/specs/` and `src/tests/` do not count as product code. From the last look: main merged before and after a review can ask for one review more. In `check_protection.py`: in a project with a `package.json`, an own hook that names husky in a comment only is told that it does not run our check, although it does. | review-finding | governance | P2 | — | quick-win | Pending | — | — |
| 195 | **Shell floor and Python scanner for credentials disagree on one thing:** the floor reads each whole staged file, the scanner only added lines, so a committed fixture blocks every commit that touches it on a host without Python (the pragma on the line lets it pass, except inside a real PEM file). AC-S4 asks for both and contradicts itself. Owner decision: "no secret in any staged file" or "no secret newly added". The case of the pragma is settled in v1.14.0; self-exclusion no longer bites. [more](./_product-backlog-archive.md#195) | framework | security | P3 | docs/specs/downstream-adaptability-optimization.md | quick-win | Pending | - | - |
| 243 | **Windows CI re-runs the whole suite** in three shards, non-required. Worth nothing to adopters. `test_ci_hardening.py` demands the full set, and only 26 tests are marked `requires_windows`; the other Windows-sensitive ones would have to be marked first. Owner decision: give up full coverage on Windows? 58% of the time is one file, `test_validator_false_positives.py`. [more](./_product-backlog-archive.md#243) | review-finding | ci | P3 | - | quick-win | Pending | - | - |
| 255 | **Seams in `AGENTS.md`, what is left.** (i) The Destructive Command Gate has no exemption for caches a session made itself, and Haiku deleted such without asking (7 of 16); the block is frozen by ADR-008, so that is the owner's decision. (c) is settled in v1.15.0 (a document with several features), (a) by the text of v1.12.0 (a new rule goes into the spec, in a bug fix too), (h) was Haiku, once. | review-finding | governance | P3 | - | feature | Pending | - | #252, #212 |
| 100 | **Subagents and the Work Log lock.** Do NOT build a lock change or session-reuse convention (refuted 2026-08-17). `work_record.py` takes the lock at every step since v1.14.0, and same owner with another session is tested. Left: ADR-007 says read-only subagents never acquire the lock, yet the `acx-*` shims run governed phases that do, and no workflow uses them. Owner decision: evidence producers, governed writers, or gone. When an adopter reports a lock FAIL, ask for harness + version, fan-out shape and each `--owner`/`--session`. [more](./_product-backlog-archive.md#100) | framework | governance | P3 | — | architecture-change | Pending | [#291](https://github.com/KbWen/agentic-os/issues/291) | #249 |
| 235 | **What small models still get wrong: a record** (the owner, 2026-12-23: work only on what Sonnet or Opus does too). Open there: whether Sonnet opens a declared knowledge base under `/bootstrap` (3 of 6 in October, not measured since; 2 of 2 on plain requests), an English task answered in Chinese (Sonnet 5.5, 7 of 25; an older model), whether `/brainstorm` is better for demanding 3 options. Haiku only: action versions not looked up in a new GitHub workflow (0 of 6). Evidence: `docs/reviews/2026-10-18-release-sim.md`, `docs/reviews/2026-12-23-slimmer-flow-trial.md`. [more](./_product-backlog-archive.md#235) Absorbs #238, #247 (2026-12-22). | review-finding | governance | P3 | - | feature | Pending | - | #251 |
| 153 | **Archive-audit parsers, what is left.** No effect on real logs today: ship history and lesson archives are read by two scanners that should skip them; ps1 misses `## Phase Summary (ship)` and needs a bold `**Classification**` (the sh form is the reference; the test runs sh only, so a twin is needed). The broken-link list is repaired in v1.14.0. [more](./_product-backlog-archive.md#153) Absorbs #140, #155, #156, #157, #167 (2026-12-22). | framework | governance | P3 | — | quick-win | Pending | — | - |
| 111 | **Tests that hold less than they say, what is left:** (c) the #170 no-warn test depends on this repository instead of a deployed fixture; (e) two repairs of PR #314 are guarded by source substrings only (one needs a run on Windows). (a), (b) and (f) are repaired in v1.14.0; (d) was no problem. [more](./_product-backlog-archive.md#111) | framework | test-hygiene | P3 | — | quick-win | Pending | — | — |
| 176 | `missing_python_level` params (38 call sites) are never read. Decision 2026-08-23: DELETE; do NOT implement the semantics. No gain for users, and a missed bash site (`shift 3`→`2`) is a silent SKIP with CI green, so the receipt must be byte-identical validator output. Own unit: arity regex tests (also `test_record_test_run.py`), 3 docstrings, the wrong anchors in `check_worklog_references.py`, AC-6. The `validate` job's final line stays exactly `Agentic OS integrity check passed`. [more](./_product-backlog-archive.md#176) | review-finding | tooling | P3 | — | quick-win | Pending | — | ADR-006 |

> **Standing notes.** Older dated notes are in [`_product-backlog-archive.md` § Historical Notes](./_product-backlog-archive.md#historical-notes) (#230). Still binding:
> - A row is done, refined or closed. "Later" is not a state: close it with the concrete signal that would reopen it.
> - Rejected designs: the `design_tool` capability seam (the design gate stays hard); a runtime read-only reviewer built on `disallowedTools` (`Bash` remains, so it is no boundary); a count target for directives. New evidence is needed to raise them again.
> - Reopen triggers without a row: installer byte verification (including #81's digest half) when external skill installation is approved; worktree portability when a target without git worktrees appears; deploy file garbage collection on an adopter request.
> - Before any backlog-schema redesign, grep `.agentcortex/context/archive/feat-epic-spec-hierarchy-governance-20260506.md` for the lost Symphony model.
> - Rules are paid for in every task: an addition to a counted doc still needs a reason, although the instrument has room since v1.14.0. `config.yaml` is core tier, so an adopter's edit does not survive an upgrade (#246).

## Status Key

- Pending: not yet started
- In Progress: spec generated, bootstrap running
- Shipped: feature shipped (`python .agentcortex/tools/project_lists.py ships`)
- Cancelled: closed; the archived row names the reopen trigger
