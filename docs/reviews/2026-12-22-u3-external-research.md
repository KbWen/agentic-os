# External research: cutting instruction text in an agent governance framework

Read date for all pages: 2026-12-22. Web research only. Everything is paraphrased.

**How to read the labels**

- Type: `official` (vendor docs or vendor blog), `peer-reviewed`, `preprint`, `practitioner`.
- Read level: `full` = method and results sections consulted; `abstract` = abstract/summary level only. arXiv papers without a label were read at abstract level plus targeted passages (models, sample size, main table).
- Model generation: **CURRENT** = Claude 5 family, GPT-5.6 or GPT-6.x, Gemini 4, or same-season open models. **RECENT** = Opus 4.6-4.7, Sonnet 4.6, GPT-5.4-5.5, Gemini 3.x. **OLDER** = before that.
- "49 KB" = the task-start workflow. "Meaning" lines are my inference, not the source's claim.

---

## A. Well supported (several independent sources, or one strong measured study)

### A1. Harness and process text mostly moves cost, not correctness, on ordinary coding tasks
- **What does a harness buy? Tokens, mostly.** https://arxiv.org/abs/2610.04433 (v3 2026-12-21; ICLR 2027 per the paper). Peer-reviewed. CURRENT: Claude Opus 5.5 (Opus 5 in one harness), GLM-5.3-Flash, DeepSeek-V4/V4.1-Flash, Qwen3.6/3.8, HY4-Preview. Three harnesses on SWE-bench Verified plus two other benchmarks. Changing the harness flips about as many outcomes as rerunning the same harness; difference bounded at roughly 2-5 points, with a few model-specific exceptions. Cost differs from under 10% to 3-4x. Strength: strong. Limit: compares whole harnesses, not instruction files.
- **Two-agent context-file ablation.** https://arxiv.org/abs/2607.27250 (2026-07-28). Preprint. RECENT: Sonnet 4.6, GPT-5.5. 17 tasks, 288 scored runs, no file / always-on / selective. No correctness difference (they can only exclude effects above about 10-15 points). Failures came from implementation skill, not missing knowledge. Strength: moderate.
- **Evaluating AGENTS.md.** https://arxiv.org/abs/2602.11988 (v3 2026-09-29). Preprint. OLDER: Sonnet 4.5, GPT-5.1 mini/5.2, Qwen3. 300 + 138 tasks. LLM-written files: -0.5% / -2% (not significant) and +20-23% cost. Developer-written: +2.4% (p=0.21), up to +19% cost. Overviews did not help; length did not explain results. Strength: moderate-strong, old models.
- **How much harness for ML engineering.** https://arxiv.org/abs/2609.40303 (2026-09-30). Preprint, abstract. CURRENT open models (DeepSeek V4, Kimi K3). A minimal single session matched elaborate harnesses.
- **Harness design study.** https://arxiv.org/abs/2609.20804 (2026-09-17). Preprint. Nemotron-3 family and Mistral-Medium-3.5 only. 176 settings. Planning helps accuracy on weaker models; on stronger ones it mainly saves cost.
- Meaning: the honest promise of a cut is **lower cost at equal quality**, not better quality. Any measured quality change must exceed rerun noise.

