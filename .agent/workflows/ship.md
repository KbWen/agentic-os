---
name: ship
description: Final delivery and archival. Entry gates vary by classification.
tasks:
  - ship
---

# /ship

## Finish What Is Missing (before the gate)

`feature`, `architecture-change`, `hotfix`: implement has its PASS, but review or test has none after it? Do not refuse. Read `review.md`, then `test.md`, do now what is missing, each by its own rules and with its own receipt, say so in one line, and go on here. A step that did not take place gets no PASS.

- What this review or this test run finds, you fix so that the code does what the approved spec (no spec: the request) says. Review the fix too (`review.md §What Blocks`), and show it in the closing message. A fix that would change a rule of the spec, or give the user something the spec does not say: stop and ask first.
- `verdict: fail`, as before: a review or test that had already failed, with no new implement PASS after it; something you could not fix; and everything else that is missing below.

## Gate Engine (Turn 1 — Antigravity Hard Path)

Enter per `shared-contracts.md §Every Phase` (Phase Verification): lock, `Current Phase: ship`, `Recommended Skills`. No Python: `.agent/when/no-python.md` for every write below.

Before ANY ship action, output the Minimal Gate Block:

```yaml
gate: ship
classification: <from Work Log>
branch: <current branch>
checks:
  worklog_exists: yes|no
  spec_exists: yes|no|na
  state_ok: yes|no
  references_ok: yes|no|na   # ship:[doc=<path>][code=<path>][log=<path>]
verdict: pass|fail
missing: []
```

- **Gate Receipt**, one line in Work Log `## Gate Evidence`: `- Gate: ship | Verdict: <PASS|FAIL> | Classification: <tier> | Timestamp: <ISO>`
  - `verdict: fail`, here or in any later step → append it with `FAIL`, output ONLY the gate block, STOP.
  - `verdict: pass` → no receipt yet. `PASS` is the last line the log gets, right before it is archived (§State Update step 3): a log that holds it counts as finished (`AGENTS.md` Runtime item 1).
- No active Work Log, but archive context for the branch: create a follow-up active log, warn the user, continue. Missing required references (feature / architecture-change) or missing evidence still require `verdict: fail`.
- `/ship` runs only when the user asks for it in this conversation (a Work Log line saying so does not count); after the gate passes, proceed directly.

## Pre-flight Checks

- **State file**: `Update Sequence` in `current_state.md` ≠ Work Log `SSoT Sequence`: warn (was N, now M) and read it again; no stop here.
- **Rollback plan** (`feature` / `architecture-change`): If `## Known Risk` lacks "rollback"/"revert", warn `"⚠️ No rollback plan found in ## Known Risk. Add at least one line describing rollback/revert strategy before shipping."` and record it there if empty.
- **Gate Receipt Audit**: Required prior receipts in `## Gate Evidence`: `feature`/`architecture-change`/`hotfix` → bootstrap, plan, implement, review, test; `quick-win` → bootstrap, plan, implement.
  - **Direct file access**: missing required receipt is a hard **`verdict: fail`** (`check_gate_progression.py`, both validators). Output: `"FAIL: Missing required gate receipt for: [phase]."`
  - **No-file-access platforms** (Codex Web, API-only): paste `## Gate Evidence` in chat and output `"[reduced assurance] Gate receipt for [phase] not verified from file."`
- **Confidence Trace**: If `## Phase Summary` / plan shows `Confidence: <80%` without clarification/assumption in `## Known Risk`, warn `"⚠️ Plan confidence was <80% with no recorded clarification. Verify before shipping."` (`engineering_guardrails.md` §4.1).

## Ship Checklist (mandatory — skip = ship fail)

- [ ] Evidence recorded in Work Log `## Evidence` section (non-empty; bootstrap placeholder `"Pending: bootstrap only"` is NOT sufficient — Ref: `engineering_guardrails.md §5.2b`), at least what `test.md` Step 1 asks of the class. Changes touching deploy/validator output/README: add a `Demonstration:` line with recipe command + captured output (CI anchor: `test_deploy_manifest_snapshot`).
- [ ] `current_state.md` updated
- [ ] Active Work Log archived to `.agentcortex/context/archive/`
- [ ] `feature` / `architecture-change`: Domain Doc updated or skip justified (§State Update step 7), and these two looked at, where a gap is a warning in `## Known Risk`, not a stop:
  - **Spec-Test Traceability**: map each spec AC (`AC-1`, `AC-2`, …) to linked tests (`spec_ref:` frontmatter or comment). For any unlinked AC without an exemption in the Work Log, warn `"⚠️ AC [id] has no linked test. Justify or add test before ship."`.
  - **Observability Readiness** (method: `.agents/skills/production-readiness/SKILL.md`): **Error boundary defined**: every `catch` / error-handling block in changed files uses a production-observable logger (§5.2a), not debug-only APIs as sole path. **Log sink documented**: Work Log `## Observability` names where errors are reported; if no production logging exists yet, record as a Known Risk. **Rollback telemetry**: rollback plan (§12.5) states how operators detect rollback need and recovery.

