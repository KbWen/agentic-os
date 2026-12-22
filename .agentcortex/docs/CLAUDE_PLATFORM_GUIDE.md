# Claude Platform Guide

## Scope

This guide adds a minimal Claude-compatible entry while keeping Agentic OS governance canonical in:

- `AGENTS.md`
- `.agent/rules/*.md`
- `.agent/workflows/*.md`

## Handoff Timing

Handoff timing is governed by the cross-platform SSoT — `AGENTS.md §Context Pruning` (context occupancy + phase boundary, not turn-count), with Claude-specific caching/compaction nuance in `.agentcortex/docs/guides/token-governance.md §6.1` (Claude: prefix cache 0.1×, 5-min default TTL, compaction reuses prefix).

## Design Principle

- Do not fork core rules for Claude.
- Use `CLAUDE.md` and `.claude/commands/*.md` as prompt adapters only.
- Keep state and evidence in the same paths as other platforms.

## Required Files

- `CLAUDE.md`
- `.claude/commands/bootstrap.md`
- `.claude/commands/plan.md`
- `.claude/commands/implement.md`
- `.claude/commands/review.md`
- `.claude/commands/test.md`
- `.claude/commands/handoff.md`
- `.claude/commands/ship.md`

## Phase Shims (Skill Injection)

`.claude/agents/acx-*.md` are thin custom subagent shims that use Claude Code's native `skills:` frontmatter, intended to inject agentic-os skills into spawned subagents at startup (a 2026-12-22 runtime check saw no skill body delivered; a fix is open). The skill lists target the context-propagation gap: subagents do not inherit skills from the parent session. A shim with no skills is a named phase executor, mirroring `.codex/agents/acx-*.toml`. The 5-Gate completion check is not a skill; it is loaded at every phase entry with `.agent/workflows/shared-contracts.md`.

| Shim | Phase | Skills injected | Model |
|---|---|---|---|
| `acx-implementer.md` | /implement | — | inherit |
| `acx-reviewer.md` | /review | red-team-adversarial | inherit |
| `acx-tester.md` | /test | test-driven-development | inherit |
| `acx-handoff.md` | /handoff | — | inherit |
| `acx-shipper.md` | /ship | production-readiness | inherit |

**Model**: every shim uses `model: inherit`, so a subagent runs on the session's model and the user's model choice (and its cost) carries into delegated phases. A pinned model silently upgraded haiku users, and `acx-reviewer`'s Opus pin cost about $6 of the governed arm's $20 in the 2026-10-20 lifecycle pilot (backlog #236); pin one only with a measured reason.

**Design rule**: shim bodies are ≤5 lines pointing to the canonical workflow file. All logic lives in `.agent/workflows/`. If phase rules change, update the workflow — not the shim.

**Validation**: `validate.sh` and `validate.ps1` verify that all skill names in shim frontmatter that map to `.agent/skills/<name>/` have a corresponding `SKILL.md` body.

## Usage

1. Open Claude and paste the startup prompt from `CLAUDE.md`.
2. Use templates in `.claude/commands/` for each phase.
3. Preserve the same gate/evidence expectations as Codex/Antigravity.

## Validation

Run:

```bash
./.agentcortex/bin/validate.sh
```

This checks that Claude adapter files are present and that canonical governance files still exist.
