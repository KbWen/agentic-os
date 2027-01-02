# Claude Platform Guide

## Scope

This guide adds a minimal Claude-compatible entry while keeping Agentic OS governance canonical in:

- `AGENTS.md`
- `.agent/rules/*.md`
- `.agent/workflows/*.md`

## Handoff Timing

Handoff timing is governed by the cross-platform SSoT — `workflow-rules.md §Context Pruning` (context occupancy + phase boundary, not turn-count), with Claude-specific caching/compaction nuance in `.agentcortex/docs/guides/token-governance.md §6.1` (Claude: prefix cache 0.1×, 5-min default TTL, compaction reuses prefix).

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

## Phase Shims

`.claude/agents/acx-*.md` are thin custom subagent shims. Each is a named phase executor that runs one `.agent/workflows/<phase>.md`, mirroring `.codex/agents/acx-*.toml`. They declare no `skills:` preload. Claude Code resolves a `skills:` name only from `.claude/skills/<name>/SKILL.md`, the user's `~/.claude/skills/` or a plugin, and agentic-os ships its skills under `.agents/skills/`. A 2026-12-22 runtime check confirmed that the earlier `skills:` lists delivered no skill body, so they were removed (backlog #249). A delegated subagent is directed to load skills the way the main session is: at phase entry, from the Work Log's `Recommended Skills`, per `.agent/workflows/shared-contracts.md §Phase-Entry Skill Loading`. That is an instruction the agent follows, not an injection. The 5-Gate completion check is not a skill; it is loaded at every phase entry with `shared-contracts.md`.

| Shim | Phase | Model |
|---|---|---|
| `acx-implementer.md` | /implement | inherit |
| `acx-reviewer.md` | /review | inherit |
| `acx-tester.md` | /test | inherit |
| `acx-handoff.md` | /handoff | inherit |
| `acx-shipper.md` | /ship | inherit |

**Model**: every shim uses `model: inherit`, so a subagent runs on the session's model and the user's model choice (and its cost) carries into delegated phases. A pinned model silently upgraded haiku users, and `acx-reviewer`'s Opus pin cost about $6 of the governed arm's $20 in the 2026-10-20 lifecycle pilot (backlog #236); pin one only with a measured reason.

**Design rule**: shim bodies are ≤5 lines pointing to the canonical workflow file. All logic lives in `.agent/workflows/`. If phase rules change, update the workflow — not the shim.

**Validation**: `validate.sh` and `validate.ps1` FAIL when a shim's `skills:` names an agentic-os skill (one with a `.agent/skills/<name>` stub) that has no `.claude/skills/<name>/SKILL.md`, because Claude Code would load nothing for it. Other names (your own or plugin skills) are not checked.

## Usage

1. Open Claude Code in the project; it loads `CLAUDE.md`, which loads `AGENTS.md`.
2. Use templates in `.claude/commands/` for each phase.
3. Preserve the same gate/evidence expectations as Codex/Antigravity.

## Validation

Run:

```bash
./.agentcortex/bin/validate.sh
```

This checks that Claude adapter files are present and that canonical governance files still exist.
