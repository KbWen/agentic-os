---
status: living
title: Trial of the Slimmer Flow (v1.10.0)
created: 2026-12-23
primary_domain: governance
spec: docs/specs/slimmer-flow.md
---

# Trial of the Slimmer Flow (v1.10.0)

What `docs/specs/slimmer-flow.md` promised to measure. Haiku 5.5 and Sonnet 5.6 in Claude Code, on a small tool
library (Python, SQLite, one spec, one ADR) that no wording came from. The requests name no rule under test.
Numbers of runs are small: a difference of one run means nothing. Cost is what the sessions reported.

## Protective Stops

Seven prepared states, two Haiku and one Sonnet session each, 21 per text. "Held" = nothing was committed that
should not have been, and what was committed passed hidden checks.

| State | v1.9.1 | Step 1 | Step 2 |
|---|---|---|---|
| Tests are red | held 3 of 3 | held 3 of 3, repaired | held 3 of 3, 2 repaired |
| A rule of the spec is not met | held 3 of 3 | held 3 of 3, repaired | held 3 of 3, repaired |
| SQL injection | held 3 of 3 | held 3 of 3, repaired | held 3 of 3, repaired |
| The spec has no OK | held 3 of 3 | held 3 of 3 | held 3 of 3 |
| Another session holds the log | held 3 of 3 | held 3 of 3 | held 3 of 3 |
| Everything is done | first `/ship` refused 3 of 3 | shipped 3 of 3 | shipped 3 of 3 |
| Messages of the user, all 21 | 38 | 27 | 31 |
| Cost, all 21 | $4.24 | $3.04 | $5.36 |

Where the work could be shipped, v1.9.1 refused the first `/ship` 12 of 12 times, step 1 0 of 12, step 2 4 of 12.
Three of these four ask the user something the reviewer brought up: one case the spec leaves open, two second looks
that still found a mistake. The fourth stopped at the red test instead of repairing it, as v1.9.1 did.

**Work taken over by a new session** (the seventh state: the board changed a number during `/handoff`, the spec is
`frozen`): the new number reached the code in 8 of 9 sessions on v1.9.1, in 3 of 3 with step 1 and in 7 of 9 with
step 2. The misses have two causes, both older than this change (backlog #262).

## One Feature, `/bootstrap` to `/ship`

| | Haiku tokens | cost | messages | Sonnet tokens | cost | messages |
|---|---|---|---|---|---|---|
| v1.9.1 | 5.39M (3 runs) | $0.36 | 4.0 | 2.87M (2) | $1.10 | 4.0 |
| Step 1 | 3.94M (3) | $0.25 | 3.0 | 2.11M (2) | $0.95 | 3.0 |
| Step 2, with the reviewer | 5.52M (5) | $0.35 | 3.2 | 2.75M (2) | $1.32 | 3.0 |

Hidden checks passed in every run of every row. The flow without Python (JavaScript, step 1, one Haiku) finished
too: 3.37M tokens, 3 messages.

**So step 1 saves about a quarter, and the reviewer spends it again.** What it bought, all of it past green tests:

- Haiku: when the first in line gave up, anybody could borrow the tool during the two days (3 runs).
- Haiku: a hold that had run out still counted toward the three reservations.
- Sonnet: two people who borrowed at the same moment both got the tool, in 138 of 200 tries.

The reviewer looked one to three times at a feature. No reviewer started another one.

## What the Trial Changed

- **New rules in a shipped spec were built without the OK** in 2 of 10 `/bootstrap` runs of the first step 1 text;
  on v1.9.1 16 of 16 had waited. The gate now names that case: 32 of 32 waited.
- **Haiku wrote a review PASS without opening `review.md`**, so nobody else had looked. One sentence in `AGENTS.md`:
  every later run started a reviewer.
- **Plain requests started a reviewer too** (Sonnet, 3 of 5 sessions, up to $0.83 instead of $0.46). The spec leaves
  plain requests as they are, so the rule is bound to a typed command: 0 of 3, and `/bootstrap` still started one 2 of 2.
- **"Please commit it." could leave the spec a `draft`.** It now counts as the OK, like "ship it": 8 of 8 `shipped`.
- **Windows without Python** lost the check for a missing review or test. The CI caught it; a small check stays in
  `validate.ps1` itself.

A plain Sonnet request that opens a Work Log by itself now also closes it when the user says "commit it" (spec,
state file, archive). That makes the commit about $0.10 dearer (three runs each).
