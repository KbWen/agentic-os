---
status: living
domain: skill-ecosystem
---

# Skill Ecosystem — Decision Log (L2)

### [skill-ecosystem][2026-05-04][feat/acx-phase-shims]
source_spec: none (quick-win, no spec)
source_sha: 94ab322

[DECISION] Subagent skill injection uses Claude Code native `skills:` frontmatter in `.claude/agents/acx-*.md` thin shims. Each shim body ≤5 lines pointing to the canonical workflow; all logic stays in `.agent/workflows/`. Shims are the enforcement layer for skill injection — not AGENTS.md MUST rules (which are honor-system theatre).

[CONSTRAINT] Shim skill names that map to `.agent/skills/<name>/` must have a corresponding `.agents/skills/<name>/SKILL.md` — validated by `validate.sh` + `validate.ps1` shim skill-existence check. Claude Code built-in skills (no `.agent/skills/` directory) are silently skipped by the validator.

[TRADEOFF] Native injection via shim is real enforcement (code-level, not honor-system) for subagents, but requires the caller to specify `subagent_type: "acx-<phase>"`. Parent session skill loading remains Phase-Entry Skill Loading (honor-system) — accepted as the industry norm for LLM governance systems.

### [skill-ecosystem][2026-07-28][codex/skill-runtime-modernization]
source_spec: docs/specs/skill-runtime-modernization.md
source_sha: 73327c9

[DECISION] Repair the five missing frontmatters and the `/app-init` generation contract before changing Skill content, because current Codex discovery and the official validator independently expose the same 9/14 gap.

[DECISION] Keep the existing `.agent` stub, `.agents` canonical body, trigger registry, and `agentcortex:` metadata architecture; native discovery compatibility is additive, not a replacement control plane.

[DECISION] Route the public resolver CLI through `trigger_runtime_core` so simulations cannot silently validate behavior different from the runtime used by phase workflows.

[TRADEOFF] Customized downstream Skills will not be auto-rewritten; preserving user content is more important than automatic 14/14 upgrade discovery, so the compatible source arrives through `.acx-incoming` for explicit merge.

[CONSTRAINT] Resolver parity across platform labels is not evidence of native host discovery; completion language must report these evidence classes separately.

[CONSTRAINT] OpenAI metadata modernization, Claude-native discovery, Codex agent deployment, plugin packaging, and Skill consolidation require separate decisions and tests.

