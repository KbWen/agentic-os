# 安裝與使用

[English](INSTALL.md) | 繁體中文

Agentic OS 的完整安裝、更新與第一個任務說明。repo 的 [README](README_zh-TW.md) 只保留精簡版。

## 事前準備

| 相依工具 | 必要嗎？ | 用途 |
|:---|:---|:---|
| **Git** | 必要 | 取得並部署框架 |
| **Bash** | 必要 | 執行部署與驗證腳本（Windows 上用 [Git for Windows](https://gitforwindows.org/) 附的 Git Bash 就夠了） |
| **Python 3.9+** | 建議 | 啟用完整驗證（metadata、編碼、指令同步檢查） |
| **SHA-256 工具** | 部署時必要 | `sha256sum`、`shasum` 或 `openssl`（多數系統已預先安裝） |

> **沒有 Python？** 沒有 Python 也能部署和使用這個框架，只是驗證會以降級模式執行：需要 Python 的檢查會回報 `WARN`，而不是 `FAIL`。在 Git Bash 或 POSIX shell 裡，加上 `--no-python` 可以隱藏這些警告：`bash .agentcortex/bin/validate.sh --no-python`。在 Windows PowerShell 上，建議改用 `powershell -ExecutionPolicy Bypass -File .\.agentcortex\bin\validate.ps1 -NoPython`。

## 安裝（第一次）

```bash
# Clone Agentic OS
git clone https://github.com/KbWen/agentic-os.git

# Preview what will be deployed (no changes made)
bash agentic-os/installers/deploy_brain.sh --dry-run /path/to/your-project

# Deploy into your project
bash agentic-os/installers/deploy_brain.sh /path/to/your-project
```

**更新（第一次安裝之後）：** 安裝程式就在你的專案裡。在專案根目錄執行它，它會讀取部署清單（manifest），並自動從 GitHub 抓取最新版的框架。

```bash
bash installers/deploy_brain.sh .
```

想停在某個發行版本，而不是最新的 commit，更新時可以指定 tag：`bash installers/deploy_brain.sh --ref v1.15.0 .`（PowerShell 用 `-Ref v1.15.0`；設定環境變數 `ACX_REF` 也可以）。下次更新沒加 `--ref`，就會回到最新版本。

> **框架路徑上已經有檔案：保留，或先備份再換掉。** 如果你的專案已經有內容不同的 `AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、skill、範本或其他 scaffold 檔案，你的版本會留在原位，框架的版本則存在旁邊，檔名是 `<filename>.acx-incoming`。請自己檢查並合併，或請 AI agent 幫忙：*「把每個 .acx-incoming 合併到對應的檔案，保留我專案自己的內容，並採用框架的更新。AGENTS.md 裡的 ACX:SAFETY-FLOOR 區塊要逐字照抄，然後刪掉這些 sidecar。」*
>
> **規則載入了嗎？** 保留下來的入口檔在指向規則之前，一條規則都不會載入。`deploy` 只會把有效的檔案列在 "Platform Entry Points Ready" 底下；其他的會列在 `GOVERNANCE IS NOT ACTIVE YET` 底下，並說明要加什麼，之後每次執行 `validate` 也會再提醒一次。如果是你自己的 `CLAUDE.md` 或 `GEMINI.md`，加一行就夠：`@AGENTS.md`。部署和驗證看的都是檔案本身，所以沒合併就刪掉 sidecar，提醒也不會消失。
>
> **之後更新時**，你改過的檔案只有在兩種情況下會產生 sidecar：框架在上次提供之後又改了那個檔案，或上次的 sidecar 還在。合併後刪掉它，在框架下次修改之前就不會再出現。摘要會把這類檔案標示為 `kept with your edits`；`updated` 只計算真的有寫入的檔案。sidecar 已被 gitignore，隊友 clone 下來不會有，所以負責升級的人應該先合併再 commit。想重新取得某個保留檔案的框架版本，把你的檔案改名，再重新執行部署。
>
> 規則、工作流程、工具、`.claude/commands/` 和其他核心檔案以框架版本為準：這些路徑上如果已經有內容不同的檔案，會先逐位元組複製到 `<filename>.acx-local`，再換掉。部署時每個被換掉的檔案都會印出一行 `[OVERWRITE]`；如果有檔案無法備份，會在換掉它之前停下來。部署完成後，`.acx-local` 檔案會被 gitignore；對沒有納入 git 追蹤的檔案來說，這份備份可能是唯一的副本。它只保留最近一次被換掉的版本：之後的更新如果又換掉同一個檔案，備份就會被覆寫，所以想留的備份請在更新前先移到別處。第一次安裝絕不會覆寫既有的 `.acx-local`，它會停下來，請你先把檔案移開。要還原，把 `<filename>.acx-local` 複製回 `<filename>`；要讓你的修改在之後的更新中留下來，請把它們移到 `AGENTS.override.md` 或 `custom-*` skill。

> **Monorepo／多套件？** 一次部署管理**一個專案根目錄**，也就是在你指定的目標建立單一的 `.agentcortex/` 狀態機（SSoT、Work Log、規格）。Agentic OS 刻意**不**把共用狀態拆給各個子套件（ADR-004/005）。在 monorepo 裡，你可以選一個根目錄來管理，也可以每個套件各自部署（每個子專案有自己獨立的 `.agentcortex/`）；並列的部署之間不共用 SSoT。

> **由 AI agent 安裝：** 如果你要請 AI 助理安裝 Agentic OS，把這份檔案指給它看。上面的指令結果是確定的，不需要針對平台另外判斷。

**選用的本機 pre-commit 驗證：** 啟用內附的 Git hook 範例，每次 commit 前就會執行 Agentic OS 驗證。

```bash
cp .githooks/pre-commit.guard-ssot.sample .githooks/pre-commit
chmod +x .githooks/pre-commit
git config core.hooksPath .githooks
```

在 Windows 上，用 PowerShell 設定：

```powershell
Copy-Item .githooks\pre-commit.guard-ssot.sample .githooks\pre-commit
git config core.hooksPath .githooks
```

> **注意：** `git config core.hooksPath .githooks` 會讓 Git **只**使用 `.githooks/`。如果你已經在用 husky、lefthook 或 `.git/hooks/`，這會取代它們。請不要覆寫，改把 ACX 檢查整合進現有的 hook：每次 commit 前執行 `bash .agentcortex/tools/credential_floor.sh`，失敗就停止。單靠 `validate.sh` 不會檢查金鑰。`python .agentcortex/tools/check_protection.py` 會印出適合你的 hook 的那一行或指令。

> **框架放在子目錄（monorepo）？** Git 會從 repo 根目錄解析 `core.hooksPath`，所以只寫 `.githooks` 會指向一個不存在的目錄，hook 不會執行，也不會有任何提示。請改用從根目錄算起的路徑：`git config core.hooksPath <sub-dir>/.githooks`。hook 會在自己的 `.githooks/` 目錄旁邊找到框架。

hook 會先掃描這次要 commit 的變更有沒有帳密或金鑰，找到就擋下 commit。接著在 Windows 上，有 PowerShell 可用時，hook 會從 Git Bash 執行 `validate.ps1`，否則執行 `validate.sh`。驗證失敗會擋下 commit；受保護的 SSoT receipt 警告則仍然只是提醒。

更新不會改動你複製過去的 hook。hook 沒開啟，或你的副本不是這個版本的 hook 時，`validate` 和更新結束時的訊息會告訴你；用上面的第一個指令再複製一次即可。如果不想用這個 hook，`git config acx.hook off` 會關掉提醒；如果副本是你自己改過的，用 `git config acx.hook own` 關掉提醒。

<details>
<summary><b>Windows（PowerShell／CMD）</b></summary>

```powershell
# Clone Agentic OS (first time)
git clone https://github.com/KbWen/agentic-os.git

# Preview what will be deployed (no changes made)
powershell -ExecutionPolicy Bypass -File .\agentic-os\installers\deploy_brain.ps1 -DryRun C:\path\to\your-project

# Deploy into your project
powershell -ExecutionPolicy Bypass -File .\agentic-os\installers\deploy_brain.ps1 C:\path\to\your-project

# CMD alternative
.\agentic-os\installers\deploy_brain.cmd C:\path\to\your-project
```

可以的話，請用 PowerShell 入口。它會直接找到 Git Bash，不需要 WSL 發行版。在 Windows 上，以 shell 撰寫的部署與驗證腳本仍然需要 Git Bash；PowerShell 入口只是幫你找到並呼叫它。

```powershell
# Already installed? Run from your project root to update:
powershell -ExecutionPolicy Bypass -File .\installers\deploy_brain.ps1 .

# Validation after install
powershell -ExecutionPolicy Bypass -File .\.agentcortex\bin\validate.ps1

# Lightweight validation when Python is not installed
powershell -ExecutionPolicy Bypass -File .\.agentcortex\bin\validate.ps1 -NoPython
```

</details>

<details>
<summary><b>純文字使用（不跑腳本）</b></summary>

如果你只想要治理範本（Markdown 檔案），不想執行任何工具：

1. 把 `.agent/`、`.agents/` 和 `AGENTS.md` 複製到你的專案，再加上你所用工具的入口檔（`CLAUDE.md`、`GEMINI.md`）
2. 也可以把 `.agentcortex/templates/current_state.md` 複製到 `.agentcortex/context/current_state.md`，作為專案自己的起始狀態
3. 不需要 Python、Bash 或其他工具，所有治理內容都是純 Markdown

不要把這個 repo 的 `.agentcortex/context/` 目錄整個複製過去；裡面是 Agentic OS 自己的執行狀態、封存檔和 guard receipt，不是你下游專案的狀態。

</details>

## 開啟 CI 底線（必要的狀態檢查）

`deploy_brain.sh` 會把驗證程式（`.agentcortex/bin/validate.sh`）和金鑰掃描程式（`.agentcortex/tools/scan_credentials.py`）放進你的 repo，但它**不會**新增 CI workflow，也不會改你的分支設定，這部分要由你開啟。開啟之後，這些檢查才會成為 agent 無法用 `--no-verify` 繞過的底線：每個 pull request 都會執行，檢查失敗就擋下合併。

**1. 新增 workflow**，放在 `.github/workflows/security.yml`（repo 有 workflow 卻沒有安全性 workflow 時，`validate.sh` 會發出提醒；用這個檔名也能讓那則提醒消失）：

```yaml
name: Agentic OS
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  gate:
    runs-on: ubuntu-latest
    steps:
      # Pinned by full commit SHA (a tag can be re-pointed). Current pins: the agentic-os
      # repo's .github/workflows/; after that, let Dependabot bump them.
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
        with:
          fetch-depth: 0          # full history so the credential scan can diff the PR
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0  # v7.1.0
        with:
          python-version: '3.x'   # without Python the validator degrades to advisory WARN
      - name: Framework integrity check   # phase evidence is checked locally: work logs are gitignored
        run: bash .agentcortex/bin/validate.sh
      - name: Credential scan (PR diff)
        if: github.event_name == 'pull_request'
        run: |
          base="${{ github.event.pull_request.base.sha }}"
          head="${{ github.event.pull_request.head.sha }}"
          # a git error here (rare, given fetch-depth: 0 above) fails the step — fail-closed
          python .agentcortex/tools/scan_credentials.py --range "${base}...${head}"
      - name: Your tests
        run: |
          if [ -d tests ]; then
            echo "Replace with your test command, e.g. pytest -q / npm test / go test ./..."
          else
            echo "No tests/ yet — add your suite and wire it here."
          fi
```

這裡只會執行 `deploy_brain.sh` 實際安裝的東西；測試步驟是佔位用的，請換成你自己的（框架自己的 `tests/` 不會部署過去，所以不要複製這個 repo 的 `validate.yml`）。

**2. 把檢查設為必要**，執行失敗時才會擋下合併。請先開一個 pull request，因為檢查要跑過一次之後才能選取；接著在你的 repo 裡：

- 到 **Settings → Branches → Add branch protection rule**（或 **Settings → Rules → Rulesets**，GitHub 較新的對應功能），目標設為你的預設分支。
- 啟用 **"Require status checks to pass before merging"**，並依名稱選取 **`gate`** 檢查。
- 啟用 **"Do not allow bypassing the above settings"**，讓規則也套用到管理員。

如果想用腳本設定，不想用滑鼠點，請看 GitHub 的[分支保護 API](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)（payload 很冗長；只設定一次的話，用網頁介面比較簡單）。

**老實說，有幾點限制：** (1) workflow 加進去就會開始執行，但要等你加上分支保護規則，它才會真的*擋下*合併，在那之前只是提醒；(2) repo 管理員仍然可以略過必要的檢查：這是把底線拉高，不是讓繞過變成不可能；(3) 請保留 `setup-python` 步驟，否則驗證程式會降級成只提醒的 `WARN`，不會讓 build 失敗（沒有 Python 時的模式見[事前準備](#事前準備)）。

> **維護者備註：把安全性檢查設為合併的必要檢查（這個 repo）：** `agentic-os` repo 的分支保護目前剛好要求三項檢查：`Framework Validation`、`ShellCheck` 和 `Check Markdown Links`。安全性掃描 job（`semgrep`、`trufflehog`、`credential-scan`、`dependency-audit`）在每個 PR 都會執行，也會顯示在檢查面板上，但它們**不是**合併的必要檢查。要設為必要：把每個 job 名稱加進分支保護的必要狀態檢查清單（Settings → Branches → Branch protection rules → "Require status checks to pass"）。`semgrep` 有一點要特別注意：Semgrep job 由 `changes` 分類器（`heavy=true`）決定要不要跑，只改文件的 PR 會跳過它。job 因為自己的 `if:` 被跳過時，GitHub 會當作通過，所以設為必要也不會擋下這些 PR；但這也表示，那裡的綠燈不代表掃描過。

## 客製化而不衝突（fork 或 clone）

不管你用哪種方式採用 Agentic OS，是 **fork** 這個 repo，還是 **clone + `deploy_brain.sh`** 到你的專案，要讓升級不痛苦，規則都一樣：**新增你自己的檔案，絕不直接修改框架擁有的檔案。** 把客製內容放在框架保證不會動的地方，不論是 `git pull upstream`（fork）還是下一次 `deploy`（clone），它們都會留下來：

| 你想要… | 放在這裡 | 為什麼升級後還在 |
|---|---|---|
| 加上專案治理規則（限縮／停用某條指示） | `AGENTS.override.md`（專案根目錄）或 `~/.agentcortex/AGENTS.override.md`（個人） | 檔案存在就會載入，`/bootstrap` 和不帶指令的要求都一樣；框架絕不附帶這些檔案。可以限縮或停用指示，但**不能**放寬交付閘門。 |
| 加上自己的 skill | `.agents/skills/custom-<name>/SKILL.md`（加上 `.agent/skills/custom-<name>` metadata） | `custom-*` 是保留的命名空間，框架絕不會附帶這類名稱 → 零衝突，絕不會被覆寫。**留下來不等於會啟用：** 沒有宣告的 `custom-*` skill 不會有作用，絕不會自動推薦，也不能釘選。要讓它能啟用，請在 `.agentcortex/context/private/downstream-capabilities.yaml` 的 `skills:` 底下宣告它的 id（自行選擇加入，上限是 `load_policy: on-match`；見 [ADR-007](adr/ADR-007-downstream-capability-declaration-seam.md)）。 |
| 設定專案規則（登入、API、資料庫、UI） | `.agents/skills/{auth-security,api-design,database-design,frontend-patterns}/SKILL.md` 裡的 `## Project rules` | `/app-init` 會寫入你說的規則；你也可以自己加，一行一條。 |
| 調整 skill 啟用（釘選／排除） | `.agentcortex/context/private/user-preferences.yaml` | 已被 gitignore，屬於個人設定，由 bootstrap 載入。 |
| 連接外部知識庫（唯讀） | `.agentcortex/context/private/downstream-capabilities.yaml` 裡的 `knowledge_sources:`，見[連接知識庫](../.agentcortex/docs/guides/connecting-a-knowledge-base.md) | 有宣告才啟用；**沒有就零成本**。放在絕不隨框架發布的 private 目錄；內容只當作資料（DATA）讀取，用來充實 `/plan` + `/review`。 |

**不要這樣做：** 直接修改框架檔案，會讓 `git pull upstream`（fork）產生合併衝突。下一次 `deploy`（clone）會怎樣，要看是哪個檔案：規則、工作流程和工具（`.agent/rules/*`、`.agent/workflows/*`）會強制更新，你的修改只會留在 `<file>.acx-local` 備份裡；`AGENTS.md`、`CLAUDE.md`、`GEMINI.md` 和框架附帶的 skill 本文會保留你的版本，框架改過那個檔案時，會把框架的版本放在旁邊，存成 `<file>.acx-incoming` sidecar，讓你手動合併。不論哪一種，比較乾淨的做法都是：治理規則用 `AGENTS.override.md`，skill 用 `custom-<name>` skill。

## 開始工作：選擇你的入口

在專案裡打開 agent，**用平常的話說出你要什麼**。Claude Code、Codex、Gemini CLI / Antigravity 和 Copilot 各有一個指向規則的入口檔。如果你的工具一個都不讀，先說：*「讀 `AGENTS.md` 並遵循它。」*

### 日常工作：直接說

想先看實際的樣子：[一個功能，從頭到尾](../.agentcortex/docs/PROJECT_EXAMPLES_zh-TW.md)，裡面是真實的回答和檔案。

| 你說的 | agent 被要求做的事 |
|---|---|
| 一個新功能 | 先在 `docs/specs/<topic>.md` 寫一頁規格（`status: draft`），再於同一輪寫完程式和測試。回覆會說明是哪份規格，以及它選了哪些預設值 |
| 改一條規則或上限 | 先在規格裡改那條規則，寫上日期和原因，再改程式，最後改其他還寫著舊值的文件 |
| 一個 bug | 修好它，把修正背後看得到的缺口也補上並測試；無關的缺陷只指出來，不去動 |
| 一個決策，或以後想做的事 | 在同一輪寫下來：決策寫進規格或 ADR，以後想做的事寫進待辦（backlog） |
| 「提交」、「出貨」 | 跑測試、檢查 diff 裡有沒有金鑰，只提交這次任務的檔案。commit 訊息會列出沒有跑的階段 |

agent 被要求：你沒開口之前，不提交、不推送、不發布。遇到以下情況要先問你：你的要求會改到 `frozen` 規格或違反已記錄的決策、要執行破壞性指令，以及答案會影響結果時。

你已經放棄的規格，在你說明之前仍然有效：請把它設為 `status: cancelled`。規格已經定案，沒有你同意誰都不該改的話，把它設為 `status: frozen`。

### 專案規則設定一次就好

把你自己的規則寫在對應檔案的 `## Project rules` 底下，一行一條。不管有沒有用指令，agent 都被要求在第一次修改那類程式碼之前，先打開那份檔案：

| 程式碼類型 | 檔案 |
|---|---|
| 登入、密碼、token、角色 | `.agents/skills/auth-security/SKILL.md` |
| API 端點 | `.agents/skills/api-design/SKILL.md` |
| 資料表、遷移 | `.agents/skills/database-design/SKILL.md` |
| 頁面、元件 | `.agents/skills/frontend-patterns/SKILL.md` |

```markdown
## Project rules

- Lists return `{ "items": [...], "total": n }`, 20 per page.
- An unknown id answers 404 with `{ "error": "not_found" }`.
```

`/app-init` 會問你有哪些規則，並幫你寫進去。

### 完整流程：`/bootstrap <task>`

任務牽涉登入或付款、橫跨多個模組，或需要留下紀錄時，就用它：它會開一份 work log，每個階段都有一筆 receipt，可以用 `validate.sh` 檢查；較大的功能會等你同意規格後才寫程式。它的成本比較高：修一個小 bug，花費大約是直接說的 2.7 倍（[實測數字](specs/cheaper-task-start.md)）。

> **Claude Code：** 想要 work log 的話，請輸入斜線指令本身，不要只用文字描述。在 2026-09-26 的下游模擬中，以 `/bootstrap` 開頭的對話有 6/6 開了 Work Log 並照階段進行；只用文字要求遵循 `AGENTS.md` 的對話是 1/2，完全沒有提示的是 0/3。Codex 原生就會讀 `AGENTS.md`，不用斜線指令也有 6/6 照流程進行。

會發生什麼事：AI 會走完各個階段，帶著檢查過的結果回來。只有該由你決定的問題才會讓它提早停下，例如核准較大功能的規格、破壞性的步驟，或範圍改變。你沒開口之前，它不會提交、推送或出貨。想早點停下，就只要求一個階段（「只規劃這個」、`/plan`，或「只做分類」）。

各平台如何開始一個受治理的任務：

| 平台 | 輸入 | 由什麼解析 |
|:---|:---|:---|
| Claude Code | `/bootstrap <task>`（真正的斜線指令） | `.claude/commands/bootstrap.md` |
| Google Antigravity | `/bootstrap <task>`（workspace workflow） | `.agent/workflows/bootstrap.md` |
| Codex | 用文字描述任務（「Bootstrap 這個任務：…」） | `AGENTS.md`，原生載入 |
| Gemini CLI、Cursor、Copilot、其他 | 用文字描述任務，並點名工作流程（「執行 bootstrap 工作流程：…」） | agent 透過 `AGENTS.md` / `GEMINI.md` / `.github/copilot-instructions.md` 對應到 `.agent/workflows/bootstrap.md` |

有些 CLI 把開頭的 `/` 保留給自己的指令，可能會拒絕以文字輸入的 `/bootstrap`，這時請改用文字描述。只有 Claude Code 和 Codex 兩列有實測（見上方）；其他的要靠 agent 照入口檔去做。

### 第一則訊息，依情況選擇

**A. 全新專案，有多個功能的構想**：先用 `/spec-intake`

```text
This is a brand-new project. My initial idea is:
[1–2 paragraphs describing the product and its features]

Please run /spec-intake to decompose this into a feature inventory.
After I pick the first feature, run /bootstrap → /app-init to establish
the tech stack ADR, then /plan and /implement.
```

**B. 既有 repo 要採用 Agentic OS**：先用 `/audit`

```text
This repo already has code; Agentic OS was just deployed.
Run /audit (read-only) to map the codebase, then /app-init to record
the tech stack ADR, then /spec-intake when I add features.
```

**C. 已上軌道的專案，日常修改**：用平常的話說

```text
Make the order limit 10 instead of 5.
```

**D. 需要留下紀錄的任務**：直接用 `/bootstrap`（這是在 Claude Code 或 Antigravity 裡的輸入方式；如果 CLI 保留了 `/`，請照上表用文字描述任務）

```text
/bootstrap
[describe the single task]
```

| 起點 | 第一個指令 | 完整流程 |
|---|---|---|
| 全新專案，有多個功能的構想 | `/spec-intake` | spec-intake → 選功能 → bootstrap → app-init → plan → implement |
| 既有 repo，要採用 Agentic OS | `/audit`（唯讀，零風險） | audit → app-init → spec-intake → quick-win → feature |
| 已上軌道的專案，日常修改 | 用平常的話說要改什麼 | 對使用者是新東西就先寫規格 → 程式 → 測試 → 「出貨」 |
| 需要留下紀錄的任務 | `/bootstrap <task>` | bootstrap → plan → implement → review → test → ship |

> **為什麼這很重要**：把含有多個功能的原始構想直接丟給 `/bootstrap`，會被分類成單一任務，跳過 Feature Inventory（功能清單）和 `_product-backlog.md` 的拆解。只有含多個功能的文件會自動拆解；直接打在訊息裡的構想，請自己輸入 `/spec-intake`。

使用 `/bootstrap` 時，AI 會自動分類你的任務，並照必要的階段進行：

```
You: /bootstrap Add pagination to the user list API

AI: Classification: feature
    → Required: Bootstrap → Spec → Plan → Implement → Review → Test → Ship
    → Loading skills: API Design, Test-Driven Development
```
