---
description: "Full flow, step 4: look for bugs, security holes and missed rules. Changes no product code."
---
# /review

Conduct strict review of current changes.

**Did another agent start you as its reviewer?** Write nothing, start no other agent and go straight to `What Blocks`; what stands before it is for the agent that started you.

## Phase Verification

Enter and leave it per `shared-contracts.md §Every Phase` (`Recommended Skills`, `step review`). **No Work Log, because the code came from a request without a command**: review the diff, the spec and the project rules, write no log or receipt, and skip this; the findings go into your answer. Nothing to review (no diff, no branch ahead of the main one, nothing named): say so and ask what.

## Skill-Aware Review (Pre-Check)

The checklists for `/review` in the skills of this phase are additional review criteria.

## Who Reviews

You, by the sections below. Write `Reviewer: same session` in `## Review Feedback`, and say in the closing message that the review was your own.

An `architecture-change`, or any change for which the user wants somebody other than you to review: a subagent that did not write the code, started with the prompt in `.agent/when/second-reviewer.md`.

- `architecture-change` and trust-boundary work: the review MUST add at least one external signal: WebFetch of authoritative published sources, `/ask-openrouter` to a different vendor, OR human review. A second agent of the same vendor has the same blind spots.

## What Blocks

- When a review is `Not Ready` stands in the sections below. A blocking finding also names what it breaks (a rule of the spec, the user's words, the design, a project or security rule), or gives an input and its wrong result. "Could be misused" alone goes on the list and does not block.
- The user's OK does not turn a NOT READY into a PASS, except for a row they accept as `[NEEDS_HUMAN]`. A second round with a subagent: `.agent/when/second-reviewer.md`.

## Minimum Checks

Look at ALL changed files; a miss of critical or high severity blocks:

| Axis | Severity if missed |
|---|---|
| **Correctness**: does what it claims, edge cases, error paths | Critical |
| **Security**: input checks, access, injection, secrets | Critical |
| **Performance**: N+1 queries, unbounded loops, no page size, memory leaks | High |
| **Readability**, **Architecture** (fits the existing patterns, little coupling), compatibility | Medium |

- `.agent/rules/engineering_guardrails.md` is kept. Evidence comes before the verdict (§4.5).
- **Scope**: only the changed files of this task. Any file NOT in the plan: flag it. A `status: frozen` file is read and never changed.
- **Callers** of each changed function or export: still right, or a breaking change?
- **Known Risk**: each listed mitigation is actually present in the code or evidence.
- **Errors** (§5.2a): each `catch` / error-handling block in the changed files logs to the project's production logger, with error type, relevant identifiers and the failed operation. No such logger in the project: flag *"⚠️ No production-observable error sink identified in this project. Errors in catch blocks may be invisible in release builds. Resolve before `/ship`."*

What the diff touches decides which of these files you open too:

- **What users see**: the Design Compliance Check of `.agent/when/ui.md`. No design link, a missing element or a HIGH deviation → **Not Ready**.
- **Libraries, external APIs, dependency manifests**: `.agent/when/external-library.md`, §In `/review`.
- **The framework itself** (`AGENTS.md`, `.agent/`, a new MUST or gate): `.agent/when/framework-files.md`.

## Security Scan (MANDATORY — Auto-Enforced)

Execute `.agent/rules/security_guardrails.md` §1–§4 against all changed files: A01–A03 and secrets in every review, A04–A10 when its triggers match, new dependencies when a manifest changed. Format: §5 there.

- Any **CRITICAL/HIGH** finding → Review verdict = **Not Ready**. MUST fix before proceeding.
- **MEDIUM** → in the output and in `## Security Findings`; does not block. **LOW** → informational.

## Red Team Scan (Auto-Triggered — Classification-Based)

`hotfix`, `feature`, `architecture-change`: after the Security Scan, in the mode that `.agents/skills/red-team-adversarial/SKILL.md` §When to Use names for the class.

- **CRITICAL** Red Team finding → Review verdict = **Not Ready**. MUST fix before proceeding.
- **HIGH** → does NOT block. MUST record the risk decision in `## Red Team Findings`; `/decide` documents accept or defer.
- **MEDIUM / LOW** → advisory.

## Burden of Proof Protocol (ALL non-tiny-fix classifications)

> Every claim of correctness starts as **✗ UNPROVEN**. Only concrete evidence flips it.

**Invariants** (`never`, `always`, `unique`, `not reused`): code evidence alone leaves the row `✗ UNPROVEN` — only a test or run that hits the boundary (empty, last/largest, repeat) proves one.

**feature / architecture-change**, against EVERY AC of `docs/specs/<feature>.md`:

0. Compare the ACs once with the log's `User request (verbatim)` (absent in a legacy log: note it and skip). A stated constraint that no AC or Non-goal covers and no later user-approved change superseded is a spec gap: `NOT READY`, routed to `plan.md` §Spec Feedback Loop.
1. Add the ACs of `shipped` specs that the plan names and the diff touches: a diff that departs from one is a finding, except as `engineering_guardrails.md §4.2` allows.
2. Each AC needs **specific evidence**: `file:line` that implements it, the test that verifies it, or output that proves it. Sufficient → `✅ PROVEN`. Partly → `⚠️ PARTIAL` with the gap. Else it stays `✗ UNPROVEN`.

**quick-win / hotfix**: the expected behavior from `## Task Description`, before and after, observed in a run (command + result line); for a change no runner exercises, the named reason (docs/config only, or which runner is missing) plus `file:line`. `hotfix`: also the place where the root cause is fixed.

**Gate rule**: Any row (an AC, or the expected behavior of a `quick-win` / `hotfix`) remaining `✗ UNPROVEN`, or `⚠️ PARTIAL` without `[NEEDS_HUMAN]` and the user's acknowledgment cited in the row (a gap note is not a tag) → `NOT READY`.

## Self-Check Protocol

Before you present the result: every changed file was looked at; the callers of each changed function are named; a Red Team or Security observation of any severity that contradicts a `✅ PROVEN` row reverts it to `✗ UNPROVEN`.

## Output Format

The chat answer, in this order. Everything else is terse. That means: no preamble, no task description, plan or AC prose.

```
| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| AC-1 | [description] | ✅ PROVEN | `src/foo.dart:42` implements X; `test/foo_test.dart:15` verifies |
| AC-2 | [description] | ✗ UNPROVEN | No test covers edge case Y |
| AC-3 | [description] | ⚠️ PARTIAL | `src/bar.dart:10` implements, but no test — [NEEDS_HUMAN] (user ack: chat 2026-05-02) |

Issues: <severity>: <file:line> — <1-line>, one per line | none
Security: <1 line> | clean
Red Team: <1 line, only if it ran>
External Refs: verified | missing | stale, with count
Ready to commit: yes | no — <reason>
```

Details of findings and fix suggestions go to the log, and into the chat when the user asks. Findings that stay open after this session go to the backlog: `.agent/when/backlog.md`. A review the user ran elsewhere (for example a paid cloud review) counts as evidence only if they confirm it applies to the current head: `.agent/when/second-reviewer.md`. Never start a paid review yourself.

```bash
python .agentcortex/tools/work_record.py step review --did "<verdict, spec compliance, number of findings>" --security "<finding | none: what was checked>" --red-team "<finding | none>" --feedback "Reviewer: <same session | who>"
```

## Reverse Transition (Not Ready Verdict)

`step review --verdict "NOT READY" --did "<blocking issues>" --feedback "<severity: file:line, what is wrong, fix>"`, one `--feedback` each. It leads back to implement. Say: "Route back to `/implement` to address: [list of blocking issues by severity]." In a task you carry through, go on there in the same turn.
