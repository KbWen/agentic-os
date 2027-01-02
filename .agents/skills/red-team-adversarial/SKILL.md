---
name: red-team-adversarial
description: Adversarial security and resilience analysis — auto-triggered during /review and /test based on task classification. Provides attack surface analysis, boundary testing, auth bypass attempts, dependency chain attacks, and Beast Mode stress testing.
---

# Red Team / Adversarial Testing

## Ironclad Rules

1. Only in `/review` and `/test`.
2. **Severity honesty**: CRITICAL only with a concrete, exploitable attack path and its evidence (file:line). Speculative risks are HIGH at most.
3. **Additive only**: these findings come on top of the OWASP scan (`security_guardrails.md`) and never replace, contradict or override its findings.

## When to Use (Auto-Trigger Matrix)

| Classification | `/review` | `/test` |
|---|---|---|
| `tiny-fix`, `quick-win` | — | — |
| `hotfix` | Lite Red Team | Lite Adversarial (1-2 cases) |
| `feature` | Full Red Team | Adversarial Cases |
| `architecture-change` | Full Red Team | Adversarial Cases + Beast Mode, never skipped |

## Modes

### Lite Red Team (hotfix)

Only the fix point: does the fix itself open a new attack surface (a changed error behavior, a changed fallback)? Can the old behavior still be used to get around it (a race in the fix window)? Report every distinct actionable finding; group repeated instances of one root cause.

### Full Red Team (feature / architecture-change)

All changed files:

1. **Attack surface**: new endpoints, inputs, data flows, dependencies, integrations; changed trust boundaries.
2. **Boundaries**: what happens at the extremes (empty, too long, wrong type, odd characters)?
3. **Authorization bypass**: direct object reference (IDOR), privilege escalation, a check missing on another code path, a manipulated token or session.
4. **Dependency chain**: typosquatting, risks in transitive dependencies; known CVEs and maintenance: `security_guardrails.md` §4.

### Beast Mode (architecture-change only)

In addition to Full Red Team: concurrency, resource exhaustion, fault injection. What to look at, and the output format: `references/beast-mode.md`.

## Output Formats

In `/review`, after the Security Findings (what each severity means for the verdict: `review.md §Red Team Scan`):

```markdown
## Red Team Findings

### [CRITICAL|HIGH|MEDIUM|LOW] — [Attack Vector]: [Brief Description]
- **File**: [path:line]
- **Attack Scenario**: [1-2 line attack narrative]
- **Impact**: [What attacker gains]
- **Mitigation**: [Concrete fix]
```

In `/test`:

```markdown
## Adversarial Test Cases

| # | Category | Input / Scenario | Expected Behavior | Priority |
|---|----------|------------------|--------------------|----------|
| 1 | Boundary | [extreme input]  | [should reject/handle] | HIGH |
| 2 | AuthZ Bypass | [bypass attempt] | [should deny] | CRITICAL |
```

In the Work Log, `## Red Team Findings` (`--red-team` of the record command), always:

```markdown
- [date] /review: [N] findings ([severity breakdown])
- [date] /test: [N] adversarial cases generated
- HIGH risk decisions: [accepted/deferred — see /decide #N]
```