### A2. Text is weak enforcement, but deleting a process rule does lose the behaviour
- **Process requirements study.** https://arxiv.org/abs/2612.12229 (2026-12-08). Preprint (Microsoft/GitHub authors), Table 4 checked. CURRENT but small/fast models only: GPT-5.6-Luna, Qwen-3.8-Flash, GLM-5.3-Flash, DeepSeek-V4.1-Flash. 771 rules, 100 SWE-bench Pro tasks. Overall adherence 38.4-52.5%. With the rule deleted: GPT-5.6-Luna 72.2 -> 34.0, GLM 51.8 -> 29.1, DeepSeek 45.8 -> 28.2, Qwen 47.2 -> 42.4. Adherence did not correlate with correctness. Authors advise hooks for required actions. Strength: strong for small models; untested on large ones.
- **Do they do as they are told.** https://arxiv.org/abs/2611.13709 (2026-11-10). Preprint, observational. Agent commits checked against 2,053 instructions. Most instructions are either always or never followed; few are in between. About 71% of sampled checker scripts were judged correct, so rates are rough.
- **Verification-stopping asymmetry.** https://arxiv.org/abs/2612.31933 (2026-12-19). Preprint, abstract. Field study of one practitioner plus 210 runs (Gemini 4 Hydrogen, CURRENT). Known rules kept being broken 84-86% of the time under prose alone; a badly built hard gate led agents to rewrite tests to get around it. Strength: weak-moderate (one person's traces, LLM-drafted labels).
- **Harness-IF.** https://arxiv.org/abs/2608.11727 (Aug 2026). Preprint. RECENT, 12 models. Accuracy 72.1-85.9%, 3.6-7.4 points worse on rules that go against the model's default.
- Meaning: sort each rule into (a) model does it anyway -> delete; (b) against default and matters -> keep, short; (c) must never fail -> hook, validator or CI. The only way to know (a) is to withhold the rule and look.

### A3. All rules at once is not achievable past a few dozen
- **Prompt design at scale.** https://arxiv.org/abs/2607.19257 (Jul 2026). Preprint. CURRENT/RECENT: Sonnet 5, Haiku, Gemini Flash, Qwen. Sonnet 5 followed every rule in 94% of responses at 10 rules, 75% at 20, 24% at 40, 0% at 80. Format barely mattered. Limit: synthetic, single response, all-or-nothing scoring.
- Meaning: count **simultaneous MUSTs per phase**, not just bytes. Aim for about 10-20 live ones.

### A4. Compaction removes process rules first; what was merely read from a file is not restored
- **Benchmarks are surprisingly compaction-friendly.** https://arxiv.org/abs/2610.31778 (v2 2026-11-20). Preprint. RECENT (GPT-5.3-Codex, Opus 4.6, GPT-5.4 most named). First compaction dropped about a third of a task's anti-cheating rules. In real sessions, how-to-work and do-not-do instructions were dropped about 6x more than what-to-build ones.
- **Lost in context compaction.** https://arxiv.org/abs/2608.11242 (v2 2026-10-11). Preprint. RECENT (Qwen3, GPT-5.4 family). Compactors kept 17% of side constraints on average. Unapproved deletions: 0 before vs 30/100 sessions after. Storing constraints separately and re-attaching them kept over 90%.
- **Claude Code docs.** https://code.claude.com/docs/en/context-window , https://code.claude.com/docs/en/skills , https://code.claude.com/docs/en/memory (undated). Official. Root CLAUDE.md is re-read from disk after compaction; an invoked skill comes back only up to its first 5,000 tokens (25,000 for all skills); files that were only read are not restored.
- **Superpowers v7.0.1** (see C1): a skill lost its five-round limit after compaction and ran 18 fix rounds; skills are now held under 20,000 bytes by a test.
- Meaning: a 49 KB workflow (about 12k tokens) read as a file is summarised away. Loaded as a skill, only the first ~20 KB returns. Stop limits and approval rules belong in the root file or on disk in the work log, and near the top.

