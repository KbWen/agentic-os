<h1 align="center">Agentic OS</h1>

<p align="center"><strong>Make your AI coding agent follow your project's rules.</strong></p>

<p align="center">
  <a href="https://github.com/KbWen/agentic-os/releases"><img src="https://img.shields.io/github/v/release/KbWen/agentic-os?style=flat-square&label=release" alt="Release"/></a>
  <a href="https://github.com/KbWen/agentic-os/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/KbWen/agentic-os/validate.yml?branch=main&style=flat-square&label=CI" alt="CI"/></a>
  <a href="https://github.com/KbWen/agentic-os/actions/workflows/security.yml"><img src="https://img.shields.io/github/actions/workflow/status/KbWen/agentic-os/security.yml?branch=main&style=flat-square&label=Security" alt="Security"/></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/license-MIT-22c55e?style=flat-square" alt="MIT"/></a>
  &nbsp;·&nbsp;
  <a href="docs/README_zh-TW.md">繁體中文</a> ·
  <a href="CONTRIBUTING.md">Contributing</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

<p align="center">
  <img src="docs/assets/request-demo.gif" alt="A user asks for priorities in a todo list. The agent writes the spec, changes the code and passes 7 tests. After 'Ship it' it commits." width="820"/>
</p>

Agentic OS is a governance-first layer for AI coding agents: rules, workflows and checks that live in your repo. It works with Claude Code, Codex, Cursor, Copilot, Antigravity and any agent that reads Markdown. We test it on Claude models.

## Features

- **Spec before code.** New features get a one-page spec in `docs/specs/`. Later changes update the same page.
- **Your project rules.** Separate rule files for auth, API, database and UI. The agent reads the matching one before it writes code.
- **Memory in the repo.** Specs, decisions and the backlog are files, so a new session or another agent can pick up the work.
- **Commits when you say so.** "Ship it" runs the tests, checks for secrets and commits only this task's files.
- **Secret scanning.** A git hook blocks a commit that contains a key; the same scan can run in CI.
- **Full workflow for important work.** `/bootstrap` takes a task through plan, implement, review and test, as far as its size needs. A second agent that did not write the code reviews every feature, if your tool can start one.
- **13 built-in checklists.** TDD, debugging, auth security, API design, database migrations and more, loaded by task type.

## Install

```bash
git clone https://github.com/KbWen/agentic-os.git
bash agentic-os/installers/deploy_brain.sh --dry-run /path/to/your-project   # preview
bash agentic-os/installers/deploy_brain.sh /path/to/your-project             # install
```

Already have an `AGENTS.md` or `CLAUDE.md`? Yours is kept, and the new one is saved next to it with the ending `.acx-incoming`. The rules load once the two are merged; you can ask your agent to do it. Other files of yours in the way, such as `.claude/commands/review.md`, are backed up as `.acx-local` and replaced.

Windows, updates and customizing: [docs/INSTALL.md](docs/INSTALL.md).

## Usage

Open your agent in the project and tell it what you want.

| To | Say |
|:---|:---|
| Add a feature, change a rule, fix a bug | It in your own words: "Add priorities to the todo list" |
| Commit | "Ship it" |
| Set your stack and project rules | `/app-init` |
| Get an overview of an existing repo | `/audit` |
| Plan a new product | `/spec-intake` and your idea |
| Work on login, payments or anything risky | `/bootstrap <task>` |
| Run a single step | `/plan`, `/review`, `/test` |

You can also write project rules by hand, one per line, under `## Project rules` in the matching file, for example `.agents/skills/api-design/SKILL.md`:

```markdown
## Project rules

- Lists return 20 items per page.
- An unknown id answers 404.
```

A reply that ends with `⚡ ACX` means the rules are loaded. If yours are missing it, start with "Read `AGENTS.md` and follow it."

All commands: [docs/reference.md](docs/reference.md#commands).

## Turn on the checks

They are off after installation. This git hook runs the secret scan and the rule-file check before each commit:

```bash
cp .githooks/pre-commit.guard-ssot.sample .githooks/pre-commit
chmod +x .githooks/pre-commit && git config core.hooksPath .githooks
```

It replaces hooks you already have. If you had your own `AGENTS.md`, merge it first, or every commit is blocked. Windows commands are in [the install guide](docs/INSTALL.md), and so is [the CI job](docs/INSTALL.md#turn-on-the-ci-floor-required-status-check).

Try the scan without installing anything: `bash agentic-os/demo/run.sh` (Windows: `pwsh agentic-os/demo/run.ps1`).

<p align="center">
  <img src="docs/assets/demo-gate.gif" alt="Terminal recording of the real credential gate: an AI agent writes config.env containing a leaked aws_access_key_id and reports 'Done - config added.'; Agentic OS runs scan_credentials.py, which detects the credential with the value redacted, and the commit is BLOCKED — the agent said done, the machine said no. Reproduce with bash demo/run.sh." width="820"/>
</p>

<details>
<summary>What each check catches</summary>

| Failure mode | What catches it | On after install? |
|:---|:---|:---|
| A secret committed to history | `scan_credentials.py` (shown above) | **No.** Enable the pre-commit hook (two lines) or add the scan to your CI |
| A phase skipped with no evidence | `validate.sh` reads the work trail and fails on a missing phase or evidence | **No.** Run it yourself or in the pre-commit hook. Work logs are gitignored, so CI never sees them |
| "Tests pass" with no tests | Your CI running your real suite | Only where your CI runs your tests |
| Tests recorded as passing, then the code changed (or the run failed) | `record_test_run.py` runs the suite and records the result with a fingerprint of the code. `validate.sh` fails when a PASS receipt follows a failed run, or when the task was shipped with code changed after the run; before that it warns | **No.** Run your tests through it. It cannot catch a hand-typed `Test run:` line or a command that is not your real suite |
| The agent ignores the workflow or a skill checklist | Nothing machine-side | Advisory, the same as a rules file |

</details>

## Good to know

- An agent can still ignore a rule. The git hook and CI block only what the table above lists.
- A small task uses about twice the tokens it would without the rules ([measurements](https://github.com/KbWen/agentic-os/blob/main/docs/specs/cheaper-task-start.md)).

## Docs

- [Install and customize](docs/INSTALL.md)
- [Commands, skills and architecture](docs/reference.md)
- [Choosing a model](docs/AGENT_MODEL_GUIDE.md)
- Platform notes: [Claude](.agentcortex/docs/CLAUDE_PLATFORM_GUIDE.md), [Codex](.agentcortex/docs/CODEX_PLATFORM_GUIDE.md)
- [Connect a knowledge base](.agentcortex/docs/guides/connecting-a-knowledge-base.md)
- [Bring your own design](https://github.com/KbWen/agentic-os/blob/main/.agentcortex/docs/guides/bringing-your-own-design.md)
- [Contributing](CONTRIBUTING.md)

## License

[MIT](LICENSE)
