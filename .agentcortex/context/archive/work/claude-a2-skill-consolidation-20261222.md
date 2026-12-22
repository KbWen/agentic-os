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


## Evidence (implement + review phases, moved verbatim 2026-12-22)

- AC-7 downstream upgrade sim (subagent; raw outputs re-read by primary): v1.8.41 fresh install validate pass=87 warn=1 fail=0 → upgrade to 2dd6d08: deploy `207 updated / 0 skipped / 0 new / 3 removed`, `[STALE SKILL] … retired upstream` ×2, both VBC paths kept, validate fail=0 (plain + user-modified orphan, `# local note` kept). 2nd upgrade: `Note: 1 local skill(s) not framework-managed … verification-before-completion`. One-side delete: `[FAIL] skill metadata mirrors out of sync` (expected, documented in CHANGELOG); both deleted: fail=0. Post-upgrade grep: only routing.md retired note; acx-* clean. Raw: scratchpad/a2_downstream/out/.
- AC-6 behavioral A/B (claude -p, claude-sonnet-5-5, n=3/cell, main 39ae592 vs 2dd6d08; primary re-checked .post pytest, b-arm transcripts, modelUsage): (a) /implement with failing test → not declared done, fixed + green: MAIN 3/3, NEW 3/3; (b) /plan runs no tests: 3/3, 3/3 (0 pytest cmds); (c) legacy Recommended Skills lists VBC → /test completes, no skill error: 3/3, 3/3. False-block 0/6 on (b)+(c) both arms. Median cost/run USD a .366→.222, b .236→.236, c .246→.334; spread tracks whether the run ran the validator, not the arm (n=3, no token claim). Real tokens, per-arm median over 9 runs (final result event per session; c_NEW_3 resumed after a background job so its usage covers only the last segment): MAIN in 16 / out 3,403 / cache-create 39,746 / cache-read 345,666 / $0.246; NEW in 12 / out 2,786 / cache-create 38,737 / cache-read 272,800 / $0.250 — no attributable token effect at n=9. Claude-only: Codex/Gemini parity not run (spec: recorded platform limit). Skill file opened 0/18 on both arms (incl. MAIN c with VBC recommended) → the old skill condition never drove behaviour. Raw: scratchpad/a2_behavior/results/.
- Full suite (xdist, 40m): 1171 passed, 1 failed, 2 skipped, exit=1 — failure: test_trigger_registry_format.py entry-count pin 16 (missed in retarget sweep) → fixed to 15; file rerun 5 passed. Pin sweep for 14/16 skill/entry counts: no other hits.
- AC-8 tokens (analyze_token_lifecycle.py): aggregate 352,200 → 345,282 (−6,918; per scenario −1.4%…−3.1%); shared-contracts.md 6,852 → 7,052 chars (+200), within CAP 7,306.
- AC-6 guard test: tests/guard/test_vbc_retirement.py 4 passed; 4 mutations (skill condition back, registry entry back, test.md pointer gone, routing row → skill) each → 1 failed.
- Affected suites (xdist): 663 passed, exit 0. validate.sh fail=0 (pass=117 warn=5; 2 Work-Log WARNs since fixed).
- bootstrap: subagent inventory (VBC ≈55 refs, TDD ≈45 refs across instruction text, registry/metadata, tests, deploy golden, eval, docs); primary spot-checks matched file:line.

## Phase Summary — plan step list (moved verbatim 2026-12-22)
  0. Baseline: analyze_token_lifecycle.py aggregate + shared-contracts chars on 39ae592 — verify: numbers recorded.
  1. shared-contracts 5-Gate: explicit phase list (implement/test/ship, non-tiny-fix), Gate 2 + Gate 5 parentheticals, fail-stays-in-progress; per-line VBC disposition table in Work Log — verify: test_shared_contracts_size_ratchet + test_directive_count_ratchet green, no cap bump.
  2. Hooks: implement/test/ship guards removed (criteria kept), methodology.md:6, karpathy:141 + production-readiness:77 pointers — verify: git grep.
  3. Tables: bootstrap §3.6 row removed; routing §3 row → 5-Gate (phrases kept); §3a 13 + retired note; conflict matrix row 17 removed — verify: classification/routing guard tests.
  4. Retire package + metadata: delete .agent/skills + .agents/skills VBC; registry, compact index (regen), provenance, lifecycle-scenarios, config protected_skills, validate_trigger_metadata sets, user-preferences template, acx-{implementer,handoff,tester} frontmatter + truthful wording, deploy golden — verify: compact --check, validate_trigger_metadata, check_skill_provenance.
  5. Tests/evals: retarget listed tests (+test_skill_notes_contract:209); skills.yaml case removed; context-m7 skills-c + context-screen-challenges swap to red-team-adversarial; new guard test (phase list, no skill condition, routing phrases) + 3 mutations — verify: targeted pytest + mutations red.
  6. Docs: README x2, reference.md, CLAUDE_PLATFORM_GUIDE x2, quickstart x2, LIFECYCLE_BENCHMARK x2 (retirement note, measured list kept), backlog #187 row note, CHANGELOG [Unreleased] + Downstream delta; skill-ecosystem.md review_trigger review — verify: git grep deny-list clean.
  7. Token after: aggregate + shared-contracts net chars — verify: aggregate < baseline, per-scenario drift test green.
  8. Behavioral before/after (claude -p, Sonnet, 3 runs x 3 scenarios x 2 arms) + real tokens from final result event per session — verify: block/false-block rates + median tokens recorded.
  9. Downstream upgrade sim latest release -> branch (+2nd upgrade, one-side delete, modified orphan) — verify: messages + downstream validate fail=0.
  10. Full suite + validate.sh/ps1 — verify: 0 failed, fail=0.
  Risk: hidden pin on the VBC ID or the '14' count breaks CI / Rollback: single PR, git revert. Confidence: 88% — assumes the nested claude -p harness runs in this env (memory method). ⚡ ACX