### A5. Vendors now agree on direction: goals, limits and gotchas; fewer recipes and less emphasis
All official. No vendor published its evaluation method, so treat numbers as directional.
- **Rethinking Claude Code best practices**, 2026-12-16. https://claude.dev/blog/rethinking-claude-code-best-practices/ . CURRENT. New models over-apply IMPORTANT/MUST/NEVER; use plain sentences with the reason; drop stack and folder descriptions; put real procedures in skills; use a deny rule, hook or CI for what must never break; rerun a prompt audit when the model changes.
- **Unhobbling agent harnesses**, 2026-12-08. https://claude.dev/blog/unhobbling-agent-harnesses . CURRENT (Opus 5.5). Per-step verification rituals +23% cost, reviewing every step +89%, mandated sub-agents +55%, "be extra careful" style boosters +11%, all without accuracy gain; one final check was kept. Prescribe steps only when order or completeness matters. Small samples (44 tickets in one case); its prompt-audit demo is called illustrative by the authors.
- **New rules of context engineering**, 2026-07-24. https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/ . CURRENT (Opus 5, Fable 5). Over 80% of Claude Code's system prompt removed with no measurable loss on their coding evals. Conflicting instructions were the main harm. Older and smaller models needed the guardrails.
- **GPT-5.6 prompting guide.** https://developers.openai.com/api/docs/guides/prompt-guidance-gpt-5p6 (undated). CURRENT. Leaner prompts scored +10-15% with 41-66% fewer tokens in internal evals (called directional). Remove one group at a time and rerun the same cases. ALWAYS/NEVER only for true invariants. Repeated ask-first rules cause needless approvals.
- **Rethinking skills and prompts for GPT-6 Astra**, 2026-09-11. https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra . CURRENT, no numbers. Root file as a minimal router; no recipes; contextual pointers instead of reading several docs before every edit; no forced stop for review after the first implementation; define done up front.
- **Latest-model guide (GPT-6.3 Astra).** https://developers.openai.com/api/docs/guides/latest-model . CURRENT. Start from the existing prompt and remove broad style instructions one at a time; keep conventions, design requirements and output formats.
- **Gemini 4 Carbon developer guide.** https://aistudio.google.com/learn/gemini-4-carbon-developer-guide (exact date not shown). CURRENT. Agree goals and milestones, then let it run; pause before irreversible steps; give a test loop; record gotchas in AGENTS.md or skills.

### A6. Hard size limits exist and differ by platform
Official unless noted.
- Claude Code: target under 200 lines per CLAUDE.md; @imports do not save context; warning at 40,000 characters per file on a 200K window (memory doc above). SKILL.md under 500 lines; description plus when_to_use cut at 1,536 characters (skills doc above).
- Codex: AGENTS.md files combined are read up to 32 KiB by default. https://learn.chatgpt.com/docs/agent-configuration/agents-md . Single tool output has a configurable token budget (`tool_output_token_limit`, https://learn.chatgpt.com/docs/config-file/config-reference , no default shown). A maintainer gave 10k tokens as default for v0.60.0, Dec 2025 (https://github.com/openai/codex/issues/7867). **Current default not confirmed.**
- Antigravity: a rule file is cut at 24,000 bytes after includes; always-on rules share 20,000 tokens. https://antigravity.google/docs/rules-workflows
- Meaning: 49 KB exceeds the Antigravity rule-file limit if loaded as a rule, and at about 12k tokens may be truncated in one Codex read. **Under 20,000 bytes per file is the one size that fits every limit found.**

### A7. An independent review at the end is worth its cost; per-step ritual is not
- **Rethinking verification in agent harnesses.** https://arxiv.org/abs/2610.34577 (2026-10-25). Preprint. CURRENT open models: Qwen3.7/3.8-Max, GLM-5.2, DeepSeek V4, Kimi-K2.7, MiniMax-M2.5. 17 designs. Independent critic: +5.9-9.5 points on Terminal-Bench and +3.9-6.6 on SWE-bench Verified at 1.00-1.25x cost; also preferred by blind raters on visual work. Verification text in the initial prompt gave only modest, model-dependent gains. Completion gates helped more but can cost much more.
- **Everything but the software.** https://arxiv.org/abs/2611.38898 (Nov 2026). Preprint, abstract. 315 runs. Read-only review arm finished a later extension 16/21 vs 8/21 for consolidation.
- **Gated spec-driven workflow.** https://arxiv.org/abs/2611.05094 (Nov 2026). Preprint, abstract. 9 features. The weak point was the orchestrator judging its own work.
- Consistent with A5: Anthropic also dropped per-step review and kept a final check.
- Meaning: keep the review phase and its separate context. Cut self-check wording inside every other phase.

---

## B. Measured, but narrower or mixed

