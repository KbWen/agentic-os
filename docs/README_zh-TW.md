<h1 align="center">Agentic OS</h1>

<p align="center"><strong>讓 AI 照你專案的規則寫程式。</strong></p>

<p align="center">
  <a href="https://github.com/KbWen/agentic-os/releases"><img src="https://img.shields.io/github/v/release/KbWen/agentic-os?style=flat-square&label=release" alt="Release"/></a>
  <a href="https://github.com/KbWen/agentic-os/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/KbWen/agentic-os/validate.yml?branch=main&style=flat-square&label=CI" alt="CI"/></a>
  <a href="https://github.com/KbWen/agentic-os/actions/workflows/security.yml"><img src="https://img.shields.io/github/actions/workflow/status/KbWen/agentic-os/security.yml?branch=main&style=flat-square&label=Security" alt="Security"/></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/license-MIT-22c55e?style=flat-square" alt="MIT"/></a>
  &nbsp;·&nbsp;
  <a href="../README.md">English</a> ·
  <a href="../CONTRIBUTING.md">Contributing</a> ·
  <a href="../CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img src="assets/request-demo-zh.gif" alt="使用者請 agent 幫待辦清單加上優先順序。agent 寫規格、改程式，6 項測試通過。使用者說「出貨」之後才提交。" width="820"/>
</p>

Agentic OS 是一套給 AI coding agent 的治理框架，用工作流程、交付閘門與工程護欄，讓 agent 照規則開發。所有檔案都放在你的 repo 裡，支援 Claude Code、Codex、Cursor、Copilot、Antigravity，以及任何讀得懂 Markdown 的 agent。我們用 Claude 模型實測。

## 功能

- **先寫規格再寫程式**：新功能會在 `docs/specs/` 寫一頁規格，之後有變更就改同一份。
- **遵守專案規則**：登入、API、資料庫、UI 各有規則檔，agent 寫程式前會先讀對應的那份。
- **記憶存在 repo**：規格、決策、待辦都是檔案，換對話或換 agent 都能接手。
- **你說了才提交**：說「出貨」後會跑測試、檢查金鑰，只提交這次的檔案。
- **金鑰掃描**：commit 裡有金鑰時 git hook 會擋下，CI 也能跑同樣的掃描。
- **重要任務走完整流程**：`/bootstrap` 會依任務大小跑計畫、實作、審查、測試。只要工具能開第二個 agent，功能就由沒寫這段程式的那一個來審查。
- **內建 13 份檢查清單**：TDD、除錯、登入安全、API 設計、資料庫遷移等，依任務類型載入。

## 安裝

```bash
git clone https://github.com/KbWen/agentic-os.git
bash agentic-os/installers/deploy_brain.sh --dry-run /path/to/your-project   # 預覽
bash agentic-os/installers/deploy_brain.sh /path/to/your-project             # 安裝
```

專案裡已經有 `AGENTS.md` 或 `CLAUDE.md` 的話，你的會保留，新的會存在旁邊，檔名結尾是 `.acx-incoming`。兩份合併後規則才會載入，可以請 agent 幫你合併。其他同名的檔案（例如 `.claude/commands/review.md`）會先備份成 `.acx-local` 再換掉。

Windows、更新和客製化，請看[安裝與使用](INSTALL.md)。

## 使用

在專案裡打開 agent，直接說要做什麼。

| 想做的事 | 怎麼說 |
|:---|:---|
| 加功能、改規則、修 bug | 直接講，例如「幫待辦清單加上優先順序」 |
| 提交 | 「出貨」 |
| 設定技術選擇和專案規則 | `/app-init` |
| 了解既有專案 | `/audit` |
| 規劃新產品 | `/spec-intake` 加上你的想法 |
| 做登入、付款等高風險功能 | `/bootstrap <任務>` |
| 只跑其中一步 | `/plan`、`/review`、`/test` |

專案規則也可以自己寫，在對應檔案的 `## Project rules` 底下一行一條，例如 `.agents/skills/api-design/SKILL.md`：

```markdown
## Project rules

- 清單一頁 20 筆
- 找不到 id 就回 404
```

回覆最後有 `⚡ ACX`，代表規則已載入。沒看到的話，先說「讀 `AGENTS.md` 並遵循它」。

所有指令：[Reference](reference.md#commands)。

## 開啟檢查

安裝後預設是關閉的。開啟這個 git hook，每次 commit 前會掃描金鑰，並檢查規則檔是否完整：

```bash
cp .githooks/pre-commit.guard-ssot.sample .githooks/pre-commit
chmod +x .githooks/pre-commit && git config core.hooksPath .githooks
```

它會取代你現有的 hook。原本就有 `AGENTS.md` 的話要先合併，不然每次 commit 都會被擋。Windows 指令看[安裝說明](INSTALL.md)，CI 看[這一節](INSTALL.md#turn-on-the-ci-floor-required-status-check)。

不用安裝也能試跑掃描：`bash agentic-os/demo/run.sh`（Windows：`pwsh agentic-os/demo/run.ps1`）。

<p align="center">
  <img src="assets/demo-gate.gif" alt="真實的金鑰閘門：agent 把外洩的 aws_access_key_id 寫進 config.env，回報「Done」；scan_credentials.py 抓到它、遮住內容，擋下這次 commit。" width="820"/>
</p>

<details>
<summary>各項檢查分別擋什麼</summary>

| 失誤型態 | 誰擋下它 | 安裝後就生效？ |
|:---|:---|:---|
| 金鑰被 commit 進歷史 | `scan_credentials.py`（上面的 demo） | **否。** 開啟 pre-commit hook（兩行指令），或把掃描加進你的 CI |
| 跳過某個階段、沒有證據 | `validate.sh` 讀 work trail，少了階段或證據就失敗 | **否。** 自己跑，或放進 pre-commit hook。work log 被 gitignore，CI 看不到它 |
| 「測試通過」但根本沒測試 | 你的 CI 跑你真正的測試套件 | 只在你的 CI 有跑測試的地方 |
| 測試記錄為通過，之後程式又改了（或那次測試其實失敗） | `record_test_run.py` 會跑測試，記下結果和當時程式碼的指紋。測試失敗卻記成通過，或改了程式沒重測就出貨，`validate.sh` 會擋；出貨前只會警告 | **否。** 要用它來跑測試。手寫的 `Test run:` 紀錄，或跑的不是真正的測試，它抓不到 |
| agent 無視工作流或 skill 檢查清單 | 沒有機器層的檢查 | 只是建議，跟 rules 檔一樣 |

</details>

## 注意事項

- agent 還是有可能不照規則做。git hook 和 CI 只擋得住上表列的項目。
- 小任務的 token 用量大約是兩倍（[實測數字](https://github.com/KbWen/agentic-os/blob/main/docs/specs/cheaper-task-start.md)）。

## 文件

- [安裝與客製化](INSTALL.md)
- [指令、skill 與架構](reference.md)
- [選擇模型](AGENT_MODEL_GUIDE_zh-TW.md)
- 平台說明：[Claude](../.agentcortex/docs/CLAUDE_PLATFORM_GUIDE_zh-TW.md)、[Codex](../.agentcortex/docs/CODEX_PLATFORM_GUIDE_zh-TW.md)
- [連接知識庫](../.agentcortex/docs/guides/connecting-a-knowledge-base.md)
- [帶入自己的設計規範](https://github.com/KbWen/agentic-os/blob/main/.agentcortex/docs/guides/bringing-your-own-design.md)
- [貢獻指南](../CONTRIBUTING.md)

## 授權

[MIT](../LICENSE)
