# How well-regarded projects keep agent instructions small (survey, 2026-12-22)

Method: read-only `gh api` on default branches on 2026-12-22 (bytes are git blob sizes), release notes, PR bodies, and vendor posts. No downloaded code was run.
Evidence labels:
- **[M]** measured by the project itself, with numbers published (not reproduced here, and often graded by model judges)
- **[S]** read directly by me in source or git
- **[C]** a claim only

Star counts were ignored as evidence. Many PR texts are written by agents, so treat their numbers as the project's own claims.

## 0. Where this framework's ~114 KB comes from (read-only local measurement)

| File read at a task start | Bytes |
|---|---:|
| `.agent/workflows/bootstrap.md` | 49,299 |
| `.agentcortex/context/current_state.md` | 44,420 |
| `AGENTS.md` | 17,474 |
| `CLAUDE.md` | 1,934 |
| **Sum** | **113,127** |
| plus `engineering_guardrails.md` (feature and above) | 32,609 |

Two facts matter more than wording:

1. **About 39% of the start is state, not instructions.** `current_state.md` holds ~17.3 KB of Global Lessons, ~9.3 KB of Ship History, ~2 KB of spec archive, and ~16 KB before the first `##`. Rewording workflows cannot touch this.
2. In `bootstrap.md`, "1. Initialization & Required Reading" is 20.3 KB and "3. Expected Output Format" is 10.9 KB, together 63% of the file.

## 1. Size table (bytes, 2026-12-22)