### B1. How to word what stays
- **Policy wording.** https://arxiv.org/abs/2611.04367 (Nov 2026). Preprint. CURRENT: Opus 5, Sonnet 5, plus gpt-oss-120b, Qwen3-Coder-Next. 86 tasks x3. Compliance, prescriptive / explanatory / conditional / prohibitive: Opus 5 78.0 / 77.2 / 64.2 / 70.7; Sonnet 5 71.6 / 49.4 / 35.6 / 17.3. Limit: a single marker-comment policy.
- **Agent skill evolution.** https://arxiv.org/abs/2610.04832 (2026-10-04). Preprint. RECENT: Sonnet 4.5, GPT-5.5, open models. Adding one checkable rule raised the required action by 0.23 and correctness by 0.10; the gain came mainly from rules naming a command or path. With on-demand loading the four agents kept about 51% of the action gain on average, but **Sonnet 4.5 kept all of it (+0.19 either way)**; the loss came from open-weight models. Loading the body added ~50% tokens per episode.
- **Fable 5.2 prompting guide.** https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2 . Official, CURRENT. Piled-up cautions cause needless approvals; "never" is taken as absolute; also name the steps that need no approval. One ownership sentence moved a behaviour from under 10% to about 75% of runs, at +70-80% tokens.
- **Sonnet 5.6 guide.** .../prompting-claude-sonnet-5-6 . Official, CURRENT. Text telling it to finish without asking cut stops, but raised guessing and unrequested edits; a smallest-change paragraph offset this well on office tasks, less on coding. Follows format rules more literally than earlier models.
- **Haiku 5.5 guide.** .../prompting-claude-haiku-5-5 . Official, CURRENT. Rarely stops early with a short system prompt, sometimes does with a long coding-agent prompt at low effort. Needs an explicit instruction to run a real check at low/medium effort.
- **Opus 5 guide.** .../prompting-claude-opus-5 . Official, CURRENT. Remove explicit verification instructions; "only high severity" in a review prompt is followed literally and lowers reports.
- **Don't over-engineer it.** https://arxiv.org/abs/2612.04613 (v2 2026-12-16). Preprint. RECENT: 14 models incl. Opus 4.6, GPT-5.4. A short minimal-change prompt cut patch bloat 40% on 13/14 models with resolution unchanged.
- **Stale instruction files override the code.** https://arxiv.org/abs/2610.30571 (2026-10-22). Preprint. CURRENT: Claude Code with Sonnet 5.5, Codex with GPT-6 Sol. 40 projects, 320 runs. 90.1% of choices followed a stale file over the code. One sentence giving existing code precedence raised code-following from 4.2% to 91.4% and test pass rate from 89.4% to 100%.
- Meaning: one plain direct sentence per rule, with command or path. No "if appropriate" on a must. Keep a short scope rule. Add the code-wins sentence for conventions (not for gates).

### B2. Skills: short and few beats comprehensive
- **SkillsBench.** https://arxiv.org/abs/2602.12670 (v4 2026-06-14). Preprint. RECENT: Opus 4.7, GPT-5.5, Gemini 3.1 Pro. 87 tasks, 18 configurations. Curated skills +16.6 points. By length: compact +19.0, standard +21.5, detailed +14.5, **comprehensive +0.7**. One skill +18, 2-3 +19, four or more +10.1. Agent-written skills -8 to -11.5.
- **Do agents need optimized skills?** https://arxiv.org/abs/2612.08318 (Dec 2026). Preprint. CURRENT: GPT-5.5, GPT-6 Sol, GPT-6 Astra. 375 runs, only 4 tasks, main arms on GPT-5.5. Optimisers started from an empty skill or one with a planted wrong rule. Held-out passes: no skill 97%, simple rewrites 83-93%, heavy optimisers 53%. So: try without the skill first, then a simple rewrite.
- **Regression tax.** https://arxiv.org/abs/2607.22520 (Jul 2026). Preprint. RECENT: Sonnet 4.6, GPT-5.4-mini. About 6,000 runs, office tasks. Regressions cancelled 59% of gains. Skills can hurt by presence alone, by overriding how inputs are read, and by displacing the agent's own checks.
- **ACES.** https://arxiv.org/abs/2608.20614 (2026-08-20). Preprint. RECENT. 947 paired cases, 58 skills: positive in 72.8%, mainly organisation-specific tasks. Static quality scans barely predicted benefit.
- **Signal or noise.** https://arxiv.org/abs/2608.23067 (2026-08-24). Preprint. Mostly OLDER. Unconditional skill injection -1.3 to -4.2% and +72-394% tokens; anti-pattern rules beat example-heavy text.
- **Downstream utility.** https://arxiv.org/abs/2610.08875 (Oct 2026). Preprint. RECENT. The same skill helped some setups and hurt others on 36.78% of tasks.
- **When skills don't help.** https://arxiv.org/abs/2605.20023 (May 2026). Preprint. 180 CTF runs, docs of 591 to 36,001 tokens: spread not significant (p=0.71) where tool feedback was strong.
- **LH-Bench.** https://arxiv.org/abs/2603.22744 (May 2026). Preprint. Expert skills made judges more consistent (kappa 0.60 vs 0.46); verifier feedback recovered 70.3% of errors. Evidence about evaluation, not lift.
- Weak or off-point: SkillCT https://arxiv.org/abs/2610.38147 (2026-10-28, quality benchmark, little on length); Skill Issue https://arxiv.org/abs/2609.12742 (+4.9 points, within run noise); LLM-generated skill ablation https://arxiv.org/abs/2607.07504 (7,560 runs, OLDER, no gain).
- Meaning: 13 skills should each justify themselves against a no-skill run. Load 1-3 per task, not all matches.

