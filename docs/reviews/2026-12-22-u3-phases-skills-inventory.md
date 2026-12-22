# Inventory: phase workflows and skills (2026-12-22)

## Summary

**Short answer.** The six phase files and 13 skills hold 147,384 characters. About 28,600 (19%) can go without a trial and about 19,000 (13%) more need one. The phase files are mostly real rules: only 17,100 of 91,953 characters (19%) are safe to cut. Skills are the softer target: 23,400 of 55,431 (42%), half of it after a trial.

**Limits of the benefit.** In a full feature run the safe cuts save roughly 5,800 tokens (characters / 4; estimate, not measured), under a tenth of the governance text such a run reads. `bootstrap.md` (49 KB) and `current_state.md` (45 KB) are bigger (backlog #251). In the 2026-11-07 plain-entry trial 0 of 8 runs opened a workflow or skill, so these cuts help only runs that enter the phases. No trial so far shows better product quality from shorter text.

### Characters per class

RULE = needed here. DUP = said elsewhere. ENF = format the validator checks. RAT = rationale. HOW = general method. COND = needed only under a condition.

| File | Total | RULE | DUP | ENF | RAT | HOW | COND | Safe cut | Trial cut |
|---|---|---|---|---|---|---|---|---|---|
| plan.md | 10,602 | 4,681 | 2,400 | 379 | 82 | 0 | 3,060 | 2,675 | 915 |
| implement.md | 15,683 | 8,634 | 4,639 | 443 | 377 | 450 | 1,140 | 3,521 | 450 |
| review.md | 19,280 | 9,524 | 3,941 | 201 | 677 | 1,647 | 3,290 | 3,466 | 2,433 |
| test.md | 11,821 | 6,035 | 1,793 | 227 | 0 | 695 | 3,071 | 1,409 | 1,573 |
| handoff.md | 10,351 | 5,959 | 1,328 | 1,373 | 653 | 193 | 845 | 2,047 | 380 |
| ship.md | 24,216 | 14,116 | 5,138 | 194 | 297 | 610 | 3,861 | 3,981 | 1,309 |
| **Total** | 91,953 | 48,949 | 19,239 | 2,817 | 2,086 | 3,595 | 15,267 | 17,099 | 7,060 |

| Skill | Total | Specific | General | Duplicate | Overhead | Safe cut | Trial cut |
|---|---|---|---|---|---|---|---|
| karpathy-principles | 6,164 | 785 | 2,614 | 1,278 | 1,487 | 1,809 | 1,924 |
| doc-lookup | 10,358 | 4,885 | 2,563 | 1,695 | 1,215 | 2,130 | 2,242 |
| red-team-adversarial | 7,311 | 2,885 | 1,826 | 1,640 | 960 | 1,980 | 836 |
| auth-security | 6,523 | 2,857 | 1,559 | 1,522 | 585 | 1,058 | 1,469 |
| database-design | 5,016 | 2,110 | 1,332 | 1,099 | 475 | 875 | 1,052 |
| api-design | 4,065 | 1,608 | 1,578 | 431 | 448 | 427 | 1,128 |
| frontend-patterns | 4,900 | 1,450 | 2,994 | 0 | 456 | 325 | 2,304 |
| production-readiness | 3,746 | 878 | 0 | 1,001 | 1,867 | 2,416 | 0 |
| systematic-debugging | 1,983 | 1,714 | 0 | 269 | 0 | 446 | 0 |
| test-driven-development | 762 | 762 | 0 | 0 | 0 | 0 | 0 |
| dispatching-parallel-agents | 1,679 | 1,242 | 437 | 0 | 0 | 0 | 347 |
| subagent-driven-development | 774 | 774 | 0 | 0 | 0 | 0 | 0 |
| using-git-worktrees | 2,150 | 1,009 | 1,141 | 0 | 0 | 0 | 601 |
| **Total** | 55,431 | 22,959 | 16,044 | 8,935 | 7,493 | 11,466 | 11,903 |

"Specific" = project facts, hard limits, decision criteria. "General" = a strong model knows it. "Overhead" = front matter, references, notes.
Of the 28,565 safe characters, 18,387 are duplicates, 5,471 rationale or overhead, 4,707 tighter wording of rules that stay.
ENFORCED text gives almost nothing: the validator checks the result afterwards and does not teach the format, so the templates must stay.

### Ten best cuts (size x safety)

1. `karpathy-principles` 118-136, rationalizations and anti-patterns: 1,278. Loaded in plan, implement and review of every non-tiny task.
2. The same four paragraphs in the phase files (phase verification, direct execution, compaction, skill loading; 17 places): 3,136. Keep one line each.
3. `production-readiness`, repeats of guardrails §5.2a and review.md: 2,416 of 3,746.
4. Nine rationale passages in review, implement, handoff, plan and ship: 2,086.
5. "Heading-Scoped Read Note" in eight skills: 1,855. By the shared-contracts cache rule a hit means no read and a miss means a full read, so the note never applies. No test needs it.
6. Skill copies of the /implement and /test checklists and repeated anti-patterns (auth, database, API, frontend): 1,901. The pinned workflow floor stays.
7. Output manners already in shared-contracts §Phase Output Compression (plan, implement, review, test, ship): 1,818.
8. Observability text in review and ship: 1,609. Keep the three checks in review.
9. `doc-lookup` repeats (anti-patterns, checklist, trust boundary, dead skip cases): 1,847 besides its note.
10. `red-team-adversarial` 142-160 and 172-178, blocking rules that review.md 152-157 owns: 1,267.

Largest cuts that need a trial: karpathy principles 1-4 (1,496), test.md no-runner block (968), auth JWT diagram (943), doc-lookup rationalizations (878) and URL table (781).

### Ten riskiest cuts (do not make them)

1. Domain floors in implement.md 74-133 and test.md 41-71. They look like duplicates, but skill bodies belong to adopters (ADR-005). Refused before (N5), pinned by tests.
2. review.md 160-218, Burden of Proof and Self-Check.
3. ship.md 131-139 entry conditions and handoff.md 115-125 hard gate.
4. review.md 264-272 and test.md 120, the way back after a failed review or test.
5. implement.md 138-148, escalation with stash. Three other places point to it.
6. Receipt formats and the Resume template (handoff.md 55-88). A wrong format is a validator FAIL.
7. ship.md 173-211, archive, Ship History and hash-chain traps, beyond the small trims listed. They prevent silent damage.
8. Design gate, plan.md 70-90. quick-win reads no other full copy.
9. The /review checklists in the four domain skills. review.md has no floor for them.
10. `doc-lookup` Hard Rule (M9 kept it after a trial), the red-team matrix, and the karpathy checklist (quick-win's only scope-discipline text).

### Contradictions found (fix first; each is a real defect)

- plan.md:134 allows `[P]` batching; implement.md:115 says one step at a time (D14, owner decision).
- shared-contracts says `/handoff` prints a Resume block in chat; handoff.md:45 forbids it.
- UI mismatch: guardrails §4.4 says HIGH, review.md:109 says MEDIUM for metric deviations.
- MEDIUM security finding: review.md:139 needs user acknowledgment; security_guardrails:29 does not block.
- review.md:78 gives a reason that backlog #249 found false.
- `doc-lookup` skip cases 5-6 are allowed in the skill and switched off in implement.md:126.

### Skill verdicts

- Shrink: karpathy 6,164 -> 2,431; doc-lookup 10,358 -> 5,986; red-team 7,311 -> 4,495; database 5,016 -> 3,089; api 4,065 -> 2,510; frontend 4,900 -> 2,271; production-readiness 3,746 -> 1,330; auth 6,523 -> 3,996 (last).
- Keep (at most a small trim): systematic-debugging, using-git-worktrees, dispatching-parallel-agents, subagent-driven-development, test-driven-development.
- Retire or merge: none. Retiring TDD was refused on 2026-12-22 and nothing is new. Merging the two subagent skills saves about 1,000 characters and touches eight kinds of file.

### Unverified

Nothing was edited or run against the test suite. New sizes are targets, not drafted text. Token figures are characters / 4.

## 1. Workflows

### plan.md (10,602 characters)

| Lines | Chars | Class | Content | Other place, and difference in effect | Action | New | Cut |
|---|---|---|---|---|---|---|---|
| 1-13 | 252 | RULE | title, "NO CODING YET" | - | keep | - | - |
| 14-32 | 672 | RULE | gate block and Work Log resolution | AGENTS §Runtime v1 item 4 has a smaller block; this one adds `branch` and `checks:`. Removing `checks:` was refused earlier (N6) | keep | - | - |
| 33-33 | 185 | DUP | Phase Verification | bootstrap.md §2b (306-326). Same effect; §2b adds the error text. A fresh session at this phase has not read §2b, so one line must stay. validate.sh:892 pins the words "Phase Verification" | shorten | 120 | 65 S |
| 34-39 | 487 | DUP | direct execution / when to confirm | AGENTS §Runtime v1 items 6-7. Same effect | one line; keep the pinned phrase "explicitly requested planning" | 130 | 357 S |
| 40-49 | 379 | ENF | gate receipt | validate.sh gate-progression parser (1497-1698, FAIL at 1947/1958) and field check (2042-2113, WARN). The validator sees the result but does not teach the format | keep the format; drop the explaining sentence at line 48 | 250 | 129 S |
| 50-56 | 360 | RULE | Spec Gate | AGENTS §Runtime v1 item 8 and state_machine §Spec Gate say the same; this is where it stops the agent | keep | - | - |
| 57-69 | 1015 | COND | advisory suggestions (/research, /spec-intake ...) | unique triggers | shorten | 380 | 635 T |
| 70-90 | 1187 | COND | Design Gate. Condition: visible UI | guardrails §4.4 (114-135). Differences: AGENTS "UI on any entry" names /plan as the hard gate; quick-win never reads §4.4, so this is its only full copy | keep gate, template and exemption; tighten messages | 760 | 427 S |
| 91-98 | 428 | COND | External References gate. Condition: external dependency/API | unique | keep | - | - |
| 99-102 | 404 | DUP | skill loading paragraph | shared-contracts §Phase-Entry Skill Loading. Same effect; adds only "use it to shape steps". "Recommended Skills" literal pinned by validate.sh:860 | shorten | 190 | 214 S |
| 103-106 | 341 | DUP | "Plan structure" list | same file 119-132 and 145-152 | delete | 0 | 341 S |
| 107-112 | 230 | RULE | database / auth planning lines | overlaps the skills' /plan checklists; ADR-005 makes the workflow the safe carrier | keep | - | - |
| 113-118 | 293 | DUP | compression pointer | shared-contracts §Phase Output Compression | shorten | 130 | 163 S |
| 119-133 | 473 | RULE | output block | only place with the field list | keep | - | - |
| 134-135 | 430 | COND | [P] marker | contradicts implement.md:115 ("exactly ONE plan step at a time (not batched)"). Open owner decision D14 | shorten after D14 is decided | 150 | 280 T |
| 136-137 | 356 | DUP | Confidence explanation | guardrails §4.1; quick-win has it in bootstrap §1. The field itself must stay (N6 refused) | shorten | 110 | 246 S |
| 138-144 | 631 | RULE | output rules | line 141 repeats 150; 143 repeats AGENTS brevity | delete 141 and 143, trim 142 | 400 | 231 S |
| 145-151 | 301 | RULE | quality gates | unique as a list | keep | - | - |
| 152-153 | 618 | RULE | Frozen Spec Pre-Check | unique (ADR-010 nuance, own-spec exemption) | keep | - | - |
| 154-162 | 393 | RULE | Spec Feedback Loop | review.md:170 routes here | keep | - | - |
| 163-176 | 296 | RULE | Work Log update, `## Known Risk` | section name pinned by test_worklog_section_naming.py | keep | - | - |
| 177-178 | 82 | RAT | "persists across sessions" | - | delete | 0 | 82 S |
| 179-182 | 100 | DUP | Token Budget Checkpoint | pointer to token-governance, no rule of its own; no test or tool names it | delete | 0 | 100 S |
| 183-190 | 398 | RULE | Phase Summary with Confidence | ship.md:66-68 reads it | keep; drop the "because" clause | 290 | 108 S |
| 191-193 | 96 | DUP | state transition | state_machine.md | delete the sentence, keep the heading | 22 | 74 S |
| 194-194 | 57 | RULE | offer /test-skeleton | - | keep | - | - |
| 195-196 | 138 | DUP | no "waiting" line | lines 34-36 and shared-contracts §Phase Output Compression | delete | 0 | 138 S |

### implement.md (15,683 characters)

| Lines | Chars | Class | Content | Other place, and difference in effect | Action | New | Cut |
|---|---|---|---|---|---|---|---|
| 1-9 | 178 | RULE | title, hard gate | - | keep | - | - |
| 10-11 | 194 | DUP | Phase Verification | bootstrap §2b | shorten | 120 | 74 S |
| 12-17 | 870 | RULE | resume after review, Diff Base SHA, Checkpoint SHA | unique; SHA fields also checked at validate.sh:1409-1423 (WARN) | keep | - | - |
| 18-22 | 212 | ENF | gate receipt | validate.sh gate progression (FAIL) | keep the format | - | - |
| 23-27 | 351 | DUP | next phase per tier | AGENTS §Classification Freeze; guardrails §10.2. Same effect | one line | 130 | 221 S |
| 28-37 | 678 | DUP | direct execution | AGENTS §Runtime v1 items 6-7. Line 32 "cite the plan section" is unique | keep line 32 and the pinned phrase "explicitly requested implementation" | 260 | 418 S |
| 38-41 | 204 | DUP | compaction check | handoff.md §6; copies in review 12-14 and ship 43-45 | shorten | 110 | 94 S |
| 42-46 | 293 | RULE | Pre-Execution Check, Global Lessons | unique | keep | - | - |
| 47-47 | 337 | DUP | skill loading | shared-contracts §Phase-Entry Skill Loading | shorten, keep "Recommended Skills" | 150 | 187 S |
| 48-48 | 174 | RULE | Non-goal conflict | unique | keep | - | - |
| 49-49 | 409 | DUP | Confidence Gate | guardrails §4.1; bootstrap §1 for quick-win. Difference: per step here, per task there | shorten to the per-step difference | 170 | 239 S |
| 50-55 | 739 | DUP | plan-derived skill check | bootstrap §3.6 complexity table: same thresholds, later moment (the plan now exists) | two lines | 330 | 409 S |
| 56-57 | 239 | DUP | discovery ownership | guardrails §4.3, nearly the same words; quick-win does not read §4.3 | shorten | 95 | 144 S |
| 58-59 | 91 | RULE | target files only | - | keep | - | - |
| 60-73 | 1140 | COND | Design Approval Check. Condition: UI | guardrails §4.4. Unique here: "ask if approval is pending" (67) and the non-UI exemption (72) | trim messages | 720 | 420 S |
| 74-113 | 2548 | RULE | domain floors (TDD, API, DB, UI, auth, debug) | repeat the skills on purpose: skill bodies are adopter-owned (ADR-005). Pinned by test_method_floor_dispositions.py, test_debug_/test_tdd_workflow_delegation.py. Removal refused (N5) | KEEP; cut the copy in the skill | - | - |
| 114-118 | 250 | RULE | plan execution discipline | - | keep | - | - |
| 119-133 | 1407 | RULE | subagent, doc-lookup and worktree floors | pinned (same tests + test_doc_lookup_workflow_delegation.py) | KEEP | - | - |
| 134-137 | 362 | RULE | 5-Gate pointer | pinned by test_vbc_retirement.py | keep | - | - |
| 138-148 | 2126 | RULE | Mid-Execution Guard, stash procedure | the canonical procedure; state_machine.md:31, handoff.md:25 and validate.sh:2016 point here. Only the thresholds repeat state_machine.md | KEEP | - | - |
| 149-150 | 377 | RAT | why the reverse transition exists | audit history | delete | 0 | 377 S |
| 151-154 | 414 | DUP | Scope Breach Detection | same file line 176 and 5-Gate gate 1. Difference: names the git command | shorten | 190 | 224 S |
| 155-161 | 231 | ENF | phase summary | validate.sh:1969 (WARN if section missing) | keep | - | - |
| 162-167 | 304 | DUP | compression text | shared-contracts §Phase Output Compression | shorten | 150 | 154 S |
| 168-175 | 175 | RULE | output block | - | keep | - | - |
| 176-176 | 160 | RULE | scope divergence line | - | keep | - | - |
| 177-180 | 244 | DUP | output manners | shared-contracts, AGENTS brevity | delete | 0 | 244 S |
| 181-188 | 526 | DUP | Security Quick-Scan | security_guardrails §6 (line 64) and §2. Same effect | one or two lines | 210 | 316 S |
| 189-202 | 450 | HOW | Heading-Scoped Read Note | trial B (2026-11-07): agents read the whole file in one call, saving 0.5%. It only feeds the analyzer; pinned by test_lifecycle_token_consumption.py:319-333 | delete only together with the test, the analyzer and context-budget.md:100 | 0 | 450 T |

### review.md (19,280 characters)

| Lines | Chars | Class | Content | Other place, and difference in effect | Action | New | Cut |
|---|---|---|---|---|---|---|---|
| 1-9 | 118 | RULE | title | - | keep | - | - |
| 10-11 | 268 | DUP | Phase Verification | bootstrap §2b | shorten, keep the SHA refresh | 160 | 108 S |
| 12-15 | 196 | DUP | compaction check | handoff §6 | shorten | 100 | 96 S |
| 16-27 | 757 | RULE | spec drift linter | command and "advisory/non-blocking" pinned by test_spec_drift_linter.py:163-170 | keep | - | - |
| 28-31 | 453 | DUP | skill loading | shared-contracts. Unique: use each skill's "During /review" list | shorten | 230 | 223 S |
| 32-33 | 45 | RULE | heading | - | keep | - | - |
| 34-35 | 149 | RAT | lesson citation | - | delete | 0 | 149 S |
| 36-41 | 661 | RULE | fresh reviewer, what it may see | unique | keep | - | - |
| 42-43 | 155 | RAT | why | - | delete | 0 | 155 S |
| 44-45 | 392 | COND | external signal. Condition: architecture-change / trust boundary | unique MUST | keep the MUST, drop the last sentence | 300 | 92 S |
| 46-49 | 775 | RULE | doc-lookup floor | pinned by test_doc_lookup_workflow_delegation.py | keep | - | - |
| 50-61 | 703 | HOW | 5-Axis table | general review knowledge. The decision part is "block on critical/high" and the severity per axis; methodology.md:8 cites it | two lines: axes with severity, blocking rule | 330 | 373 T |
| 62-63 | 163 | HOW | 100-line sizing | general | delete | 0 | 163 T |
| 64-65 | 252 | COND | governance diffs. Condition: rules/docs changed | guardrails §13 | keep | - | - |
| 66-67 | 155 | HOW | feedback categories | general | delete | 0 | 155 T |
| 68-70 | 364 | DUP | rationalizations to reject | karpathy-principles 118-127 (three of the four); guardrails §4.5 (the evidence rule, not on the core reading list) | one line. Do not cut both copies | 130 | 234 S |
| 71-75 | 210 | RULE | compatibility, guardrails, scope | - | keep | - | - |
| 76-76 | 210 | DUP | external dependency discipline | same file 134 | merge into 134 | 0 | 210 S |
| 77-77 | 136 | RULE | known-risk mitigation present | unique | keep | - | - |
| 78-79 | 373 | RAT | ACX shim enforcement (Claude only) | its reason ("will NOT receive native skill injection") is false per backlog #249: preload delivers nothing | delete with #249 | 0 | 373 S |
| 80-92 | 993 | DUP | Error Observability | guardrails §5.2/§5.2a (159-176); third copy in production-readiness §1. Difference: §5 is not on the /review reading list, so a fresh reviewer has only this copy. Heading is a registry anchor (trigger-registry.yaml:441) | keep heading + 3 checks | 330 | 663 S |
| 93-111 | 1234 | COND | Design Compliance. Condition: UI | guardrails §4.4. EFFECT DIFFERS: §4.4 step 4 says any visual mismatch = HIGH, here a metric deviation = MEDIUM. The six-line attribute list is general | keep link check and severity map, drop the attribute list | 620 | 614 T |
| 112-126 | 479 | COND | Design Compliance output | - | keep the table, tighten | 430 | 49 T |
| 127-135 | 670 | DUP | Security Scan list | security_guardrails §1-§4, §6. Same checks | pointer + external-reference warning | 300 | 370 S |
| 136-142 | 316 | DUP | Security Verdict | security_guardrails line 29 and §6. EFFECT DIFFERS: MEDIUM needs "user acknowledgment" here, "flagged but do not block" there | one line after choosing one rule | 150 | 166 S |
| 143-151 | 471 | DUP | Red Team trigger | red-team skill 20-34. The matrix lives only in the skill | shorten | 190 | 281 S |
| 152-159 | 458 | RULE | Red Team Verdict | skill 142-157 has the same. Keep this copy (framework-owned), cut the skill copy | keep | - | - |
| 160-210 | 3228 | RULE | Burden of Proof | the most valuable block in this file; strings pinned by test_lifecycle_contract.py:72-84; validate.sh:1812-1822 and 2011 WARN | KEEP | - | - |
| 211-218 | 578 | RULE | Self-Check | pinned (same test) | keep | - | - |
| 219-238 | 1176 | RULE | output format | partly shared-contracts. "Do not reprint the full task description" pinned | trim the compression rules | 830 | 346 S |
| 239-249 | 933 | COND | Domain Decisions tags. Condition: spec has that section | unique | shorten | 480 | 453 T |
| 250-256 | 429 | RULE | backlog registration | unique Kind/Priority mapping | keep | - | - |
| 257-263 | 201 | ENF | phase summary | validate.sh:1969 | keep | - | - |
| 264-272 | 628 | RULE | Reverse Transition | validate.sh:1611-1670; test_validator_false_positives.py:1211-1321 | KEEP | - | - |
| 273-276 | 325 | RULE | external review results | unique | keep | - | - |
| 277-294 | 626 | HOW | Heading-Scoped Read Note | as implement.md | delete only with test + analyzer | 0 | 626 T |

### test.md (11,821 characters)

| Lines | Chars | Class | Content | Other place, and difference in effect | Action | New | Cut |
|---|---|---|---|---|---|---|---|
| 1-9 | 261 | RULE | title | - | keep | - | - |
| 10-11 | 264 | DUP | Phase Verification | bootstrap §2b | shorten | 160 | 104 S |
| 12-26 | 803 | RULE | depth and skeleton | dispatches to test-classify.md / test-skeleton.md | keep | - | - |
| 27-36 | 653 | COND | AC traceability. Condition: feature / architecture-change | canonical copy; ship.md repeats it | keep; cut the ship copy | - | - |
| 37-40 | 358 | DUP | skill loading | shared-contracts | shorten | 180 | 178 S |
| 41-71 | 2192 | RULE | domain test floors | pinned (test_method_floor_dispositions.py, test_debug_workflow_delegation.py) | KEEP; cut the copy in the skill | - | - |
| 72-73 | 224 | HOW | where tests go | general, except the TESTING_PROTOCOL.md pointer | keep the pointer | 90 | 134 T |
| 74-88 | 2418 | COND | no test runner. Condition: none installed | unique rules per tier; biggest block in the file and rarely reached | restate as a small table: who may, what to record, receipt | 1450 | 968 T |
| 89-90 | 142 | RULE | run command | - | keep | - | - |
| 91-101 | 615 | DUP | adversarial cases | red-team skill matrix 24-32 | three lines | 300 | 315 S |
| 102-107 | 513 | RULE | 5-Gate pointer + phase criteria | pinned by test_vbc_retirement.py | keep | - | - |
| 108-109 | 556 | DUP | Gate 2 exception | same file 75-86 | one line | 130 | 426 S |
| 110-126 | 1178 | RULE | persist evidence, reverse edge, receipt | reverse edge pinned by test_debug_workflow_delegation.py; receipts checked by the validator | KEEP | - | - |
| 127-145 | 946 | RULE | output | partly shared-contracts; two strings pinned | trim | 560 | 386 S |
| 146-152 | 227 | ENF | phase summary | validate.sh:1969 | keep | - | - |
| 153-163 | 471 | HOW | Heading-Scoped Read Note | as implement.md | delete only with test + analyzer | 0 | 471 T |

### handoff.md (10,351 characters)

| Lines | Chars | Class | Content | Other place, and difference in effect | Action | New | Cut |
|---|---|---|---|---|---|---|---|
| 1-13 | 384 | RULE | title | - | keep | - | - |
| 14-20 | 492 | DUP | trigger conditions | AGENTS §Delivery Gates, guardrails §10.6. A validator message cites this heading (validate.sh:2033) | keep heading, two lines | 230 | 262 S |
| 21-24 | 379 | DUP | Phase Verification | bootstrap §2b | shorten; keep "refresh Checkpoint SHA only" | 210 | 169 S |
| 25-26 | 477 | RULE | uncommitted WIP guard | unique | keep | - | - |
| 27-32 | 889 | RULE | interrupted handoff resume | the completeness list repeats the template below; validate.sh:1885-1897 checks three sub-sections | shorten | 330 | 559 S |
| 33-40 | 845 | COND | platforms. Condition: Codex Web has no file writes | unique | keep | - | - |
| 41-54 | 678 | RULE | what goes to chat | CONTRADICTION: shared-contracts §Phase Output Compression says chat gets "pointer to archived Work Log + 3-line Resume block"; here chat gets Layer 1 and never the Resume Block | keep; fix shared-contracts | - | - |
| 55-84 | 969 | ENF | Resume template | validate.sh:1873-1899 needs Read Map, Skip List, Context Snapshot (FAIL on the current branch at 2029) | KEEP | - | - |
| 85-88 | 176 | ENF | receipt | validate.sh gate progression | keep | - | - |
| 89-90 | 179 | RAT | why the receipt | - | delete | 0 | 179 S |
| 91-100 | 527 | RULE | lock release | pinned by test_worklog_lock_blocking.py:352 | keep; drop the parenthesis | 430 | 97 S |
| 101-102 | 287 | RAT | why Read Map ("40-60%") | unmeasured number | delete | 0 | 287 S |
| 103-106 | 457 | DUP | skill-aware handoff | shared-contracts. No stub in .agent/skills lists handoff in `phases:` (checked all 13), so it does nothing today | one line, keep "Recommended Skills" | 150 | 307 S |
| 107-114 | 677 | RULE | reviewer summary, closure choice | closure labels also in ship.md 122-126 | keep here | - | - |
| 115-125 | 386 | RULE | HARD GATE: minimum references | - | KEEP | - | - |
| 126-133 | 228 | ENF | phase summary | validate.sh:1969 | keep | - | - |
| 134-135 | 187 | RAT | why one line | - | delete | 0 | 187 S |
| 136-143 | 747 | RULE | delta-only rule, protected sections | protected list partly repeats 151 | keep; merge 142 into 151 | 560 | 187 T |
| 144-152 | 1194 | RULE | compaction | canonical for three other files; test_skill_notes_contract.py:171-180 and validate.sh:825 | KEEP | - | - |
| 153-156 | 193 | HOW | token reflection | nobody reads the result | delete | 0 | 193 T |

### ship.md (24,216 characters)

| Lines | Chars | Class | Content | Other place, and difference in effect | Action | New | Cut |
|---|---|---|---|---|---|---|---|
| 1-13 | 228 | RULE | title | - | keep | - | - |
| 14-15 | 264 | DUP | Phase Verification | bootstrap §2b | shorten | 160 | 104 S |
| 16-37 | 917 | RULE | gate block, receipt, log resolution | - | keep | - | - |
| 38-42 | 444 | DUP | direct execution | AGENTS §Runtime v1 items 6-7 | one line; keep "explicitly requested shipping" | 190 | 254 S |
| 43-46 | 274 | DUP | compaction check | handoff §6 | shorten | 90 | 184 S |
| 47-54 | 444 | RULE | rollback plan check | advisory | keep | - | - |
| 55-65 | 1079 | DUP | Gate Receipt Audit | guardrails §10.2 has the phase sets; validate.sh enforces them (FAIL 1947/1958). Agents without file access have only this text | keep sets + no-file path, merge the fail sentences | 620 | 459 S |
| 66-69 | 342 | RULE | Confidence Trace | - | keep | - | - |
| 70-78 | 826 | RULE | Ship Checklist | validate.sh:872,877; test_skill_notes_contract.py:263-267 | KEEP | - | - |
| 79-84 | 835 | COND | Knowledge Nudge. Condition: quick-win / hotfix | unique, but it is one more question to the user on every small ship (see backlog #125) | shorten | 360 | 475 T |
| 85-96 | 1241 | DUP | Observability Readiness | guardrails §5.2a + §12.5; review.md 80-92; production-readiness §1-3 (fourth copy). Unique: `## Observability` and the detect/succeed question | shorten | 430 | 811 S |
| 97-109 | 968 | DUP | Spec-Test Traceability | test.md 27-36. Unique: warn text and exemption. 108 is rationale | shorten | 330 | 638 S |
| 110-117 | 683 | RULE | 5-Gate pointer + skills | pinned | keep; trim the skill sentence | 560 | 123 S |
| 118-121 | 549 | RULE | re-sync and re-test before merge | unique | keep | - | - |
| 122-128 | 349 | DUP | closure options | handoff.md 112. quick-win/hotfix never run handoff, so keep the labels | one line + prohibition | 210 | 139 S |
| 129-130 | 135 | DUP | observability pointer | points to 85 in the same file | delete | 0 | 135 S |
| 131-139 | 800 | RULE | HARD entry conditions | - | KEEP | - | - |
| 140-155 | 562 | RULE | output block | - | trim the bold sentence | 420 | 142 S |
| 156-161 | 384 | DUP | compression rules | shared-contracts | one line | 90 | 294 S |
| 162-168 | 194 | ENF | phase summary | validate.sh:1969 | keep | - | - |
| 169-172 | 346 | RULE | review snapshot routing | validate.sh:951 string, 1029 check | KEEP | - | - |
| 173-185 | 1275 | RULE | Ship Guard, guarded write commands, caps | the commands are executed by test_ship_guard_template.py | KEEP | - | - |
| 186-197 | 1263 | RULE | Ship History | unique traps (append mode, link depth); heartbeat wording pinned. Line 186 says "template above" but the template is below | keep; tighten 186 | 1000 | 263 T |
| 198-199 | 1325 | RULE | decision disposition, move to archive | unique traps | KEEP | - | - |
| 200-200 | 119 | RULE | no duplicate lessons | - | keep | - | - |
| 201-206 | 640 | RULE | INDEX.jsonl command | - | keep | - | - |
| 207-211 | 1164 | RULE | INDEX.jsonl do / do not | 207 and 208 describe what the helper already does or rejects; 210 is legacy INDEX.md | drop 207 and 210, keep the rest | 830 | 334 S |
| 212-223 | 1786 | RULE | backlog, intake cleanup, freeze | unique | keep | - | - |
| 224-227 | 496 | COND | Knowledge Consolidation. Condition: spec has primary_domain | unique; "Primary Domain Snapshot" pinned at validate.sh:961 | keep | - | - |
| 228-229 | 297 | RAT | forward-only rollout | migration note for old specs; no test or tool names it | delete | 0 | 297 S |
| 230-234 | 1171 | COND | Domain Doc Gate | strings pinned at validate.sh:956,966 | shorten around the pins | 880 | 291 T |
| 235-253 | 1359 | COND | L2 entry format and steps | unique format | keep | - | - |
| 254-255 | 350 | RULE | SSoT heartbeat | test_ssot_heartbeat_contract.py:29-44 | keep | - | - |
| 256-265 | 497 | RULE | lock release | test_worklog_lock_blocking.py:352 | keep; drop the parenthesis | 430 | 67 S |
| 266-277 | 610 | HOW | post-ship suggestions | advisory | three lines | 330 | 280 T |

## 2. Skills

### karpathy-principles (6,164 characters)

- **Verdict: shrink** (to about 2,431 characters; 4,355 with safe cuts only).
- Loaded: plan + implement + review of every non-tiny task: highest load of all skills. Analyzer load factor 16.18.
- What a strong model would not do unprompted: "every changed line traces to the request", mention-don't-delete dead code, remove only your own orphans, extract at 3+ uses, separate simplification commits.
- Specific 785, general 2,614, duplicate 1,278, overhead 1,487 characters.
- Behaviour that could be lost: More speculative abstraction and drive-by edits. quick-win does not read guardrails §5.4/§7, so for quick-win this body is the only carrier. Keep the checklist.
- Earlier decisions: N11/M7 kept a different line (skill count in bootstrap) and never tested this body, so a body trial is new. #212 suspects this skill of steering agents to `max(id)+1`; the same trial can test that.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-17 | 724 | META | front matter, when to apply | drop the bias paragraph and the trigger line | 470 | 254 S |
| 18-73 | 1926 | GEN | principles 1-4 (same points as the checklist) | merge the few unique lines into the checklist | 430 | 1496 T |
| 74-93 | 785 | FACT | checklist (the shared-contracts cache needs at least 2 checklist bullets) | keep | - | - |
| 94-108 | 688 | GEN | simplification checklist | keep three rules | 260 | 428 T |
| 109-117 | 277 | META | Heading-Scoped Read Note | delete | 0 | 277 S |
| 118-136 | 1278 | DUP | rationalizations and anti-patterns: review.md:68, guardrails §4.5, own checklist | delete | 0 | 1278 S |
| 137-143 | 486 | META | provenance (pinned by test_skill_provenance.py) | keep | - | - |

### doc-lookup (10,358 characters)

- **Verdict: shrink** (to about 5,986 characters; 8,228 with safe cuts only).
- Loaded: implement + review when a listed framework is used. Analyzer load factor 5.1.
- What a strong model would not do unprompted: When a lookup is required, when it may be skipped, trace format, what to do when a fetch fails, trust boundary, match the pinned version.
- Specific 4,885, general 2,563, duplicate 1,695, overhead 1,215 characters.
- Behaviour that could be lost: Fewer lookups if the Hard Rule weakens. M9 kept its wording after a trial: do not reword it here.
- Earlier decisions: M9 (tool wording) kept at baseline: respected. The floors in implement/review stay.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-20 | 654 | META | front matter, when to apply | keep | - | - |
| 21-34 | 979 | FACT | Hard Rule, When to Fetch | keep the wording (M9) | - | - |
| 35-45 | 905 | FACT | When You May Skip; cases 5-6 are switched off at /implement by implement.md:126 | drop cases 5-6 (then trim implement.md:126 and its test) | 555 | 350 S |
| 46-49 | 419 | FACT | Platform Awareness | keep | - | - |
| 50-70 | 1261 | GEN | URL registry of 12 well-known sites | keep heading, 1-2 example rows and the app-init note | 480 | 781 T |
| 71-80 | 909 | FACT | Fetch Protocol | tighten | 620 | 289 T |
| 81-88 | 927 | DUP | Trust Boundary: AGENTS §Untrusted Tool Output. Unique: domain allowlist, discard message | shorten | 430 | 497 S |
| 89-99 | 711 | FACT | Failure Handling | keep | - | - |
| 100-115 | 962 | FACT | checklist; 105, 106 and 114 say one thing | merge | 640 | 322 S |
| 116-125 | 878 | GEN | Common Rationalizations | delete | 0 | 878 T |
| 126-141 | 424 | GEN | conflict template | one line | 130 | 294 T |
| 142-150 | 283 | META | Heading-Scoped Read Note (its scope leaves out the Hard Rule) | delete | 0 | 283 S |
| 151-159 | 768 | DUP | Anti-Patterns: repeats of the protocol and checklist | one line (app-init §5 asks for the heading) | 90 | 678 S |
| 160-165 | 278 | META | references | keep | - | - |

### red-team-adversarial (7,311 characters)

- **Verdict: shrink** (to about 4,495 characters; 5,331 with safe cuts only).
- Loaded: review + test for hotfix/feature/architecture-change. Analyzer load factor 13.08.
- What a strong model would not do unprompted: Trigger matrix (only copy), CRITICAL needs a concrete path, three modes, report formats.
- Specific 2,885, general 1,826, duplicate 1,640, overhead 960 characters.
- Behaviour that could be lost: Fewer attack ideas from smaller models if the category lists go. Never add a findings cap again (removed by trial C1; test_lite_review_cases.py).
- Earlier decisions: C1 adopted; nothing refused about body length.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-13 | 685 | META | front matter, overview | shorten the overview | 480 | 205 S |
| 14-19 | 450 | FACT | Ironclad Rules | keep | - | - |
| 20-33 | 547 | FACT | matrix | keep | - | - |
| 34-37 | 244 | DUP | trigger logic: line 22 and review.md 145-150 | delete, keep the Modes heading | 10 | 234 S |
| 38-46 | 537 | FACT | Lite mode | keep | - | - |
| 47-72 | 1021 | GEN | Full mode: standard attack categories | keep the four category names with one line each | 560 | 461 T |
| 73-92 | 805 | GEN | Beast Mode: standard resilience categories | keep three names with one line each | 430 | 375 T |
| 93-132 | 1040 | FACT | output formats | keep | - | - |
| 133-141 | 275 | META | Heading-Scoped Read Note | delete | 0 | 275 S |
| 142-160 | 1045 | DUP | Blocking Rules: review.md 152-157 (framework-owned copy) | pointer | 130 | 915 S |
| 161-171 | 311 | FACT | Work Log format | keep | - | - |
| 172-178 | 351 | DUP | Common Mistakes: repeats rules 2, 3 and the matrix | delete | 0 | 351 S |

### auth-security (6,523 characters)

- **Verdict: shrink, last and only with a trial** (to about 3,996 characters; 5,465 with safe cuts only).
- Loaded: plan + implement + review + test when auth is touched (hard trigger). Analyzer load factor 6.42.
- What a strong model would not do unprompted: Numbers (15-30 min, 7-30 days, 5 failures, cost 12+), review checklist, precedence rule, app-init slot.
- Specific 2,857, general 1,559, duplicate 1,522, overhead 585 characters.
- Behaviour that could be lost: Adopters who never run /app-init lose default conventions. Auth is the wrong place to save characters: trial with hidden security tests first.
- Earlier decisions: N5 keeps the workflow floors. This cuts the skill copy, not the floor.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-25 | 1036 | FACT | front matter, when to apply, precedence | keep | - | - |
| 26-46 | 943 | GEN | JWT sequence diagram; pushes every project towards JWT | delete | 0 | 943 T |
| 47-59 | 722 | FACT | token and password rules | keep | - | - |
| 60-78 | 616 | GEN | RBAC explainer | one line | 90 | 526 T |
| 79-90 | 562 | FACT | session and input rules | keep | - | - |
| 91-97 | 211 | FACT | /plan checklist | keep | - | - |
| 98-105 | 374 | DUP | /implement checklist: implement.md 103-108. Unique: every endpoint checked, no PII in JWT, CORS | keep the unique lines | 270 | 104 S |
| 106-112 | 326 | FACT | /review checklist (no floor exists in review.md) | KEEP | - | - |
| 113-120 | 272 | DUP | /test checklist: test.md 44-50. Unique: password change invalidates tokens | keep the unique line | 90 | 182 S |
| 121-129 | 226 | META | Heading-Scoped Read Note | delete | 0 | 226 S |
| 130-141 | 876 | DUP | Anti-Patterns: 6 of 9 repeat rules above. Unique: server-side role check, shared admin token, CSRF | keep the three | 330 | 546 S |
| 142-148 | 359 | META | references | keep | - | - |

### database-design (5,016 characters)

- **Verdict: shrink** (to about 3,089 characters; 4,141 with safe cuts only).
- Loaded: plan + implement + review + test when the schema changes. Analyzer load factor 6.42.
- What a strong model would not do unprompted: Naming and audit-column convention, forward-only exception, never edit a shipped migration, review checklist.
- Specific 2,110, general 1,332, duplicate 1,099, overhead 475 characters.
- Behaviour that could be lost: Default conventions for projects without an ADR.
- Earlier decisions: N5 floors stay; three strings in this body are pinned by test_method_floor_dispositions.py.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-26 | 1026 | FACT | front matter, when to apply, table rules | keep | - | - |
| 27-34 | 413 | GEN | relationship table | delete | 0 | 413 T |
| 35-41 | 299 | GEN | index strategy | one line | 90 | 209 T |
| 42-48 | 461 | FACT | migration rules (pinned strings) | keep | - | - |
| 49-61 | 620 | GEN | query patterns, data integrity | two lines | 190 | 430 T |
| 62-69 | 249 | FACT | /plan checklist | keep | - | - |
| 70-76 | 305 | DUP | /implement checklist: implement.md 90-95. The "up → verify → down" string is pinned | keep the pinned line and NOT NULL/DEFAULT | 190 | 115 S |
| 77-83 | 374 | FACT | /review checklist | KEEP | - | - |
| 84-91 | 186 | META | Heading-Scoped Read Note | delete | 0 | 186 S |
| 92-102 | 794 | DUP | Anti-Patterns: 5 of 8 repeat rules above | keep heading + ORM auto-sync, DDL/DML | 220 | 574 S |
| 103-108 | 289 | META | references | keep | - | - |

### api-design (4,065 characters)

- **Verdict: shrink** (to about 2,510 characters; 3,638 with safe cuts only).
- Loaded: implement + review + test when endpoints change. Analyzer load factor 5.98.
- What a strong model would not do unprompted: Error envelope and pagination shape (a convention choice), batch validation errors, review checklist.
- Specific 1,608, general 1,578, duplicate 431, overhead 448 characters.
- Behaviour that could be lost: Consistency between endpoints if the two JSON shapes go: keep them.
- Earlier decisions: N5 floors stay.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-19 | 563 | FACT | front matter, when to apply | keep | - | - |
| 20-35 | 538 | GEN | naming, HTTP method table | one line | 120 | 418 T |
| 36-49 | 206 | FACT | error envelope | keep | - | - |
| 50-61 | 444 | GEN | status code table | one line: 400 vs 422 vs 409 | 110 | 334 T |
| 62-74 | 145 | FACT | pagination shape | keep | - | - |
| 75-85 | 430 | FACT | versioning, validation | keep | - | - |
| 86-96 | 431 | DUP | /implement checklist: implement.md 81-88. Unique: no sensitive data in URL, spec examples match | keep the two | 190 | 241 S |
| 97-103 | 264 | FACT | /review checklist | KEEP | - | - |
| 104-111 | 186 | META | Heading-Scoped Read Note | delete | 0 | 186 S |
| 112-121 | 596 | GEN | Anti-Patterns | keep heading + "200 with success:false", leaked DB columns | 220 | 376 T |
| 122-127 | 262 | META | references | keep | - | - |

### frontend-patterns (4,900 characters)

- **Verdict: shrink** (to about 2,271 characters; 4,575 with safe cuts only).
- Loaded: implement + review + test when UI changes. Analyzer load factor 3.1.
- What a strong model would not do unprompted: Primary action reachable on mobile width, four states, review checklist.
- Specific 1,450, general 2,994, duplicate 0, overhead 456 characters.
- Behaviour that could be lost: React-flavoured defaults for projects without an ADR. Check real screens in the trial, not only tests.
- Earlier decisions: N5 floors stay. The mobile line stays.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-19 | 622 | FACT | front matter, when to apply | keep | - | - |
| 20-25 | 222 | GEN | component structure | one line | 90 | 132 T |
| 26-45 | 672 | GEN | directory tree (React) | delete; the ADR owns it | 0 | 672 T |
| 46-58 | 717 | GEN | state and data fetching | two lines | 200 | 517 T |
| 59-70 | 565 | GEN | forms and errors | two lines | 220 | 345 T |
| 71-80 | 529 | FACT | /implement checklist: 74, 75 and 79 repeat implement.md 97-101; accessibility, mobile and i18n lines are unique | keep the unique ones | 390 | 139 S |
| 81-87 | 299 | FACT | /review checklist | KEEP | - | - |
| 88-95 | 186 | META | Heading-Scoped Read Note | delete | 0 | 186 S |
| 96-106 | 818 | GEN | Anti-Patterns | keep heading + two lines | 180 | 638 T |
| 107-112 | 270 | META | references | keep | - | - |

### production-readiness (3,746 characters)

- **Verdict: shrink** (to about 1,330 characters; 1,330 with safe cuts only).
- Loaded: review + ship for feature/architecture-change. Analyzer load factor 9.76.
- What a strong model would not do unprompted: `## Observability` template, rollback signals.
- Specific 878, general 0, duplicate 1,001, overhead 1,867 characters.
- Behaviour that could be lost: Small: guardrails §5.2a, review and ship carry the rule. Do not cut the review.md copy and this one in the same change.
- Earlier decisions: No earlier refusal found.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-19 | 868 | META | front matter, overview, when to use | trim the overview | 560 | 308 S |
| 20-29 | 519 | DUP | error surface audit: guardrails §5.2a, review.md 80-92 | pointer + "context is actionable" | 150 | 369 S |
| 30-49 | 878 | FACT | log sink template, rollback signals | keep, tighten | 620 | 258 S |
| 50-57 | 236 | META | Heading-Scoped Read Note | delete | 0 | 236 S |
| 58-64 | 323 | META | what it does not cover | delete | 0 | 323 S |
| 65-73 | 482 | DUP | Anti-Patterns: same as the audit table | delete | 0 | 482 S |
| 74-79 | 440 | META | interaction with other skills | delete | 0 | 440 S |

### systematic-debugging (1,983 characters)

- **Verdict: keep, small trim** (to about 1,537 characters; 1,537 with safe cuts only).
- Loaded: on failure and hotfix. Analyzer load factor 7.88.
- What a strong model would not do unprompted: One variable at a time, no fix without root cause. General knowledge, but a discipline that is easily skipped under pressure.
- Specific 1,714, general 0, duplicate 269, overhead 0 characters.
- Behaviour that could be lost: Four phase headings and one string are pinned; trimming saves little.
- Earlier decisions: test_debug_workflow_delegation.py makes the skill the owner of the method.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-17 | 817 | FACT | overview, Ironclad Rules | trim the overview | 640 | 177 S |
| 18-50 | 897 | FACT | when to use, four phases (headings pinned) | keep | - | - |
| 51-57 | 269 | DUP | Common Mistakes: repeats rules 1-3 and phase 4 | delete | 0 | 269 S |

### test-driven-development (762 characters)

- **Verdict: keep**.
- Loaded: implement + test when TDD applies. Analyzer load factor 5.54.
- What a strong model would not do unprompted: Mostly the user opt-out and trigger scope, not the text.
- Specific 762, general 0, duplicate 0, overhead 0 characters.
- Behaviour that could be lost: Not proposed for cutting.
- Earlier decisions: Retirement was REFUSED on 2026-12-22 (retire-verification-before-completion.md, skill-ecosystem.log.md). Nothing new, so not proposed.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-26 | 762 | FACT | whole file | keep | - | - |

### dispatching-parallel-agents (1,679 characters)

- **Verdict: keep, small trim; merge not worth it** (to about 1,332 characters; 1,679 with safe cuts only).
- Loaded: implement when 3+ independent subtasks. Analyzer load factor 2.22.
- What a strong model would not do unprompted: When NOT to split; Definition of Done.
- Specific 1,242, general 437, duplicate 0, overhead 0 characters.
- Behaviour that could be lost: Merging with subagent-driven-development would save about 1,000 characters but needs registry, compact index, provenance, lifecycle scenarios, golden, routing, evals and count tests to change.
- Earlier decisions: No earlier refusal of this merge found in docs/specs, docs/adr, docs/reviews, docs/architecture.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-30 | 1242 | FACT | front matter, when / when not, pattern | keep | - | - |
| 31-42 | 437 | GEN | best practices, common mistakes | one line | 90 | 347 T |

### subagent-driven-development (774 characters)

- **Verdict: keep**.
- Loaded: implement when 4+ files / cross-module. Analyzer load factor 2.22.
- What a strong model would not do unprompted: The primary agent owns integration and final verification.
- Specific 774, general 0, duplicate 0, overhead 0 characters.
- Behaviour that could be lost: Not proposed for cutting.
- Earlier decisions: See dispatching-parallel-agents.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-23 | 774 | FACT | whole file | keep | - | - |

### using-git-worktrees (2,150 characters)

- **Verdict: keep, small trim** (to about 1,549 characters; 2,150 with safe cuts only).
- Loaded: bootstrap + implement for parallel branches. Analyzer load factor 2.44.
- What a strong model would not do unprompted: Nesting and submodule detection, `git check-ignore` rule: real traps with exact commands.
- Specific 1,009, general 1,141, duplicate 0, overhead 0 characters.
- Behaviour that could be lost: Do not cut 18-28.
- Earlier decisions: None found.

| Lines | Chars | Kind | Content | Action | New | Cut |
|---|---|---|---|---|---|---|
| 1-17 | 615 | GEN | front matter, overview, naming | trim the overview | 430 | 185 T |
| 18-28 | 1009 | FACT | safety checks | KEEP | - | - |
| 29-37 | 333 | GEN | setup commands | one line | 110 | 223 T |
| 38-43 | 193 | GEN | common mistakes | delete | 0 | 193 T |

## 3. Tests and validator checks that pin these texts

Paths are relative to the repository. `validate.ps1` is the twin of `validate.sh`.

| Pin | What it needs |
|---|---|
| `.agentcortex/bin/validate.sh:794, 825` | `<worklog-key>` in plan, handoff, ship; `<worklog-key>-<YYYYMMDD>` in the archive contract files |
| `validate.sh:860` (`validate.ps1:891`) | "Recommended Skills" in all six phase files |
| `validate.sh:872, 877` (`validate.ps1:902`) | ship.md: `## Ship Checklist`, "Active Work Log archived to ..." |
| `validate.sh:892` (`validate.ps1:912`) | "Phase Verification" in all six phase files |
| `validate.sh:951, 956, 961, 966` (`validate.ps1:935, 937`) | ship.md: "structured `routing_actions` blocks", "Generic skip text is invalid", "Primary Domain Snapshot", "Acceptable examples:" |
| `validate.sh:1497-1698, 1947, 1958, 2042-2113` | receipt lines and legal phase order in Work Logs |
| `validate.sh:1873-1899, 2021, 2029` | Resume block sub-sections |
| `tests/guard/test_method_floor_dispositions.py:16-36` | domain floors in implement.md, test.md; three strings in the database-design skill |
| `tests/guard/test_debug_workflow_delegation.py` | debug floors in implement/test, the test.md reverse edge, four phase headings and "Change one variable at a time" in the skill |
| `tests/guard/test_tdd_workflow_delegation.py` | TDD floors in implement/test, link to the skill |
| `tests/guard/test_doc_lookup_workflow_delegation.py:17-59` | nine headings and the TODO caveat in the skill; clauses in implement/review, including "trivial-config" and "stable-API" |
| `tests/guard/test_vbc_retirement.py:43-75` | 5-Gate opening sentence; pointer in implement, test, ship |
| `tests/guard/test_ssot_heartbeat_contract.py:29-44` | ship.md heartbeat step and the `SSoT Sequence` snapshot sentence |
| `tests/guard/test_worklog_lock_blocking.py:339-353` | lock release command in ship and handoff |
| `tests/guard/test_spec_drift_linter.py:163-170` | review.md linter command, "advisory", "non-blocking" |
| `tests/guard/test_lite_review_cases.py:19-24` | red-team Lite section: "fix point", no findings cap |
| `tests/guard/test_ssot_caps_check.py:113-136` | ship.md section name in the tool message |
| `tests/ci/test_ship_guard_template.py:25-67` | runs the ship.md snapshot/write commands; "never a direct Edit" |
| `tests/ci/test_worklog_section_naming.py:96-102` | `## Known Risk` in plan and handoff |
| `tests/ci/test_shared_contracts_size_ratchet.py` | shared-contracts.md at most 7,306 characters, so almost nothing can move there |
| `tests/ci/test_skill_provenance.py:345, 528` | skill front matter, karpathy provenance |
| `.agentcortex/tests/test_lifecycle_contract.py:42-88` | "explicitly requested planning / implementation / shipping"; "Do not reprint the full task description"; "Output Compression Rule"; "Do not reprint the full test skeleton"; Burden of Proof strings |
| `.agentcortex/tests/test_lifecycle_skill_activation.py:634-745` | "Skill-Aware" and "Skill Execution Overrides" headings, skill names, shared-contracts reference |
| `.agentcortex/tests/test_skill_notes_contract.py:171-180, 261-267` | handoff protected sections, ship checklist |
| `.agentcortex/tests/test_lifecycle_token_consumption.py:180-193` | a skill of 500+ estimated tokens must stay larger than its stub (all targets do) |
| `.agentcortex/tests/test_lifecycle_token_consumption.py:319-333` | Heading-Scoped Read Notes in the **workflow** files (not the skills) |
| `.agentcortex/tests/test_lifecycle_token_consumption.py:499-504` | total below 346,000 tokens (now 345,390); ratchet down after each cut |
| `.agentcortex/metadata/trigger-registry.yaml:441` | anchor `review.md#Error Observability Compliance` |

Every SKILL.md edit also needs `trigger-compact-index.json` regenerated.

## 4. Method and limits

- Each file was read whole. Characters are counted after UTF-8 decoding, per line range, and add up to the file total. A range has one class, the dominant one.
- "S" = safe cut (duplicate, enforced, rationale, tighter wording). "T" = needs a paired trial (method or general knowledge, or a changed conditional rule).
- The other place of each DUPLICATE and the check behind each ENFORCED entry was opened. Judgements about what a strong model already knows are mine and not measured.
- Analyzer effect if everything is done: safe cuts about 59,900 of 345,390 lifecycle tokens, trial cuts about 35,500 more. The analyzer counts each file once per scenario phase, so this is a size index, not a bill.
- Earlier refusals respected: N5 (floors), N6 (`checks:`, Confidence field), M7, M9, TDD retirement, count targets for skills.
- Rule from `instruction-quality-pass.md`: a consistency fix may ship on the contradiction alone; a behaviour change needs a paired trial first.
- Not covered: `bootstrap.md` (someone else has it), `.agent/skills/*` stubs, other workflows.
