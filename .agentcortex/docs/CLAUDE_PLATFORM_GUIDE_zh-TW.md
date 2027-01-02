# Claude 平台使用指南

## 適用範圍

本指南新增一個最小化的 Claude 相容入口，同時讓 Agentic OS 治理正本維持在：

- `AGENTS.md`
- `.agent/rules/*.md`
- `.agent/workflows/*.md`

## 接手時機（Handoff Timing）

Handoff 時機依跨平台正本 — `workflow-rules.md §Context Pruning`（context 佔用率 + 階段邊界，非輪數），Claude 特性的 caching/compaction 細節見 `.agentcortex/docs/guides/token-governance.md §6.1`（Claude：prefix cache 0.1×、預設 5 分鐘 TTL、compaction 重用 prefix）。

## 設計原則

- 不要為 Claude 分叉核心規則。
- `CLAUDE.md` 與 `.claude/commands/*.md` 僅作為 prompt adapter。
- state 與 evidence 維持與其他平台相同的路徑。

## 必要檔案

- `CLAUDE.md`
- `.claude/commands/bootstrap.md`
- `.claude/commands/plan.md`
- `.claude/commands/implement.md`
- `.claude/commands/review.md`
- `.claude/commands/test.md`
- `.claude/commands/handoff.md`
- `.claude/commands/ship.md`

## 階段 Shim

`.claude/agents/acx-*.md` 是輕量的 custom subagent shim。每個都是具名的階段執行者，執行一個 `.agent/workflows/<phase>.md`，對應 `.codex/agents/acx-*.toml`。它們不宣告 `skills:` 預載。Claude Code 只會從 `.claude/skills/<name>/SKILL.md`、使用者的 `~/.claude/skills/` 或 plugin 解析 `skills:` 名稱，而 agentic-os 的 skills 放在 `.agents/skills/`。2026-12-22 的實際執行檢查證實，先前的 `skills:` 清單沒有送達任何 skill 本體，因此已移除（backlog #249）。被委派的 subagent 會被指示用與主 session 相同的方式載入 skills：在階段進入時，依 Work Log 的 `Recommended Skills`，照 `.agent/workflows/shared-contracts.md §Phase-Entry Skill Loading` 載入。這是 agent 要遵循的指示，不是自動注入。5-Gate 完成前檢查不是 skill，它隨 `shared-contracts.md` 在每個階段進入時載入。

| Shim | 階段 | Model |
|---|---|---|
| `acx-implementer.md` | /implement | inherit |
| `acx-reviewer.md` | /review | inherit |
| `acx-tester.md` | /test | inherit |
| `acx-handoff.md` | /handoff | inherit |
| `acx-shipper.md` | /ship | inherit |

**模型**：每個 shim 都用 `model: inherit`，subagent 跟著 session 的模型跑，使用者選的模型（和它的成本）會帶進被委派的階段。過去固定的模型會把 haiku 使用者悄悄升級，而 `acx-reviewer` 固定 Opus，在 2026-10-20 的生命週期模擬裡占了治理組約 $20 中的 $6（backlog #236）；除非有量測過的理由，不要再固定模型。

**設計守則**：shim 本體 ≤5 行，只指向 canonical workflow 檔案。所有邏輯都在 `.agent/workflows/`。階段規則變更時，更新 workflow，而非 shim。

**驗證**：當 shim 的 `skills:` 列出 agentic-os 的 skill（有 `.agent/skills/<name>` stub 的那種），卻沒有 `.claude/skills/<name>/SKILL.md` 時，`validate.sh` 與 `validate.ps1` 會 FAIL，因為 Claude Code 對它什麼都不會載入。其他名稱（你自己的或 plugin 的 skill）不檢查。

## 使用方式

1. 在專案裡開啟 Claude Code，它會自動載入 `CLAUDE.md`，再由它載入 `AGENTS.md`。
2. 各階段使用 `.claude/commands/` 中的 template。
3. 維持與 Codex/Antigravity 相同的 gate/evidence 要求。

## 驗證

執行：

```bash
./.agentcortex/bin/validate.sh
```

此檢查會確認 Claude adapter 檔案存在，且 canonical 治理檔案仍然存在。