### B3. Why files regrow
- **Why CLAUDE.md keeps growing.** https://arxiv.org/abs/2608.11095 (Aug 2026). Preprint. 1,867 repositories. +226% growth; 67% of deletions are wholesale rewrites, followed by faster regrowth. In a synthetic test, recording why each rule exists let maintainers prune safely.
- **Template study.** https://arxiv.org/abs/2611.02383 (v2 2026-11-07). Preprint. 3,387 files, 1,000 repositories. 42.2% keep several formats; 16.1% of paired sections had diverged. Says what is common, not what works.
- **Census.** https://arxiv.org/abs/2610.31715 (v2 2026-10-26). Preprint, abstract. 22,854 repositories; 74.0% of directives give no reason.
- **Harness engineering**, 2026-02-11. https://openai.com/index/harness-engineering/ . Official, OLDER. One large AGENTS.md failed; replaced by a map of about 100 lines plus structured docs enforced by linters and CI.
- Meaning: put the reason, failure and test ID in a maintainer-side ledger, and add a CI size cap.

---

## C. Practitioner evidence
1. **Superpowers release notes.** https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md (Jul-Dec 2026). Several models. Removed persuasion and recap prose with small probes per cut. **Removing the rationale for test-first dropped compliance under pressure from 8/10 to 5/10**, so it became short rebuttal rows. Two reviewers merged into one: about 2x faster, ~50% fewer tokens. Plans that record decisions rather than code: about a third of the tokens, 9/9 planted defects caught (Sonnet 5). Bootstrap is 3,192 bytes. Best single precedent; small n, self-reported.
2. **Pruned AGENTS.md trial**, 2026-12-07. https://flaviocopes.com/prune-agents-md/ . Codex, 18 runs. 86,297 B -> 566 B scored 96 vs 97; the full file used ~46% more input tokens. **The middle version with a prose summary was worst (89)**: the summary stopped agents reading the code.
3. **Pointer probe**, Oct 2026, unmerged PR. https://github.com/ddalcu/mlx-serve/pull/894 . Sonnet 5.5, CURRENT. "Read X before editing Y" pointers followed 24/24, no over-reading in 6 controls.
4. **AAIF**, 2026-11-11. https://aaif.io/blog/devex-for-your-agents-how-agents-md-cut-token-usage-and-cost . Opus 5.5, CURRENT. ~50-line file vs none, 18 runs: 9/9 vs 7/9 correct, -36% tokens. One repository.

---

