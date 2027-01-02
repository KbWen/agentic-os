---
name: karpathy-principles
description: Behavioral guidelines to reduce common LLM coding mistakes — Think Before Coding, Simplicity First, Surgical Changes, Goal-Driven Execution.
---

# Karpathy Coding Principles

Derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on LLM coding pitfalls.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## When to Apply

- **Classification**: quick-win, feature, architecture-change, hotfix
- **Phase**: /plan (assumption surfacing), /implement (simplicity + surgical), /review (scope audit)
- **Trigger**: All non-trivial coding tasks — this is a behavioral baseline, not a domain skill

## Checklist

During /plan:
- [ ] Assumptions stated explicitly before proposing solution
- [ ] Ambiguities surfaced — multiple interpretations presented if they exist
- [ ] Simplest viable approach chosen (justify if not the simplest)

During /implement:
- [ ] No features beyond what was asked
- [ ] No abstractions for single-use code
- [ ] Every changed line traces to the user's request
- [ ] Pre-existing code left alone unless directly required
- [ ] Success criteria defined before implementation begins

During /review:
- [ ] Diff contains only requested changes — no drive-by refactoring
- [ ] Code is not overcomplicated — could a simpler version work?
- [ ] Orphaned imports/variables from THIS change are cleaned up
- [ ] Pre-existing dead code mentioned but not deleted

## Code Simplification Checklist

When reviewing or refactoring touched lines, apply Chesterton's Fence — understand WHY before removing:

- [ ] Deep nesting (>3 levels) → extract to named functions
- [ ] Long functions (>50 lines) → split by responsibility
- [ ] Poor naming → rename to reveal intent
- [ ] Speculative abstractions → remove if only one caller exists
- [ ] Duplicate logic → extract only if 3+ occurrences (not 2)

**Simplification rules:**
- Preserve behavior exactly — simplification is NOT a feature change
- Fewer lines is not always simpler — a 1-line nested ternary is worse than a 5-line if/else
- Separate simplification commits from feature commits — never mix

The four principles in full, rationalizations to reject, anti-patterns, sources and licenses: `references/principles.md`, when a point above is not clear.