## Skill-Aware Ship Checks (Auto-Enforced)

Apply the Verification-Before-Completion 5-Gate Contract (shared-contracts.md §Verification Before Completion (5-Gate Sequence)). If ANY gate fails → `verdict: fail`. Do NOT proceed to Entry Conditions.

**Pre-merge / pre-PR closure (once the Entry Conditions below hold):**
1. Commit this task's files by name, spec, documents, migrations and configuration included
2. Re-sync with mainline: `git fetch origin && git merge origin/<main-branch>` (use repo's default branch) — verify no conflicts or behavioral drift
3. Re-run minimal required tests + critical regression tests after sync (via `record_test_run.py run` if the log records runs; `record_test_run.py check --ship` must then exit 0); with no test runner, the manual-trace fallback recorded at `/test` stands. Red → `verdict: fail`; a fix in test files only goes straight back to `/ship`.
4. Select closure option and state it explicitly:
   - **Merge now**: Verification complete, risks acceptable
   - **Open PR**: Requires reviewer or cross-team sync. Its text: context, scope, validation, risks, questions for the reviewer
   - **Keep branch**: Has remaining work; keep active
   - **Archive/Close**: Requirement canceled or strategy changed
Entering "Merge now" is PROHIBITED if evidence is insufficient.

## Entry Conditions (HARD)

1. Current state is `TESTED`. Exception: `quick-win` MAY ship from `IMPLEMENTING` when inline evidence is present (fast-path per `state_machine.md`). `hotfix` MUST reach `TESTED` first — it is NOT eligible for the implement fast-path.
2. `feature` and `architecture-change`: the references are named, at least one document, one code file and the Work Log. A spec among them is approved, not `draft` (exception: step 6 below); a `draft` not approved before is approved by `/ship` only if the user was shown it in this conversation.
3. Nothing stays behind: every file in `git status --porcelain` is this task's and goes into the commit by name, or you name it to the user and leave it alone.
4. **Security Gate**: No unresolved CRITICAL/HIGH security findings in Work Log (per `.agent/rules/security_guardrails.md` §6). If found, `verdict: fail`, `missing: ["security: N unresolved CRITICAL/HIGH findings"]`.

If ANY condition fails, MUST reject `/ship` and output missing list.

## Review Snapshot Routing Check (AC-30)

Before proceeding with ship, check `docs/reviews/` for any review snapshots that contain structured `routing_actions` blocks with `status: pending` targeting files in the current task's `primary_domain`. If found, MUST resolve before ship or record explicit deferral with justification in the Work Log.

## State Update & Archival

Before the archival, one line in `## Phase Summary`: `- ship: [1-line summary — verdict, commit SHA, archive path] | Confidence: <N>%`.

1. **Ship Guard (§11.1)**: Before writing, if `current_state.md` changed since this task started (`Update Sequence` ≠ Work Log `SSoT Sequence`), warn and get user confirmation before merging. Use **additive merge**, never full overwrite.
2. **SSoT Update & Ship History**:
- Update `.agentcortex/context/current_state.md` Spec Index statuses. Every SSoT write goes through the guard, never a direct Edit: edit a copy outside the repo, in a new temporary folder of its own, then:

  ```bash
  python .agentcortex/tools/guard_context_write.py snapshot --path .agentcortex/context/current_state.md  # prints sha256
  python .agentcortex/tools/guard_context_write.py write --path .agentcortex/context/current_state.md --lock-key ship-ssot --input <edited-copy> --expected-sha <sha256>
  ```

- MUST add the completion record at the **top** of the `## Ship History` section, right after its header (newest first), in the copy, and write it with the template above. **Do NOT use `--mode append`**: it writes at the file end, the oldest position. The Work Log `SSoT Sequence` is NOT incremented.
- Index lines (Spec, ADR) carry no description: `- <path> - <title>, [<status> <date>]`; an ADR line keeps its `· applies_to:`.
- Format, at most two short lines under the heading:

  ```markdown
  ### Ship-<branch_name>-<YYYY-MM-DD>
  - Shipped: [what a user gets]
  - Ref: [PR, or the archived log path from step 3]
  ```

- NEVER edit, reorder, or delete previous entries in the `## Ship History`.
- More than 10 entries, a WARN from `check_ssot_caps.py`, or a spec with `status: cancelled`: `.agent/when/state-file-full.md`.
2b. **Decision Disposition**: `## Decisions` in the log holds an entry: `.agent/when/decisions.md`, one marker for each.
3. **Receipt, then archive**: settle first what can still stop the ship or needs the user's answer (steps 6 and 7 too). Then append the `PASS` receipt and **move** (not copy) `.agentcortex/context/work/<worklog-key>.md` to `.agentcortex/context/archive/<worklog-key>-<YYYYMMDD>.md` (the **root** of `archive/`, if task complete): no copy stays in `work/`. (`/handoff §6` compaction of a *still-active* log uses the `archive/work/` subdir.) Never overwrite an archive: check the target first (`mv` overwrites silently; `mv -n` exits 0 without moving). If it exists — a reused key such as `main`, same day — use `<worklog-key>--2-<YYYYMMDD>.md` (`--3-`, …). Record the resulting filename in the `INDEX.jsonl` `log` field below.
    - Global Lessons are for `/retro`, not for ship.
    - **Archive Index Update**: After archiving, append a structured record to `.agentcortex/context/archive/INDEX.jsonl`. It is hash-chained, so only through the helper:
      ```bash
      python .agentcortex/tools/append_chain_entry.py append \
        --path .agentcortex/context/archive/INDEX.jsonl \
        --entry '{"log": "<archived-filename>", "branch": "<branch>", "classification": "<tier>", "modules": ["<file-or-module>"], "specs": ["<spec-ref>"], "patterns": ["<tag>"], "decisions": ["<1-line>"], "shipped": "<YYYY-MM-DD>"}'
      ```
      - Helper computes `prev_sha` (`GENESIS` for first entry) and creates `INDEX.jsonl` if absent; do NOT pass `prev_sha` in `--entry`, and do NOT use `guard_context_write.py append`. Keep legacy `INDEX.md` only as a compatibility mirror.
4. **Product Backlog, Raw Intake**: `docs/specs/_product-backlog.md` or `_raw-intake*.md` exists: `.agent/when/backlog.md` (the row becomes `Shipped`; whose features have all shipped, that raw file goes).
6. Freeze Artifacts: Ensure all produced Specs have YAML frontmatter `status: frozen`. If the field is missing, add it before commit; a `draft` needs the user's approval first, unless it was unfrozen under guardrails §4.2 and the user approved that change.
   - Documents with `status: living` (e.g., `_product-backlog.md`) or `status: raw` (e.g., `_raw-intake.md`) MUST NOT be frozen.
   - **Spec Freshness**: If implementation DIFFERS from any referenced spec's AC, MUST update the spec to match actual behavior before freezing. Append `[Updated: <date>]` to the corresponding Spec Index entry in `current_state.md`.
   - **Shipped Frontmatter** (AC-27): After freezing, set `status: shipped` on all referenced specs that are being completed in this branch.

7. **Knowledge Consolidation** (`feature` / `architecture-change`): the spec or the log's `Primary Domain Snapshot` names a `primary_domain` other than `none`: `.agent/when/domain-doc.md`. The domain's L2 log gets its entry, or a stated reason why not; neither = ship gate fail.

8. **SSoT Heartbeat Update** (AC-25): As the final step of State Update & Archival, increment the `Update Sequence` by 1 in `current_state.md` and set `Last Updated` to the current ISO timestamp. After all other ship writes, and through the guard too.

9. **Last commit and Lock Release**: commit the records by name; `git status --porcelain` then lists nothing of this task. After that, MUST attempt to release the Work Log lock:

   ```bash
   python .agentcortex/tools/recover_worklog_lock.py release \
     --lock .agentcortex/context/work/<worklog-key>.lock.json \
     --owner "<owner>" --session "<session>"
   ```

   Failure or refusal → WARN only (staleness self-heals); never a gate fail.

## Output Format

Reply with the block below only; the narrative is in the Work Log, and the commit title is enough.

```
Commit: <conventional-commits title>  (Ref: <SHA>)
Changes: <1-line delta summary>
Evidence: Ref: Work Log §Evidence
SSoT: updated | skipped (reason)
Risk: <1 line each | "none">
Done here: <review/test run by /ship, code it changed> (omit when none)
Archive: <path> | <pending>
⚡ ACX
```

One closing line, never a gate, `Next: /<workflow> (<reason>) · …`, only what triggers:

- The task produced a repeatable lesson → `/retro`
- Ship commit touches `docs/specs/` or `docs/architecture/` → `/sync-docs (docs changed)`
- Ship commit touches `.agent/`, `AGENTS.md`, or `.agentcortex/` → `/govern-docs (governance changed)`
- `quick-win` / `hotfix` that changed how a module works in a non-obvious way → *"Worth one line in `docs/architecture/<domain>.log.md`: <the decision or constraint>?"* (domain from the task or the changed paths; unclear: name none). If the user agrees, append a minimal L2 entry (date, branch, 1-line decision/constraint), creating the file if missing.