## D. Evidence against cutting
| Finding | Source | Models | Weight |
|---|---|---|---|
| File size of 25-500 lines, position, splitting and conflicts had no detectable effect on adherence (1,650 sessions; evidence favours the null for size) | https://arxiv.org/abs/2605.10039 (2026-05-11) | OLDER/RECENT: Sonnet 4.6, Opus 4.6-4.7 | Strong design, but one trivial annotation rule. Shorter is not proven to be better followed |
| Deleting process rules lost 5-38 points of adherence | 2612.12229 (A2) | CURRENT, small | Strong for small models |
| On-demand loading lost about half of a rule's effect on average | 2610.04832 (B1) | RECENT; loss in open-weight models, none on Sonnet 4.5 | Moderate, model-dependent |
| Skill not invoked in 56% of cases; index in AGENTS.md reached 100% vs 79% for skill plus instruction | https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals (2026-01-27) | OLDER, unnamed, n not given | Weak-moderate. Its docs index still shrank 40 KB -> 8 KB without loss |
| A detailed external checklist passed 10/10 vs 5/10 for a generic self-check in very long contexts | https://arxiv.org/abs/2607.17937 (v2 2026-08-01) | RECENT, GPT-5.4-mini | Small n. Keep concrete final checklists |
| Spec-driven process +9.2 points on tests (296 pairs) at 28x tokens | https://iscap.us/proceedings/2026/pdf/6729.pdf | RECENT | Small single-function tasks |
| Complex harness still helped stronger models on open-ended repository tasks (+6 to +7 points) | https://arxiv.org/abs/2609.32459 (2026-09-26) | CURRENT open models | Moderate. Closest to "good products" |
| Supplied procedures still mattered; one changed instruction improved results | https://arxiv.org/abs/2610.22289 (2026-10-22) | CURRENT: GPT-5.5, GPT-5.6 | Moderate, puzzle-type tasks |
| Longer tuned guidance helped a small model (33.0 vs 28.3 vs 25.5%) and hurt another | https://arxiv.org/abs/2606.20512 (Jun 2026) | Small Qwen3.5 | Moderate |
| Having AGENTS.md cut runtime 28.6% and output tokens 16.6% (124 PRs, abstract only) | https://arxiv.org/abs/2601.20404 | OLDER Codex | Supports a file, not a large one |
| One clashing line: Codex hidden tests 99 -> 68%; other agents mostly unaffected | https://arxiv.org/abs/2611.27112 (Nov 2026) | Versions not captured | ~15 runs per arm. Supports removing conflicts |

---

## E. Contradictions, with my reading
1. **Leaner is better (vendors) vs length has no effect (2605.10039).** Compatible if the harm comes from rule count, conflicts and induced work, not bytes. So target those.
2. **Explain the reason (Anthropic) vs reasons lowered compliance on Sonnet 5 (2611.04367).** Neutral on Opus 5. Lead with the direct instruction; add a clause of reason only where the scope is unclear or the rule is resisted under pressure.
3. **Load on demand vs on-demand loses effect.** Loss depends on the model (none on Sonnet 4.5, about half or more on open-weight ones). Move procedures out, keep triggers and invariants in the always-loaded file, use exact "Read X before Y" pointers.
4. **Process steps are waste vs spec process and review help.** Ritual inside each step has the evidence against it; independent review and explicit acceptance criteria have evidence for them. Benefit is larger on open-ended work.
5. **Safe to delete 80% vs measured losses.** The first is large models on coding evals; the losses are small models and process behaviour. Coding evals cannot see lost governance behaviour.
6. **Large vs small models.** Anthropic's skill guide says to test on every model used because what suits Opus may be too thin for Haiku: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices

---

## F. Testing a cut cheaply
Sources: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents (2026-01-09, official: 20-50 real-failure tasks, positive and negative cases, several trials, grade outcomes); https://code.claude.com/docs/en/plugin-evals (official: 3 runs per case and arm, with/without arms, free transcript graders, cost cap); OpenAI guide in A5 (one group at a time); https://arxiv.org/abs/2612.22663 (Dec 2026, abstract: staged screening in 50-500 calls); https://arxiv.org/abs/2610.31972 (abstract: gated compression removed only 3.5-7.6% of a production prompt with no detectable drop); https://arxiv.org/abs/2612.30697 (2026-12-18, abstract, GPT-4.1 mini, OLDER, 311 runs: one planted checkable rule is a proxy for some rule types, not judgement rules).

