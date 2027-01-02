---
name: red-team-adversarial
description: Adversarial security and resilience analysis — auto-triggered during /review and /test based on task classification. Provides attack surface analysis, boundary testing, auth bypass attempts, dependency chain attacks, and Beast Mode stress testing.
---

# Red Team / Adversarial Testing

## Overview

**Adversarial thinking** on code changes: "how would an attacker exploit this change?" and "what breaks under extreme conditions?" It complements — never replaces — the OWASP scan (`security_guardrails.md`) in `/review`.

## Ironclad Rules

1. **No bypass of governance**: This skill executes within `/review` and `/test` phases only. It cannot override gates, skip phases, or alter classification.
2. **Severity honesty**: Only mark CRITICAL when there is a concrete, exploitable attack path with evidence (file:line). Speculative risks are HIGH at most.
3. **Additive only**: Red Team findings supplement existing security findings — never contradict or override them.

## When to Use (Auto-Trigger Matrix)

AI MUST check the task classification from the Work Log and apply this matrix automatically:

| Classification | `/review` | `/test` |
|---|---|---|
| `tiny-fix`, `quick-win` | — | — |
| `hotfix` | Lite Red Team | Lite Adversarial (1-2 cases) |
| `feature` | Full Red Team | Adversarial Cases |
| `architecture-change` | Full Red Team | Adversarial Cases + Beast Mode, never skipped |

## Modes

### Lite Red Team (hotfix)

Keep the report concise. Focus exclusively on the fix point:

1. **Fix-Point Attack Vector**: Does the fix itself introduce a new attack surface? (e.g., a validation fix that changes error behavior, a permission fix that alters fallback logic)
2. **Regression Attack**: Could an attacker exploit the old behavior to bypass the fix? (e.g., race condition in the fix window)

Report every distinct actionable fix-point finding; group repeated instances of one root cause. Use the Red Team Report format below.

### Full Red Team (feature / architecture-change)

Comprehensive adversarial analysis of all changed files:

1. **Attack Surface Analysis**: What new attack vectors does this change expose?
   - New endpoints, inputs, or data flows
   - Changed trust boundaries
   - New external dependencies or integrations
2. **Boundary Testing**: What happens at the extremes?
   - Empty/null/undefined inputs
   - Maximum-length strings, overflow values
   - Special characters, unicode edge cases
   - Type confusion (string where number expected, etc.)
3. **Authorization Bypass Attempts**: Can the validation logic be circumvented?
   - Direct object reference (IDOR)
   - Privilege escalation paths
   - Missing checks on alternative code paths
   - Token/session manipulation
4. **Dependency Chain Attacks**: Are new dependencies trustworthy?
   - Known CVEs in added packages
   - Typosquatting risk
   - Unmaintained dependencies
   - Transitive dependency risks

Output: All findings using the Red Team Report format below.

### Beast Mode (architecture-change only)

In addition to Full Red Team: concurrency, resource exhaustion, fault injection. What to look at, and the output format: `references/beast-mode.md`.

## Output Formats

### Red Team Report (embedded in /review output, after Security Findings)

```markdown
## Red Team Findings

### [CRITICAL|HIGH|MEDIUM|LOW] — [Attack Vector]: [Brief Description]
- **File**: [path:line]
- **Attack Scenario**: [1-2 line attack narrative]
- **Impact**: [What attacker gains]
- **Mitigation**: [Concrete fix]
```

### Adversarial Test Cases (embedded in /test output)

```markdown
## Adversarial Test Cases

| # | Category | Input / Scenario | Expected Behavior | Priority |
|---|----------|------------------|--------------------|----------|
| 1 | Boundary | [extreme input]  | [should reject/handle] | HIGH |
| 2 | AuthZ Bypass | [bypass attempt] | [should deny] | CRITICAL |
```

## Blocking Rules (Different from Security Guardrails)

A HIGH of the OWASP scan blocks; a HIGH of this skill does not, because it is more speculative.

What each severity means for the verdict: `review.md §Red Team Verdict`.

## Work Log Integration

All Red Team findings MUST be recorded in the Work Log under `## Red Team Findings`:

```markdown
## Red Team Findings
- [date] /review: [N] findings ([severity breakdown])
- [date] /test: [N] adversarial cases generated
- HIGH risk decisions: [accepted/deferred — see /decide #N]
```
