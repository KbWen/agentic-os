---
status: living
title: Optimization Roadmap
created: 2026-06-02
last_updated: 2026-12-23
---

# Optimization Roadmap (June 2026, closed)

**This plan is closed, nothing in it is waiting.** Every issue below is closed.
What is planned now stands in the [product backlog](specs/_product-backlog.md);
a closed row in the [archive](specs/_product-backlog-archive.md) names what would
reopen it.

This page stays for two reasons: it says why the work was grouped this way, and
other records point to the note below, which is unchanged since June. The full
plan as it was:
[version of v1.10.0](https://github.com/KbWen/agentic-os/blob/v1.10.0/docs/OPTIMIZATION_ROADMAP.md).

## The note of June 2026

> **2026-06-02 update.** A research pass first filed a large ticket set
> (#45–#64 / issues #151–#164), but most were **retracted on review** — they were
> conceptual ports with no verified problem or consumer in this repo (DELETE-bias).
> Only three survived with a demonstrated gap: token-baseline drift
> ([#157](https://github.com/KbWen/agentic-os/issues/157)), CI hardening
> ([#163](https://github.com/KbWen/agentic-os/issues/163)), and downstream
> `local_guardrails.md` ([#164](https://github.com/KbWen/agentic-os/issues/164)).
> The "candidate" lists below are **illustrative, not endorsed** — each still
> needs a verified problem + consumer before it earns a ticket. Treat
> [`specs/_product-backlog.md`](specs/_product-backlog.md) as the source of truth.

## Why it was grouped this way

1. **Growth.** Files that every session reads grew without a limit, so the cost followed the age of the project, not the size of the task.
2. **Rules that are checked.** A "must" that only the agent itself confirms is worth little. It needs a hook, a test or another observer, or it should go.
3. **Tokens.** Rules and skills were loaded in full, also for small tasks.
4. **Skills.** Taking in, routing and packaging skills, after the checks above.

## What became of it

| Track | Item | Issue | Result |
|---|---|---|---|
| 1 | Engine for the age of documents, four tiers | [#140](https://github.com/KbWen/agentic-os/issues/140) | Not built. The caps it was meant to enforce exist, and the start of a task reads less ([`cheaper-task-start.md`](specs/cheaper-task-start.md)) |
| 1 | Clean-up of the archive, rotation of `INDEX.jsonl` | [#141](https://github.com/KbWen/agentic-os/issues/141) | Not built. No session reads the archive as a whole |
| 1 | Archive for replaced entries of the domain logs | [#142](https://github.com/KbWen/agentic-os/issues/142) | Not built. One of seven logs has any |
| 1 | Folding old lines of the Spec Index | [#143](https://github.com/KbWen/agentic-os/issues/143) | The cap of 30 and the way to fold are there; folding by age was not built |
| 1 | Summaries by the model in `/ship` | [#144](https://github.com/KbWen/agentic-os/issues/144) | Not built. Nothing would read them |
| 2 | Work Log lock that blocks | [#147](https://github.com/KbWen/agentic-os/issues/147) | Shipped |
| 2 | Pipeline that checks the skills | [#146](https://github.com/KbWen/agentic-os/issues/146) | Not built. The validators already did most of it |
| - | Token baseline with a drift check | [#157](https://github.com/KbWen/agentic-os/issues/157) | Shipped |
| - | Harder CI | [#163](https://github.com/KbWen/agentic-os/issues/163) | Shipped |
| - | `local_guardrails.md` for projects | [#164](https://github.com/KbWen/agentic-os/issues/164) | Not built. `AGENTS.override.md` does this (ADR-004) |
| 4 | Skills from outside, first three | [#145](https://github.com/KbWen/agentic-os/issues/145) | Shipped |
| 4 | Decision tree for routing | [#148](https://github.com/KbWen/agentic-os/issues/148) | Not built. No wrong routing on record |
| 4 | Time stamp for the skill cache | [#149](https://github.com/KbWen/agentic-os/issues/149) | Not built. The cache hash itself was removed |
| 4 | Claude Code plugin | [#150](https://github.com/KbWen/agentic-os/issues/150) | Not built. Nobody asked for it |

Track 3 had no issue of its own. Its aim was met in another way: a task start reads less since v1.9.0, and since v1.10.0 a
request without a command needs `AGENTS.md` alone ([`slimmer-flow.md`](specs/slimmer-flow.md), Rules 13 to 15).

Items without a track stand only in the note above. The ideas without an issue were examples, as the note says. If one matters again, it starts as a new row in the backlog.