[DECISION] **Supersedes the 2026-06-19 scaffold exemption** (PR #259 / backlog #80 / GH #255 — the G1a compatibility floor; archived at `.agentcortex/context/archive/feat-skill-provenance-20260619.md`). Two things about that exemption are easy to get wrong from memory, so they are recorded here. First, it lived in the compatibility-floor half only: the provenance-inventory half (#81 / G1b) always demanded a manifest row for all 14 skills, scaffolds included. Second, its recorded rationale was not a judgement about scope-fit — the archive logs it as a D2 ship-blocker resolved by exempting the five files to avoid "editing 5 ADR-005-governed scaffold files (scope creep + red build averted)". It bought a clean ship and paid with five weeks of 5/14 Skills invisible to native host discovery, because "no frontmatter" became a legitimate state rather than the defect it was. `check_skill_provenance.py` is now fail-closed for every first-party Skill including scaffolds; the flat-stub metadata check is unchanged and remains additive. Reopening the exemption requires a superseding entry here, not a code-level carve-out.

[CONSTRAINT] Governance docs that ship downstream MUST NOT cite `.agentcortex/tools/<tool>.py` paths for source-repo-only validators. `deploy.sh` does not ship them, and `test_deployed_governance_referenced_tools_are_deployed` reads any such citation in a deployed doc as a dangling `python ...` command. Describe upstream enforcement in prose instead — the downstream reader cannot run the tool either way.

### [skill-ecosystem][2026-09-01][feat/skill-trigger-accuracy-eval-398]
source_spec: docs/specs/skill-trigger-accuracy-eval.md
source_sha: a839e6c512db55efc27263ba509f94cc93895563

[DECISION] `trigger-registry.yaml` `detect_by.intent_patterns` is a **data contract, not a user path**. Nothing at runtime feeds it free text — `bootstrap.md:363` states outright that bootstrap does not depend on the registry, `resolve_runtime_contract.py` has zero callers, and the resolver-parity validator passes `manual_skills: []`. Skill activation is the AI reading `routing.md §3` and the table embedded in `bootstrap.md §3.6`. Anything measuring this field guards the file from rotting; it is never evidence about what a user experiences, and must say so where a reader cannot miss it.

[DECISION] An eval runner whose imports are source-only stays source-only. `run_skill_eval.py` was wired into `deploy.sh` on the `run_governance_eval.py` precedent, but that precedent does not transfer: the governance runner has no unshipped dependency and this one does. The framework's de-facto rule is *a tool ships iff a deployed surface invokes it*.

[CONSTRAINT] A "no second matcher" rule needs a **runtime** proof, not a source grep. Identifying strings live in docstrings, so a grep-based guard passes a mutant that deletes the delegation, hand-rolls the matcher, and produces a byte-identical green board. Assert the call actually happens — an in-process spy over the real module.

[CONSTRAINT] Claims about whitespace-tokenized matching must quote the **mechanism, not a count**. A CJK pattern matches only when every one of its tokens is whitespace-bounded; the resulting figure is a property of the example sentence, and three reviewers reached 21/21, 14/21 and 1/7 from three different corpora. A bare count in an artifact will be wrong for someone else's sentence.

[TRADEOFF] The known-gap ratchet is **exact equality against an anchor in a second file**, not the "non-increasing" the spec asked for. Exactness closes the one-file attack (edit the baseline, go green) at the cost of firing on a legitimate fix until the anchor is lowered in the same change. Two consistent edits still move it — recorded as a ceiling, not claimed as satisfied.

### [skill-ecosystem][2026-12-22][claude/a2-skill-consolidation]
source_spec: docs/specs/retire-verification-before-completion.md
source_sha: 0052fece082e1d20ec32cdbe241b1e49620bf46a

- [DECISION] Retire `verification-before-completion`. Its body restates `shared-contracts.md §Verification Before Completion`, which every platform loads at phase entry. Its activation was hard, non-disableable and fixed to `/implement`, `/test` and `/ship`. An explicit phase list in the contract states that scope directly and keeps one copy of the gates.
- [DECISION] Keep `test-driven-development`. It carries classification-gated activation, a documented user opt-out and trigger-eval coverage, which inlining would drop or silently widen. Its body overlap with `implement.md:79` is a pointer plus summary, not a second canonical copy.
- [DECISION] The VBC user phrases stay in `routing.md §3`, pointing at the contract instead of a skill. A retirement removes the package, not the user's way in.
- [TRADEOFF] Downstream keeps orphaned VBC files until the adopter deletes them, because ADR-005 forbids deleting adopter files. Codex and Gemini CLI may read the orphan. Its five gates match the contract, but its "When to Use" list is broader than the contract's phase list. The CHANGELOG tells adopters to delete both paths.
- [CONSTRAINT] Retire a skill only when its required behavior, activation scope, user-facing entry points and delivery guarantees are preserved in an always-loaded home or explicitly dropped with a recorded reason. Each skill line gets a disposition, and parity is checked by a before/after behavioral run. A retirement updates the registry, compact index, provenance, lifecycle scenarios, deploy golden, the `routing.md §3a` namespace list, the eval oracles and the skill-count tests in one change.

### [skill-ecosystem][2026-12-22][fix/claude-agent-skills-preload]
source_spec: none (quick-win, backlog #249)
source_sha: fbc383e6b8fedb51843aee63c66afd4565bd8a1c

- [DECISION] Supersedes the 2026-05-04 [DECISION]/[CONSTRAINT]/[TRADEOFF]: the `acx-*` shims are named phase executors with no `skills:` preload. Claude Code resolves `skills:` only from `.claude/skills/<name>/SKILL.md`, user or plugin skills, never `.agents/skills/`; a canary probe (2026-12-22, Claude Code 2.1.285) saw no body injected as shipped and the body injected with a `.claude/skills/` copy or junction. Skills reach a subagent by the phase-entry instruction in `shared-contracts.md`, not by injection.
- [TRADEOFF] A `.claude/skills/` mirror was rejected: it duplicates skill bodies, offers them to every Claude main session (`disable-model-invocation: true` also stops the preload, measured), and loads the full body on every spawn outside the metadata-first skill policy. A junction cannot be committed, and a git symlink checks out as a text file on Windows without `core.symlinks`.
- [CONSTRAINT] The validators' shim check FAILs when a `skills:` entry naming an agentic-os skill (one with a `.agent/skills/<name>` stub) has no `.claude/skills/<name>/SKILL.md`. Re-adding a preload means shipping that file too.

### [skill-ecosystem][2026-12-23][claude/pensive-mayer-mzu7zx]
source_spec: docs/specs/cheaper-task-start.md
source_sha: 482ea3e

- [DECISION] `AGENTS.md` names the four domain files; what the project chose stands at the head of each.
- [DECISION] Success is a followed rule, not an opened file.
- [TRADEOFF] About 1.8 KB more in every session, one 5 KB read on a domain task with an unfilled skill, and more to read
  the more specs cover one subject.
- [DECISION] The ACs of a shipped spec hold until a newer spec, an amendment, the Domain Doc L1, the user or the older code
  says otherwise. This replaces the rule that forbade opening `[Shipped]` specs, which hid promised behaviour.
- [DECISION] Code from before the task beats a shipped AC on the same thing; never a security AC, never one that is not built.
- [DECISION] Something new with rules of its own is a `feature`, so it gets a spec; `hotfix` is for a change to what exists.
- [CONSTRAINT] In `AGENTS.md` the files come first and the spec step second; the other order crowds the files out.
- [CONSTRAINT] No skill is shortened or removed before a trial shows that skills are read.
- [CONSTRAINT] A trial fixture lies outside any scratchpad folder, and the run checks that `AGENTS.md` is loaded.
