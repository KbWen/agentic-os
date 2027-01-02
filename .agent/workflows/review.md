---
description: Workflow for review
---
# /review

Conduct strict review of current changes.

**Did another agent start you as its reviewer?** Write nothing, start no other agent and go straight to `What Blocks`; what stands before it is for the agent that started you.

## Phase Verification

Enter and leave it per `shared-contracts.md §Every Phase`: lock, `Current Phase: review`, `Recommended Skills`; at the end the line in `## Phase Summary` (verdict, security findings count, spec compliance) and the receipt. **No Work Log, because the code came from a request without a command**: review the diff, the spec and the project rules, write no log or receipt, and skip this; the findings go into your answer.

## Spec Drift Advisory

If the active Work Log references a `docs/specs/<feature>.md` file, run the advisory spec drift linter before the Burden of Proof table:

```sh
python .agentcortex/tools/lint_spec_drift.py --worklog .agentcortex/context/work/<worklog-key>.md --base <Diff Base SHA> --head HEAD
```

While nothing of the task is committed, leave out `--base` and `--head`: the linter then reads the working tree, new files included. If only part is committed, leave out `--head` and run `git add -N` on new files. `Diff Base SHA`: from the Work Log header. A log without one: `.agent/when/resumed-log.md`. The check is advisory and non-blocking: a warning is a question for the review, not a verdict.

## Skill-Aware Review (Pre-Check)

Load the skills of this phase (`shared-contracts.md §Phase-Entry Skill Loading`), then apply each skill's **"During /review:"** checklist items as additional review criteria. Explicitly state: "Reviewing with [skill-name] checklist applied."

## Who Reviews

You, by the sections below. Write `Reviewer: same session` in `## Review Feedback`, and say in the closing message that the review was your own.

An `architecture-change`, or any change for which the user wants somebody other than you to review: a subagent that did not write the code, started with the prompt in `.agent/when/second-reviewer.md`.

- `architecture-change` and trust-boundary work: the review MUST add at least one external signal: WebFetch of authoritative published sources, `/ask-openrouter` to a different vendor, OR human review. A second agent of the same vendor has the same blind spots.

## What Blocks

