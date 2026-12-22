# Compaction overflow: claude-a2-skill-consolidation

## External References (moved verbatim 2026-12-22)

- 2026-12-22 vendor guidance (read via web-fetch subagent): Anthropic skill best practices (metadata preloaded, body on trigger; evals first; skills = discoverable units); Anthropic context-engineering post (smallest high-signal token set; CLAUDE.md loaded up front); Claude Code sub-agents doc (`skills:` injects FULL skill content at spawn); OpenAI Codex best practices via learn.chatgpt.com (short AGENTS.md, skills scoped to one job); OpenAI GPT-5 guidance (avoid conflicting instructions). None addresses a rule duplicated across an always-loaded file and a skill. Codex skills page not read (second redirect).
- External review prompt prepared for the owner (options A retire / B thin pointer / C keep + agreement test / D skill as single home); result pending.

---

## Review Feedback (moved verbatim 2026-12-22)

- spec external review (Sonnet, read-only): APPROVE WITH CHANGES — H1 Claude acx-* subagents lose VBC preload; H2 TDD opt-out (user_disableable: true) lost; H3 spec self-contradiction on karpathy pointer + missed eval/test surfaces; M4 TDD activation widened; M5 test.md TDD keying; M6 orphan claim overstated. Primary verified H1-H3 against .claude/agents/*.md:4-12, trigger-registry.yaml:71-84, quickstart:53.
- spec pre-mortem (Opus, read-only): REFUTED 'VBC condition always true' — phase_scope [implement,test,ship] (trigger-registry.yaml:105) vs shared-contracts loaded in 6 phases; dropping the guard would widen 5-Gate to plan/review/handoff. Also: TDD opt-out/pin no-op, orphan TDD body steers hotfixes, second-upgrade message degrades, context-m7 skills-c loses its cap-at-eight discriminator, skill-ecosystem.md review_trigger. Primary verified phase_scope + skills-c oracle.
- disposition: scope narrowed to VBC only (TDD kept); guard replaced by explicit phase list (scope unchanged); acx-* skills lists + truthful wording; skills-c keeps nine via red-team-adversarial; deny-list made explicit; L1 review_trigger AC added. Spec renamed retire-verification-before-completion.md.
- owner-run external AI reviews x2 (2026-12-22, pasted in chat): both choose option A revised (85%). Adopted: keep routing §3 phrases → 5-Gate (no skill); per-line disposition of VBC SKILL.md; failure-stays-in-progress line; behavioral before/after check; Gemini CLI also scans .agents/skills (verified geminicli.com docs); test_skill_notes_contract.py:209; 2nd-upgrade/one-side/modified-orphan cases; shared-contracts net chars reported separately; benchmarks keep measured skill list; CONSTRAINT reworded to behavior/entry-point/delivery parity. Refuted: line drift to implement.md:147/test.md:111 (branch = main shows :134/:104); anchors switched to headings anyway.
- runtime check (2026-12-22): acx-tester spawned from this repo reports NO SKILL.md body in context (no 'Gate Function', 'Ironclad Rules', 'Red→Green→Refactor'); repo has no .claude/skills/ (ls). Claude `skills:` preload is not delivered for any acx-* shim → VBC retirement removes no runtime delivery; broader shim preload defect recorded as Non-goal / follow-up.

---

## Decisions (moved verbatim 2026-12-22)

- VBC SKILL.md line dispositions (AC-2):
  | Skill line | Disposition |
  |---|---|
  | Overview "completed statement MUST be supported by evidence" | covered — shared-contracts Gate 3 + AGENTS.md "NO EVIDENCE = NO COMPLETION" |
  | Ironclad: no evidence = no completion | covered — same |
  | Ironclad: evidence reproducible by others | covered — Gate 3 "reproducible evidence" |
  | Ironclad: failed checks → status reverts to in-progress | kept — "the phase stays in progress" |
  | When to Use: entering /ship; before PRs/hand-off; high-risk changes | dropped — activation was always phase_scope implement/test/ship; list described a scope the skill never had |
  | Gate Function 1–5 | covered — identical gates 1–5 |
  | Min evidence: ≥1 check directly related to the change | kept — Gate 2 sentence |
  | Min evidence: specific commands and results | covered — Gate 3 |
  | Min evidence: unfinished items marked with follow-ups | kept — Gate 5 parenthetical |
  | Mistake: "it should work" without output | covered — Gate 3 verbatim |
  | Mistake: happy path only | kept — Gate 2 "incl. regressions and edge cases" |
  | Mistake: old results as evidence for new changes | covered — Gate 3 Look-timing |
- skill-ecosystem.md review_trigger (skill retired) reviewed: L1 lists no skill names or counts and its principles hold; no L1 edit. L2 entry at /ship from spec Domain Decisions.

---