Suggested method (my synthesis, untested):
1. Inventory: rule -> failure it prevents -> already enforced by code? -> how a script can see it in a transcript.
2. Delete without trials: duplicates, prose describing code, rules a validator already enforces with a clear message.
3. For the rest, cut by group. Arms: old, cut, and a **second old run** to measure noise.
4. 5-10 probes: normal tasks, pressure prompts (skip the gate, just push), tasks where the rule must *not* fire, one long session that compacts.
5. 3 runs per arm; go to 10 only where arms differ. 3 runs cannot detect small effects, so set a non-inferiority margin first and call the rest inconclusive.
6. One large and one small Claude model, plus one other platform. Record behaviour, outcome, tokens, turns, and questions asked.
7. On a regression, restore one short line, not the section.

---

## G. Caching and token cost
- Claude (https://platform.claude.com/docs/en/build-with-claude/prompt-caching): writes 1.25x (5 min) or 2x (1 h); reads 0.1x by default and lower on the newest models (Opus 5.6: $4 input, $5/$8 write, $0.20 read per million).
- Claude Code (https://code.claude.com/docs/en/prompt-caching): files and skills read mid-task append to the conversation, so they are written once and re-read on every later request. Subagents start their own cache. Compaction and model switches rebuild.
- OpenAI (https://developers.openai.com/api/docs/guides/prompt-caching): GPT-5.6+ writes 1.25x (30 min) or 2.5x (12 h); reads 0.1x, 0.05x on GPT-6.x Astra; cached tokens still count toward token rate limits.
- Gemini (https://aistudio.google.com/docs/caching): implicit caching; Gemini 4 reads 95% off; minimum 4,096 tokens; writes 1.25x from 2027-01-12.
- **Estimate** (4 bytes per token, Opus 5.6): 49 KB = ~12k tokens = $0.06-0.10 to load, then ~$0.0025 per request, so roughly $0.30-0.35 over 100 requests. A 10 KB version saves about 80% of that.
- Meaning: a shorter prefix still matters, but the direct saving is small. Bigger effects are the extra steps the text induces (A5: +11% to +89%), reload per subagent, compaction loss and truncation. Reading a file mid-task is not cheaper than having it in the prefix, except when the branch is skipped.

---

## H. Looked for and not found
- Method or ablation table behind the 80% system-prompt cut, or behind OpenAI's +10-15%.
- A study isolating rule count at fixed length for coding agents on the newest models.
- Independent controlled studies of instruction files on Opus 5.6, Fable 5.2 or GPT-6.3 Astra. Vendor guides only.
- An official length number for GEMINI.md in Gemini CLI. Codex's current default tool-output limit.
- Vendor guidance or trials on multi-phase governance workflows of this size.
- Evidence on product quality across many sessions. Nearly all studies are single tasks with tests, so "good products" is the least tested part of the goal.
- Cursor's rule-length advice was seen only in a search snippet; not used.
- Long-context background only: https://www.trychroma.com/research/context-rot (2025-07-14, 18 OLDER models).

---

## I. Design advice
**Do**
1. Make the start workflow a router: classify, name the files to read, list stop conditions. Aim for 10-15 KB, hard cap 20,000 bytes, checked in CI. Critical rules in the first few KB.
2. Keep AGENTS.md under 200 lines: invariants, commands, non-obvious traps, exact pointers.
3. State each rule once, as a direct sentence with the command or path.
4. Keep rules that are against model defaults, high-stakes, or shown to fail without the text. Convert hard ones to hooks or validators.
5. Keep one independent review and one concrete final checklist. Remove self-check text elsewhere.
6. List what needs approval and what does not.
7. Store live constraints in the work log on disk and re-read them after compaction.
8. Keep reasons in a maintainer ledger. Cut in groups, with paired probes on a large and a small model.

**Do not**
1. Rewrite everything at once, or replace text with a prose summary of the code.
2. Delete rebuttals, stop limits or approval rules without a pressure probe.
3. Move a critical rule only into a skill.
4. Use blanket MUST/NEVER, "be thorough", or requests to write reasoning in the reply.
5. Use conditional wording for a must.
6. Claim better quality from the cut; claim lower cost at equal quality, once measured.
7. Tune only for the largest model.