"Always" = loaded every session by users of the project (not the repo's own contributor file, unless marked "own repo").

| Project | Always | Start / plan step | Review step | Typical skill (median, n) | Licence |
|---|---:|---:|---:|---:|---|
| **This framework** | 17,474 + 1,934 | 49,299 start; 10,702 plan | 19,489 | ~4,069 (13) | n/a |
| obra/superpowers 7.1.0 | 3,192 (`using-superpowers`, injected by hook) | brainstorming 17,707; writing-plans 10,307 | requesting 2,522 + reviewer prompt 6,449 | 8,671 (14) | MIT |
| EveryInc/compound-engineering | descriptions only | ce-plan 7,890 body; 406 KB with all references | ce-code-review 7,908 body; 397 KB with all references | 7,729 (38) | MIT |
| garrytan/gstack | ~8.6 KB frontmatter for 10 core skills | plan-eng-review 10,066 entry; ~132 KB full run | review 10,016 entry; ~242 KB full run | 13,307 (66) | MIT |
| Fission-AI/OpenSpec 2.4.2 | descriptions only | router 5,374; propose 17,441; explore 6,630 | verify-change 20,584 | ~12,800 (13) | MIT |
| BMAD-METHOD 7.2.1 | descriptions only | bmad-build SKILL + workflow + steps 1-2: 26,094 | 30,528 (7 files, read in steps) | launchers 1.2-1.9 KB | MIT text plus trademark terms (GitHub: NOASSERTION) |
| mattpocock/skills | descriptions only | to-spec 3,043; to-tickets 5,775; implement **699** | 6,672 | 4,123 (39) | MIT |
| github/spec-kit | none required (constitution is per project) | specify 18,969; plan 8,047 | analyze 15,159; checklist 22,371 | same files | MIT |
| addyosmani/agent-skills | using-agent-skills 10,647 | planning 10,678; spec 17,003 | 21,762 | 13,675 (24) | MIT |
| Claude Code official plugins | none | feature-dev 5,097 | code-review 7,329 | anthropics/skills: 8,058 (20) | plugins repo Apache-2.0; claude-code commercial terms |
| openai/codex (product prompt) | GPT-6.3 Astra template 18,161 (6.2: 25,959; 5.5: 21,473) | n/a | rubric 7,685; review-agent skill 2,661 | skill-creator 15,311 | Apache-2.0 |
| openai/codex (own repo) | **0**; root `AGENTS.md` (22,397) deleted 2026-09-30 | n/a | n/a | n/a | Apache-2.0 |
| gemini-cli (own repo) | `GEMINI.md` 4,610 | n/a | code-reviewer 3,183 | n/a | Apache-2.0 |
| humanlayer (own repo) | `CLAUDE.md` 15,633 (was 3,176 on 2026-10-01) | n/a | n/a | n/a | Apache-2.0 |

### Did they really shrink? Same file at three dates

| File | 2026-07-01 | 2026-10-01 | now |
|---|---:|---:|---:|
| compound-eng `ce-plan` | 94,554 | 7,905 | 7,890 |
| compound-eng `ce-code-review` | 94,694 | 7,818 | 7,908 |
| compound-eng own `AGENTS.md` | 35,801 | 37,345 | 40,711 |
| spec-kit own `AGENTS.md` | 21,627 | 2,853 | 3,976 |
| spec-kit `checklist.md` | 20,745 | 22,340 | 22,371 |
| superpowers `subagent-driven-development` | 21,647 | 32,577 | 19,980 |
| superpowers `writing-skills` | 26,431 | 26,623 | 16,760 |
| superpowers `brainstorming` | 10,435 | 17,548 | 17,707 |
| superpowers `writing-plans` | 7,092 | 10,335 | 10,307 |
| superpowers `executing-plans` | 2,588 | 20,405 | 19,928 |
| addyosmani `code-review-and-quality` | 18,456 | 20,976 | 21,762 |

So "everyone is cutting" is false. Projects that measure cut **what is loaded at entry**. Several grew the parts that evals showed were too thin. Compound-engineering and gstack moved most text rather than deleting it.

## 2. Project notes

### obra/superpowers (v7.1.0, 2026-12-11)
- **v6.0.0, 2026-06-16** [M]: two reviewers per task became one with two verdicts, plus one whole-branch review; diffs and task text pass as files. Claimed about 2x faster and almost 50% fewer tokens at similar quality. [Release notes](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md)
- **[#1934](https://github.com/obra/superpowers/pull/1934), 2026-07-14** [M]: removed recap, social-proof and self-selling sections from 12 skills. Normal TDD triggering did not move. Removing the "why order matters" rebuttal cut test-first behaviour under user pressure from 8/10 to 5/10 on one model and 6/9 to 3/7 on the other, so that cut was reworked.
- **[#2333](https://github.com/obra/superpowers/pull/2333), 2026-09-25** [M]: "a plan is decisions, not a transcript". A six-module plan went from 1,371-1,475 lines to 475-551. Execution stayed at 9/9 planted-defect probes. Release notes: a quarter of the time, about a third of the tokens. A fixed line budget was rejected; the rule compares plan length to spec length.
- **[#2563](https://github.com/obra/superpowers/pull/2563), [#2564](https://github.com/obra/superpowers/pull/2564), [#2565](https://github.com/obra/superpowers/pull/2565), 2026-10-21**: trimmed long skills under 20,000 bytes because Claude Code re-attaches a skill cut at that point after compaction. In one session a skill lost its five-round limit and ran 18 fix rounds. A test enforces the ceiling.
- **[#2318](https://github.com/obra/superpowers/pull/2318)** [M]: a 64-line `executing-plans` stub "measured the same as running with no plugin at all". The rebuild costs $1.83 per run against $0.47 and catches the planted crash 3/3 against 0/3.
- State: per-plan workspace with a ledger. Scripts (`task-start`, `task-done`) write ledger lines including the test exit status and log filename. Deleted after a clean final review; git is the durable record.
- Testing: `tests/` for code; a separate live-session lab ([superpowers-evals](https://github.com/prime-radiant-inc/superpowers-evals/)); micro-tests of wording against a no-guidance control.

### EveryInc/compound-engineering-plugin
- **[#1470](https://github.com/EveryInc/compound-engineering-plugin/pull/1470) (2026-08-19) and [#1508](https://github.com/EveryInc/compound-engineering-plugin/pull/1508) (2026-08-21)** [M]: `ce-plan` 112,870 → 32,506 → 6,899 bytes (CRLF-adjusted). The body is a "phase-loaded kernel": outcome, phase order, stop classes, safe failure direction, and one required read per phase. A missing reference returns `status: blocked`. 97 cells on Claude, Codex and Grok: 83 pass, 14 failures classified, none attributed to the change.
- **Pointer following** ([size-driven-skill-restructure](https://github.com/EveryInc/compound-engineering-plugin/blob/main/docs/solutions/skill-design/size-driven-skill-restructure.md)) [M]: in 44 runs on three hosts no run failed to open a reference it needed. But Claude read **all** 15 references up front, which removes the context saving. Their fix is one sentence: "a read made before that phase does not satisfy it". Whether it stops the bulk read was not re-measured.
- **[#1356](https://github.com/EveryInc/compound-engineering-plugin/pull/1356), 2026-08-11** [M]: four skills cut 27%, and extraction broke one: routing after the fix worked **0/25 when moved to a reference and 25/25 inline**. In #1470 the same idea scored 17/18 both ways when the body said "STOP. Load X now" at the step. Rule: a pointer mentioned in passing fails; a required read at the acting step works.
- **[#1514](https://github.com/EveryInc/compound-engineering-plugin/pull/1514), 2026-08-23** [M]: output contracts Direct / Chat brief / Durable, chosen by the shape of the work rather than file count. Risk surfaces are always Durable. Small work gets a different contract, not a thinner version of the big file.
- **[lfg stage cost](https://github.com/EveryInc/compound-engineering-plugin/blob/main/tests/skill-eval-cell/packs/lfg-stage-cost.md), 2026-11-04** [M, n=3]: full pipeline against a plain agent on Claude: $3.81 vs $0.41, $11.74 vs $0.54, $15.36 vs $0.28. The one quality fixture (zoom) did not separate them (3/3 each).
- **[#1511](https://github.com/EveryInc/compound-engineering-plugin/pull/1511)**: names two host limits, both checked here: Codex `MAX_SKILL_PROMPT_BYTES = 8_000` ([render.rs](https://github.com/openai/codex/blob/main/codex-rs/ext/skills/src/render.rs)) [S; the "Agent Plugins path only" scope is their finding], and Claude Code's 5,000 tokens per skill / 25,000 combined after compaction ([docs](https://code.claude.com/docs/en/skills)).
- [`ce-retune`](https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-retune/SKILL.md) (#1252, 2026-07-24): refuses to retune without a harness; run A/A for the noise floor; one agent proposes cuts and another defends the text; "Non-goal: word reduction". Its PR reports that removing dispatch mandates made one run skip the workflow and still report success.
- State: plan files plus `ce-handoff` (6,198 bytes): immutable, pointer-first, names what matters at each reference.

### garrytan/gstack and gstack-evals
The best public negative evidence found. Self-funded, preregistered, but mostly home-field bugs and model judges.
- **[Cut list](https://github.com/garrytan/gstack/blob/main/docs/cut-skills.md)** [M]: `/investigate` removed 2026-11-07 (50.0% vs 47.2% plain, passing fixes cost 43% more). `/cso` security audit removed 2026-11-25 (8/51 vs 12/51 on Opus 5.5, inconclusive; 7/52 vs 13/52 on a second model).
- **[Planning skills](https://github.com/garrytan/gstack-evals/blob/main/docs/research-journal/notes/2026-11-08-planning-skills-and-early-review-baselines.md)** [M]: no demonstrated gain (+0.0 pp on 84 plans; +1.2 pp on 64 planted bugs).
- **Review is where process pays** [M]: calibrated multi-reviewer mode found a blocker on 10/30 held-out PRs vs 0/30 for two-pass plain Opus, with 0.63 false blockers per PR. On GPT-6.3 Astra an incomplete run went the other way (2/30 vs 8/30).
- **[Ceremony cut](https://github.com/garrytan/gstack-evals/blob/main/wiki/board/2026-11-10-geva-513-ceremony-cut-results.md), 2026-11-10** [M]: removing housekeeping text **lost 5.4 points on Opus 5.5** (95% CI -10.8 to -0.9) with no proven saving. On a smaller model it met a 10-point non-inferiority margin at 0.70x cost. Without the ceremony, Opus followed more of the procedure and did worse. Cause unknown.
- **[#2691](https://github.com/garrytan/gstack/pull/2691), 2026-08-27** [M, size only]: ~18 KB of inline shell per skill became a script that prints STATUS lines and emits one-time text only when its condition fires. `/review` eager load 109.5 → 53.7 KB.
- **[#4999](https://github.com/garrytan/gstack/pull/4999), 2026-12-02**: four entry files cut 76% to under 8,000 bytes (core body). Full runs still read 90-370 KB.
- **[#5231](https://github.com/garrytan/gstack/pull/5231), 2026-12-09** [M, 6 diffs]: standalone review went from 4-7 subagents to one inline pass: 8/8 bugs both ways on two models, 59% and 44% cheaper. The end-of-turn Stop check is now off by default.
- **[#5070](https://github.com/garrytan/gstack/pull/5070), 2026-12-04** [M, size only]: handoff became a 20-30 line checkpoint (Active Decisions / Reversals, Do Not Repeat / Open Promises, Next Step / Workspace) written by a script that also checks project identity and commit drift. Prompt cost down 48.5%.

### Fission-AI/OpenSpec (v2.4.2, 2026-12-21)
- **[#2341](https://github.com/Fission-AI/OpenSpec/issues/2341), 2026-12-03**: programme to simplify skills one at a time. Placement: SKILL.md = job, essential steps, approval boundaries, when to stop; references = conditional cases; CLI = paths, state, progress, checks; schema = how to write artifacts; agent = the rest. "Don't move instructions into references just to make SKILL.md shorter."
- **[#2454](https://github.com/Fission-AI/OpenSpec/pull/2454), merged 2026-12-21**: Explore 3,323 → 1,002 words plus 437 in references. The PR body says it waits for an evaluation; no result was found on the PR. A review bot flagged dropped guards (stop when creating the change fails, apply returned constraints); not checked whether these were fixed.
- **[#2345](https://github.com/Fission-AI/OpenSpec/pull/2345), open, not merged** [M]: the most useful experiment found.
  - First cut (608 words) tied on Opus 5.5 (19-16-1) and **lost on `gpt-6.2-sol` (12-24)**. Adding one paragraph on depth plus proportion rules (723 words) won 32-4 and 34-2.
  - Cost barely moved: $0.34 → $0.32, output tokens up ~20%.
  - Second round: noise floor 38-49%; same text scored 77% then 46%; no skill at all (42% / 34%) scored above the then-shipped long skill (25% / 22%), each judged against the same baseline text.
- **[#2223](https://github.com/Fission-AI/OpenSpec/pull/2223), v2.0, 2026-11-11**: deleted command files that duplicated skills. One real copy in `.agents/skills/`, links for tools that do not read it.
- **[#2321](https://github.com/Fission-AI/OpenSpec/pull/2321), open** [M, n=1]: the agent's own planning beat OpenSpec on correctness (27/27 vs 25/27) at higher cost ($3.22 vs $1.63).
- State: `openspec/changes/<name>/` holds proposal, specs, design, tasks. `openspec status --json` returns the state so the agent does not derive it.

### BMAD-METHOD (v7.0.0 on 2026-11-29; 7.2.1 on 2026-12-07)
- **[#2281](https://github.com/bmad-code-org/BMAD-METHOD/pull/2281), 2026-07-08**: a script resolves config and prints the exact workflow; SKILL.md becomes a ~1.5 KB launcher. Removes conditional text the model used to interpret. Needs `uv` and Python 3.11+.
- **[#2603](https://github.com/bmad-code-org/BMAD-METHOD/pull/2603), 2026-07-19**: core 14 → 8 skills; three review skills merged into one with lenses.
- **[#2961](https://github.com/bmad-code-org/BMAD-METHOD/pull/2961), 2026-09-25** [M]: gather-context step ~1,330 → ~620 words, checked on 11 fixture repos old against new. **Three regressions found and fixed.**
- **[#3061](https://github.com/bmad-code-org/BMAD-METHOD/pull/3061), 2026-10-06**: cut boilerplate and dead conventions.
- **[#3447](https://github.com/bmad-code-org/BMAD-METHOD/pull/3447), 2026-12-16 (`dev`, not in the tree measured)**: dropped LIGHT/HEAVY tiers because they mixed spec readiness with review rigour; compact result receipts; finding quotas set to zero.
- Repo rule ([AGENTS.md](https://github.com/bmad-code-org/BMAD-METHOD/blob/main/AGENTS.md)): "Prefer deleting an instruction to hedging it." No automated tests on prompt prose.
- State: status and baseline commit in the plan file; `tickets.py` answers "what is next".

### mattpocock/skills
- `implement` is 699 bytes and `handoff` 1,136. `resolving-merge-conflicts` was removed in v1.3 (2026-10-04) because the agent does it unaided. Changes require an observed failure ([SCOPE.md](https://github.com/mattpocock/skills/blob/main/SCOPE.md)).
- [`writing-for-agents`](https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-for-agents/SKILL.md): checkable completion criteria, delete whole no-op sentences, one source of truth.
- No eval suite in the tree [S]. Its quality case is experience, not measurement.

### github/spec-kit
- [#4752](https://github.com/github/spec-kit/pull/4752), 2026-09-25: contributor `AGENTS.md` 32,245 → 2,853 bytes, replaced by task-specific links. No behaviour measurement.
- The shipped command templates did **not** shrink. No deliberate cut found from July to December.

### Vendors
- **Anthropic**, [2026-07-24](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/): removed over 80% of Claude Code's system prompt for Claude 5 models with no measurable loss on its coding evals. Advice: light CLAUDE.md, mostly gotchas; verification in a skill.
- **Anthropic**, [2026-12-08](https://claude.dev/blog/unhobbling-agent-harnesses/) [M, 44-ticket toy benchmark]: re-check ritual +23% cost, reviewer on every call +89%, mandated delegation +55%, emphasis words +11%, none with better accuracy. Keep one completion check on finished work. Does not cover hand-off design.
- Claude Code tools: `/doctor prompt-audit` (2.1.283), `claude plugin eval` (2.1.269), `/skill-doctor` (2.1.261). It reads `AGENTS.md` natively when there is no `CLAUDE.md` (2.1.277).
- **openai/codex**: [deleted its own AGENTS.md and repo skills](https://github.com/openai/codex/commit/18131270fe82ef947830840eb5d6923d4b82609f), 2026-09-30, no reason given. It is synced from an internal repo, so this may be housekeeping. Default `AGENTS.md` cap is 32 KiB [S].
- Codex's product prompt fell from 25,959 bytes (GPT-6.2) to 18,161 (GPT-6.3 Astra), yet GPT-5.6 was 17,766. Not a steady decline.
- gemini-cli: no cut found; `GEMINI.md` unchanged since July. agentsmd/agents.md: a format, no size guidance in its README.

### Newcomer: microsoft/FreeHand (November 2026, MIT)
- ~200-word runtime description, one shell tool. [Paper](https://arxiv.org/abs/2612.02442) (v2 2026-12-09, authors' numbers): beats first-party harnesses in 11/11 settings by ~5.1 points at ~45% lower cost. **With weaker models the traditional harnesses do better.** It has no approvals or sandbox, so it is evidence about scaffolding, not a governance model.

## 3. What the evidence supports

1. Move the entry cost first; it is safe when each phase names its required read at the acting step.
2. Text about thinking, examples, recaps and repeated guardrails is the safest to delete.
3. Text that resists pressure ("skip the tests", "just ship it") can be load-bearing. Test it before removing.
4. A cut that is fine on Claude can hurt GPT models. Test at least two vendors.
5. Smaller prompts do not reliably save money. Fewer stages, subagents and re-reads do.
6. Process pays mainly in review. Planning and debugging procedures show little or no measured gain on current models.
7. Single samples mislead: OpenSpec saw ~15-point swings, and one text score 77% then 46%.

## 4. Ideas to adopt here

Target sizes below are my estimates, not measurements.

| # | Idea | Source | Effect on the start |
|---|---|---|---|
| A1 | Split `current_state.md`: a ~3-4 KB index (active work, spec index, pointers); lessons and ship history in separate files read by topic | OpenSpec, superpowers | 44 → ~4 KB |
| A2 | Turn `bootstrap.md` into a kernel: outcome, classification table, stop conditions, required read per branch, receipt format | compound-engineering #1508 | 49 → ~6-8 KB |
| A3 | Choose the output contract by work shape and risk; small work gets its own short contract | compound-engineering #1514 | small tasks stop at the kernel |
| A4 | Keep AGENTS.md to hard rules, state model, gate list and routing; state each rule once | spec-kit #4752, Anthropic | 17 → ~6-7 KB |
| A5 | Let a script report state (branch, log path, phase, missing receipts) and print only the branch that applies; keep a short manual fallback for installs without Python | gstack #2691, BMAD #2281, OpenSpec CLI | removes derivation prose |
| A6 | Handoff = 20-30 lines: decisions, reversals, open promises, next step, commit; pointers instead of copies | gstack #5070, ce-handoff | shorter resume |
| A7 | Fail closed on a missing phase file: `blocked`, phase, blocker, recovery path | compound-engineering #1508 | keeps gates when text moves out |
| A8 | Size ratchet in CI: entry files ≤ 8,000 bytes, critical rules first | compound-engineering, superpowers | stops regrowth; fits the tightest Codex and Claude limits |
| A9 | Eval protocol: old vs new, current vs itself, no-framework arm, two vendors, held-out tasks, pressure cases | OpenSpec #2345, ce-retune, superpowers #1934 | tells which cuts are safe |

Estimated start after A1, A2 and A4: about 17-20 KB, against 113 KB. Gates survive because the kernel keeps the gate names, stop conditions and receipts; only the "how" moves.

Suggested order: A1 first (state, no behaviour text removed), then A9, then A2 with A7, then A4, then A3.

Parity: plain Markdown plus required reads works on every host. Native skill features (`!` commands, `disable-model-invocation`) are not portable.

## 5. Ideas not worth copying

- **Text relocation counted as savings** (gstack, partly compound-engineering): the entry is 8-10 KB but a full run reads 90-400 KB.
- **"IF A 1% CHANCE… YOU MUST" bootstrap** (superpowers): made for skill triggering; conflicts with Anthropic's booster finding.
- **A required renderer** (BMAD `uv`): breaks installs without Python. Use only as an option.
- **Full removal of rules** (FreeHand, codex repo): no gates or evidence; weaker models do worse.
- **Per-task reviewer subagents by default**: superpowers and gstack both backed away.
- **Word quotas on plans or replies**: superpowers rejected them; compound-engineering warns that GPT models undershoot.
- **Handoff files in the OS temp folder** (mattpocock, ce-handoff default): not durable evidence.
- **Fast cuts without an eval** (possibly OpenSpec #2454): reviewers still found dropped guards.
- **Deleting the ledger after success** (superpowers): conflicts with this framework's audit trail; archive instead.

## 6. Not verified

- No project numbers were reproduced. Most come from model judges and small samples.
- Whether OpenSpec #2454 was evaluated before release, and whether the flagged guards were restored.
- Why codex deleted its `AGENTS.md`, and why humanlayer's `CLAUDE.md` grew fivefold.
- The scope of Codex's 8,000-byte cut (constant and truncation function confirmed; "Agent Plugins path only" is compound-engineering's reading).
- openai/plugins and anthropics/skills licences: no single repo licence detected by GitHub.
- No project found tests a cut on multi-session handoff quality. This framework would need its own test.
- Pages fetched from claude.dev, code.claude.com, arxiv.org and infoq.com were read through a summarising fetch tool.