- When a review is `Not Ready` stands in the sections below. A blocking finding also names what it breaks (a rule of the spec, the user's words, the design, a project or security rule), or gives an input and its wrong result. "Could be misused" alone goes on the list and does not block.
- The user's OK does not turn a NOT READY into a PASS, except for a row they accept as `[NEEDS_HUMAN]`. A second round with a subagent: `.agent/when/second-reviewer.md`.

## Minimum Checks

Apply the **5-Axis Quality Standard** across ALL changed files (block on any axis with critical/high severity miss):

| Axis | Key Questions | Severity if Missed |
|---|---|---|
| **Correctness** | Does it do what it claims? Edge cases handled? Error paths covered? | Critical |
| **Security** | Input validation? Auth checks? Injection vectors? Secrets exposure? | Critical |
| **Performance** | N+1 queries? Unbounded loops? Missing pagination? Memory leaks? | High |
| **Readability** | Clear naming? Reasonable function length? Comments where non-obvious? | Medium |
| **Architecture** | Right abstraction level? Consistent with existing patterns? Coupling minimized? | Medium |

**Sizing guideline**: a diff above ~100 changed lines: flag for splitting into smaller reviewable units.

**Feedback categorization**: Blocking (correctness/security/stability) → must fix before merge. Non-blocking → advisory. Question → needs design context.

**Common rationalizations to reject**: "It works, that's good enough" / "Tests pass, so it's good" / "AI-generated is probably fine" / "We'll clean it up later". Evidence comes before the verdict, not after (`engineering_guardrails.md §4.5`).

Plus:

- Compatibility risks
- Violation of `.agent/rules/engineering_guardrails.md`
- Scope enforcement: MUST skip any file with `status: frozen`. Review scope is limited to current task's changed files only.
- Known risk traceability: if `## Known Risk` is populated, confirm each listed mitigation is actually present in the code or evidence.

What the diff touches decides which of these files you open too:

- **What users see**: the Design Compliance Check of `.agent/when/ui.md`. No design link, a missing element or a HIGH deviation → **Not Ready**.
- **Libraries, external APIs, dependency manifests**: `.agent/when/external-library.md`, §In `/review`.
- **A spec of a `feature` / `architecture-change`** (AC-10): every entry of `## Domain Decisions` begins with `[DECISION]`, `[TRADEOFF]` or `[CONSTRAINT]`, at most 10 entries; else a **review warning** that names the entry or the count ("Prune before /ship"). No such section: say that `/ship` will have nothing to consolidate, and suggest the key decisions. None of this blocks.
- **The framework itself** (`AGENTS.md`, `.agent/`, a new MUST or gate): `.agent/when/framework-files.md`.

## Error Observability Compliance (§5.2a)

For each `catch` / error-handling block in the changed files, verify:

1. **Logging call exists**, and the logger is **production-observable**: the project's production logger, not a debug-only API (`engineering_guardrails.md §5.2a`, also for what is exempt).
2. **Error context is actionable**: the error type, relevant identifiers and the operation that failed (not just `"error occurred"`).

No identifiable production logging strategy in the project (no logger framework, no crash reporter): flag *"⚠️ No production-observable error sink identified in this project. Errors in catch blocks may be invisible in release builds. Resolve before `/ship`."*

## Security Scan (MANDATORY — Auto-Enforced)

Execute `.agent/rules/security_guardrails.md` §1–§4 against all changed files:

1. **Always-On Checks** (every review): Broken Access Control (A01), Cryptographic Failures (A02), Injection (A03), Secret Detection (§3).
2. **Context Checks** (when relevant code touched): A04–A10 per trigger rules in security_guardrails.md §2.
3. **Dependency Check** (§4): If any dependency manifest changed, flag new dependencies.

### Security Verdict

- Any **CRITICAL/HIGH** finding → Review verdict = **Not Ready**. MUST fix before proceeding.
- **MEDIUM** findings → Report in review output and record in Work Log `## Known Risk`; does not block.
- **LOW** findings → Informational only.
- Output findings using format defined in security_guardrails.md §5.

## Red Team Scan (Auto-Triggered — Classification-Based)

AI MUST do this after the Security Scan: the matrix in `.agents/skills/red-team-adversarial/SKILL.md` §When to Use says which mode goes with the `Classification:` of the log; execute that mode.

### Red Team Verdict (separate from Security Verdict)

- **CRITICAL** Red Team finding → Review verdict = **Not Ready**. MUST fix before proceeding.
- **HIGH** Red Team finding → Does NOT block. MUST record risk decision in Work Log `## Red Team Findings` section. Recommend using `/decide` to document accept/defer rationale.
- **MEDIUM / LOW** Red Team finding → Advisory only.

Format: the Red Team Report of the skill file.

## Burden of Proof Protocol (ALL non-tiny-fix classifications)

> **Core principle**: Every claim of correctness starts as **UNPROVEN**. The reviewer must cite concrete evidence to flip it to PASS.

**Invariants** (`never`, `always`, `unique`, `not reused`): code evidence alone leaves the row `✗ UNPROVEN` — only a test or run that hits the boundary (empty, last/largest, repeat) proves one.

### For feature / architecture-change (Spec-Based)

Cross-reference implementation against EVERY AC in the referenced `docs/specs/<feature>.md`:

0. Compare the ACs once with the Work Log's `User request (verbatim)` (absent in a legacy log: note it and skip). A stated constraint that no AC or Non-goal covers and no later user-approved change superseded is a spec gap: `NOT READY`, routed to `plan.md` §Spec Feedback Loop.

1. List all ACs. Each starts as `✗ UNPROVEN`. Add the ACs of `shipped` specs the plan names that the diff touches: a diff that departs from one is a finding, except as `engineering_guardrails.md §4.2` allows.
2. For each AC, the reviewer MUST provide **specific evidence**:
   - Code evidence: `file:line` reference proving the AC is implemented
   - Test evidence: test name or test output proving the AC is verified
   - Output evidence: terminal output or screenshot proving the AC works
3. Evidence provided → flip to `✅ PROVEN (evidence: <citation>)`.
4. Evidence insufficient or missing → remains `✗ UNPROVEN`.
5. Partial evidence → `⚠️ PARTIAL (evidence: <citation>, gap: <what's missing>)`.

**Gate rule**: Any AC remaining `✗ UNPROVEN`, or `⚠️ PARTIAL` without `[NEEDS_HUMAN]`, → STOP (a gap note is not a tag). Cannot proceed to `/test` until resolved or deferred via `[NEEDS_HUMAN]` with the user's acknowledgment cited in the row.

### For quick-win / hotfix (Behavioral)

1. Extract the task's expected behavioral change from Work Log `## Task Description`.
2. The reviewer MUST cite evidence that the change works:
   - Before/after behavior observed in a run (command + result line); for a change no runner exercises, the named reason (docs/config only, or which runner is missing) plus `file:line`
   - Root cause addressed (for hotfix): cite the specific fix location
3. No evidence → `✗ UNPROVEN` → cannot proceed.

### Evidence Output Format

```
## Burden of Proof
| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| AC-1 | [description] | ✅ PROVEN | `src/foo.dart:42` implements X; `test/foo_test.dart:15` verifies |
| AC-2 | [description] | ✗ UNPROVEN | No test covers edge case Y |
| AC-3 | [description] | ⚠️ PARTIAL | `src/bar.dart:10` implements, but no test — [NEEDS_HUMAN] (user ack: chat 2026-05-02) |
```

After completing the table and the Self-Check Protocol below, emit the Gate Receipt in `## Gate Evidence`:

- **If every row is `✅ PROVEN` or tagged `[NEEDS_HUMAN]`** with the user's acknowledgment cited: `- Gate: review | Verdict: PASS | Classification: <tier> | Timestamp: <ISO>`
- **Otherwise** the review is incomplete: the receipt MUST be `NOT READY`, not `PASS`, by `## Reverse Transition` below.

## Self-Check Protocol (Auto — Before Presenting Results)

AI MUST verify its own review before outputting:

1. **Scope check**: List every file changed. Any file NOT in the original plan? Flag it.
2. **Regression check**: For each changed function/export, state: "Callers: [list]. Breaking change: yes/no."
3. **Proof check**: a Red Team or Security observation of any severity that contradicts a `✅ PROVEN` row reverts it to `✗ UNPROVEN`; any `✗ UNPROVEN` or `⚠️ PARTIAL` row without `[NEEDS_HUMAN]` makes the receipt `NOT READY`; so does a tag with no acknowledgment cited.

## Output Format

**Chat response leads with the Burden of Proof table. Everything else is terse.**

Required chat content (in this order):
1. **Burden of Proof table** (mandatory — see §Burden of Proof Protocol). Table only; no prose preamble.
2. **Issues** — 1 line per issue: `<severity>: <file:line> — <1-line>`. If none: `Issues: none`.
3. **Security** — 1 line. If none: `Security: clean`. Findings detail goes to Work Log.
4. **Red Team** — 1 line (only if triggered). Findings detail goes to Work Log.
5. **External Refs** — `verified | missing | stale` with count.
6. **Verdict** — `Ready to commit: yes | no`. If `no`, 1-line reason.

Compression rules:
- Delta-only: what changed since `/implement`; no task description, plan or AC prose.
- "Fix suggestions" go to Work Log `## Review Feedback`, not into the chat unless the user asks.

Findings that stay open after this session go to the backlog: `.agent/when/backlog.md`. A review the user ran outside this phase (e.g. a paid cloud multi-agent review) goes to Work Log `## External References` as `External Review: <tool> <run-id> — <verdict>`. It counts toward Burden of Proof only if the user confirms it applies to current head. Never start a paid review yourself.

## Reverse Transition (Not Ready Verdict)

If verdict = **Not Ready**, the agent MUST execute the reverse transition before closing the review session:

1. Update Work Log `Current Phase: implement` (do NOT leave it as `review`).
2. Append to `## Phase Summary`: `- review: Not Ready — [blocking issues list] — routed back to implement`.
3. Record the reverse edge in `## Gate Evidence`: `- Gate: review | Verdict: NOT READY | Classification: <classification> | Transition: REVIEWED→IMPLEMENTING | Timestamp: <ISO>`.
4. State clearly to the user: "Route back to `/implement` to address: [list of blocking issues by severity]."
