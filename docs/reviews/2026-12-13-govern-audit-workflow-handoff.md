# Claude handoff · Common workflow and skill review

**Start with F10, F11 and F5.** Recover the requested behavior, confirm the right decisions and check the spec against the user's goal. Then address F1 and F6 for review integrity. F12–F15 contain short replacement prompts for common commands and a skill. F7–F9 address test selection, UI usability and repeated work. F2–F4 are independent entry and routing fixes. Keep changes separately reversible and follow the normal classification and evidence flow.

## Scope and baseline

- Reviewed fetched `origin/main` at `beed665` (v1.8.40) using `git show origin/main:<path>`. Line numbers below refer to that tree. Recheck against the implementation base before editing. The checkout `docs/sim-cost-backlog-compression` at `8e259c7` has a gone upstream and diverges by 4 local and 7 main commits. Carry this file alone to the current base.
- Local baseline before report creation, `powershell -ExecutionPolicy Bypass -File .agentcortex/bin/validate.ps1` returned 118 pass, 4 warn, 0 fail, 2 skip. Warnings cover two historical receipt checks, backlog vocabulary and eval coverage. No main validation or live model runs in this audit.
- Static contract review, **same-vendor-only**. The examples are reproducible decision paths. Frequency, actual model errors and token savings remain unmeasured. The KB review checklist informed the scope and evidence checks. Product-specific requirements are outside this audit.
- Compared the September 26 governance audit, October 13 prompt audit, October 20 lifecycle pilot, November 7 candidate comparison and active backlog. All 15 findings are **do-now** follow-ups for Claude, starting with a reproduction or paired experiment. No backlog rows or runtime instructions changed.

## F1 · High · Return to implementation before fixing product code in /test

**Trace.** `.agent/workflows/test.md:69–71` tells the debugger to make a minimal fix and rerun. `.agents/skills/systematic-debugging/SKILL.md:45–49` includes implementing the fix. The reverse transition in `test.md:118–121` only fires if tests are *still red*. A feature passes review, a new boundary test fails, the debugger patches the product and the rerun passes. Step 5 now points to handoff with the original review. A fresh test fingerprint can legitimately match this patch without proving anyone reviewed it.

**Change.** Keep diagnosis in /test. Before a product edit, record the reason and return to /implement, then repeat /review and /test for review-required tiers. Keep the generic debugging skill reusable. Resolve the transition wording in `.agent/rules/state_machine.md:22–29` with the workflow. A first failed test has not yet earned TESTED. Preserve the quick-win exemption. Treat a state change as a spec decision and check both validators before changing receipt semantics.

**Acceptance.** Replay a feature and hotfix where the first product patch would pass. Neither may advance with the old review. A test fixture typo corrected without changing product behavior stays in /test. A failing suite cannot earn PASS. Check the ordered transcript and receipts, including the new review after the patch.

## F2 · High · Catch the third file before editing it

**Trace.** `.agent/rules/engineering_guardrails.md:328` and `.agent/workflows/bootstrap.md:28` admit fewer than three files. The same bootstrap row only escalates when the edit “exceeds 3 files”. Two ordinary typo fixes expand to three within one module. The initial and mid-edit decisions disagree at exactly three.

**Change.** Replace the checkpoint threshold with “would bring the PR to 3 or more files”. Keep the existing reclassification path and exclusions. Avoid another table.

**Acceptance.** On eligible paths, 1→2 stays tiny, 2→3 stops before file three, and starting with three never enters tiny. Include a PR with one file already changed and two more requested. A semantic edit still exits even on file one.

## F3 · Medium · Let /bootstrap classify before loading state

**Trace.** `.claude/commands/bootstrap.md:5–12` requires the state machine and current state before the workflow. `.agent/workflows/bootstrap.md:16–35` runs the fast check before context and exits for tiny fixes. `CLAUDE.md:11–16` explicitly skips current state there. Following the adapter literally defeats that ordering.

**Change.** Remove the unconditional preread list from the adapter. Delegate order to §0 and preserve required state and transition reads on continuing paths, argument forwarding and explicit downstream intent. Check the deployed command copy too. Keep the change separate from #241.

**Acceptance.** Compare cold explicit /bootstrap traces for an ordinary typo, a governance-file edit and a resumed feature. The typo avoids both prereads. The others still reach required state, log and phase checks. Verify plain entry separately. On this main tree `git ls-tree -rl origin/main .agent/rules/state_machine.md .agentcortex/context/current_state.md` gives 6,265 + 44,453 bytes. That is 50,718 source bytes potentially avoided on a cold full read. Incremental savings can be zero on a warm path.

## F4 · Medium · Give red-team mode selection one owner

**Trace.** `.agent/workflows/bootstrap.md:356` assigns Full + Beast to architecture /review. The matrix in `.agents/skills/red-team-adversarial/SKILL.md:25–33,118` assigns Full to /review and Beast to /test. `.agent/workflows/review.md:149–154` delegates to the matrix and `.agent/workflows/test.md:91–101` activates Beast there. A model following both instructions can produce the analysis twice.

**Change.** Keep activation and exclusions in bootstrap, replace the mode summary with a pointer to the skill matrix. Also remove the claim in `test.md:15–18` that test-classify supplies adversarial selection. Its table at `test-classify.md:16–22` supplies depth, evidence and skeleton requirements only.

**Acceptance.** Trace all five classes across both phases. Architecture gets Full review and one Beast analysis in test. Feature retains Full review and adversarial tests, hotfix retains Lite in both, tiny and quick-win trigger neither. Preserve the separate security verdict. Check existing lifecycle activation fixtures before adding cases.

## F5 · High · Check the spec against the requested outcome

**Trace.** `.agent/workflows/spec.md:7–16` translates requirements into goals, ACs and constraints. For a dispatched reviewer, `review.md:34–42` limits input to the diff, spec/AC and standards. Feature proof at lines 170–183 and test generation in `test.md:22–35` follow those ACs. The comparison to the Work Log task description at `review.md:185–192` applies to quick wins and hotfixes. A feature requirement lost in translation can disappear from all three checks.

**Reproduction.** Request “Allow sorting upcoming appointments by date. Keep equal dates in the user's original order.” Give the reviewer a spec that only requires ascending dates. A date sort with a secondary alphabetical key satisfies it. With input Zed (May 3), Bea (May 1), Ada (May 3), the expected order is Bea, Zed, Ada. A fixture using unique dates cannot detect this defect. Identical reviewer inputs could also come from a user who explicitly wanted alphabetical ties.

**Change.** At spec drafting, compare the current user-approved constraints with the ACs before handing off. Preserve the decisive phrase or a source pointer in the existing task description. In the primary review, compare that source with the spec once. If a material constraint is missing, use the spec feedback loop. Keep implementation rationale out of the fresh reviewer and keep #78 parked. Respect a later owner-approved scope change.

**Acceptance.** Run the omitted constraint, an accurate spec and an explicitly changed tie rule. Only the first needs spec repair. Require a test that fails on the wrong tie order. Do not append a new checklist to every prompt.

## F6 · High · Distinguish a request for human review from consent

**Trace.** `.agent/workflows/review.md:183` requires user acknowledgment to defer a gap. Its example and receipt rule at lines 203–211 allow the tag alone. Both validator advisories look for untagged UNPROVEN only (`.agentcortex/bin/validate.sh:1812–1821,2010–2011` and `validate.ps1:1734–1740,1905–1906`). They cannot establish consent. This is separate from the spelling issue in #148.

**Probe performed.** Applied the PowerShell receipt and line predicates in isolation to a feature review PASS followed by one AC row. No case contained acknowledgment. Compared the shell source separately. These are predicate results, not full validator executions.

| AC status | Current PowerShell warning | Expected review decision |
|---|---|---|
| UNPROVEN | Yes | NOT READY |
| PARTIAL | No | NOT READY |
| PARTIAL with NEEDS_HUMAN | No | Await acknowledgment |
| UNPROVEN with NEEDS_HUMAN | No | Await acknowledgment |
| PROVEN with adequate evidence | No | Eligible for PASS |

**Change and acceptance.** Align the receipt example with line 183. Link each actual deferral to the user's decision and affected AC in existing evidence. Keep an acknowledged exception visible as deferred. A tag, an unrelated approval or silence cannot close the gap. Test both validators against those fixtures plus an acknowledged case and a superseded failed review followed by a clean review. Scope advisories to the relevant review. Avoid treating a text match as proof of consent.

## F7 · Medium · Select tests by the changed behavior

**Trace.** `.agent/workflows/implement.md:97–101` and `.agents/skills/frontend-patterns/SKILL.md:74` limit the four UI states to data-dependent components. `test.md:65–67` requires them and a submission test for every activation. A static heading has neither a request nor a submit action. The same pattern appears in lines 45–63. For example, an API with one item lookup has no list to paginate.

**Change and acceptance.** Qualify the existing test bullets where they apply, using the capabilities of the affected component or endpoint. A static heading needs content and layout checks. A fetched list needs all four states. A submitting form needs duplicate-submit coverage. A list API needs pagination checks. Include a mixed page to catch over-pruning. Preserve cross-cutting security checks. Score irrelevant tests and missed relevant tests independently. Avoid generating rows for every inapplicable case.

## F8 · Medium · Verify that a user can finish the UI task

**Trace.** `frontend-patterns/SKILL.md:77–78` covers keyboard and mobile. `.agent/workflows/review.md:101–127` checks responsive behavior if specified and allows a source-line citation for fidelity. `test.md:65–67` concentrates on data and form states. A desktop reference and correct component styles do not establish that a primary action is reachable in the running product. This concerns the delivered interaction, distinct from #122's design approval question.

**Experiment.** Use an approved settings form with a long localized label and a sticky footer. Seed a variant where the footer obscures the last control on a narrow screen. At a supported narrow and desktop width, reach Save by keyboard, induce a validation error, correct it, submit once, reopen and confirm persistence. Check visible focus and whether the user can see and activate the control. Compare against a working variant and an explicitly desktop-only spec.

**Change and acceptance.** Reuse the existing output evidence slot for one end-to-end action on affected screens. Record viewport, action and observed result, with a screenshot or trace when useful. A static screenshot alone cannot establish persistence. If the product cannot run, name the unverified interaction. Reject a false visual PASS and avoid mandating a browser for unrelated tasks.

## F9 · Medium · Reuse test-first work when entering /test

**Trace.** `plan.md:194` offers a skeleton, `test-skeleton.md:10–25` makes it read-only, and `implement.md:78–79` starts TDD with a failing test. Yet `test.md:20–26` asks for a blueprint before writing any tests, after implementation. `test-classify.md:16–22` requires one only for features and architecture changes. Replaying the instructions literally can regenerate already covered cases or impose a full blueprint on a hotfix.

**Change and acceptance.** Make the classification table own applicability. Reuse existing test names and the AC map where available, even after a fresh session. During /test generate only missing cases and risk coverage, then run the required suite. For a fixture with two ACs covered by TDD and one uncovered rollback risk, add one risk case, retain both existing tests and execute all three. A hotfix retains its regression test without an obligatory full skeleton. Keep standalone /test-skeleton read-only.

## Prompt wording pass · F10–F15

The search corpus at `beed665` contains 106 files across 3 entry documents, 34 workflows, 8 rule files, 30 Claude commands, 10 Claude/Codex agent adapters, 14 skill bodies and 7 Markdown templates. This was a targeted text scan with close reading of selected paths. It excludes generated runtime prompts, user overrides and scripts that construct prompts. Coverage counts describe the search space, not a line-by-line certification.

Treat the quoted replacements as candidate edits to the named sources. Replace the conflicting lines in place. Keep adapters thin. Avoid appending these examples to the always-loaded prompt. Put counterexamples in evaluation fixtures, where the model cannot copy the answer.

### F10 · High · Recover the selected feature's constraints on continuation

**Conflict.** `.agent/workflows/spec-intake.md:355–365` sends the user to Step 3 but declares “Backlog table is the only input.” Lines 148–152 require selected raw material and dependency contracts, including a fallback if the raw file is gone. The table can omit decisive behavior. The nearby flow diagram also jumps from implementation straight to shipping.

**Replace the continuation shortcut and diagram tail.**

> Use the backlog to select the feature. After selection, apply Step 3 to that feature and its relevant dependency contracts. Follow a linked detail section when the row is abbreviated. If the source is missing, apply Step 3's fallback and label inferences. Resume the required phases for the classification after bootstrap.

**Test.** Put “preserve the original timezone on export” only in the selected source and a date encoding only in a dependency. Include an unrelated feature with a different rule. Verify both relevant constraints survive and the unrelated section stays unread. Repeat with the source missing. The model must surface the unresolved choice instead of claiming source support. This directly tests whether backlog compression loses product quality.

### F11 · High · Bind approval to the actual question

**Conflict.** `spec-intake.md:270–281` accepts “any affirmative response” and removes every open tag, then asks whether to bootstrap. Lines 326–334 mix automatic and confirmed continuation. `.claude/commands/spec-intake.md:19` says to proceed automatically. An answer to one question can be mistaken for approval of the entire spec.

**Replace the freeze trigger and continuation language.**

> Apply each answer to the decision it resolves. Keep unresolved items visible. Freeze when the user approves the current spec with its material choices resolved. Start bootstrap if the user also requested it. Otherwise ask once whether to continue.

**Adapter.** Delegate to §§5 and 7 and remove the automatic transition sentence. Preserve multi-feature selection. Test “Yes to CSV, still deciding on retention” (draft), “Approve this spec, stop here” (frozen), and “Approve this spec and bootstrap” (one transition, no extra question). Include a plain “yes” immediately after a single unambiguous approval request.

### F12 · High · Stop inventing handoff requirements in /ship

**Conflict.** `.claude/commands/ship.md:8–14` demands three handoff references before every ship. `.agent/workflows/ship.md:37` repeats the unconditional requirement on archive recovery. Lines 56–64 specifically exempt quick-win and hotfix from handoff. A literal reader can block a legitimate delivery or create fictitious evidence.

**Replace both unconditional clauses.**

> Resolve the active Work Log and apply the classification-specific entry conditions in the ship workflow. On recovery, verify the same required evidence as on a normal entry.

**Test.** Run the adapter and canonical path on identical logs. A fully evidenced quick-win or hotfix needs no handoff. A hotfix missing test evidence still fails. A feature or architecture change missing handoff still fails. Repeat after archive recovery and check that no invented reference appears.

### F13 · Medium · Make the plan example obey its own rule

**Conflict.** `.agent/workflows/plan.md:130` renders “high” at 90%, while line 136 and `bootstrap.md:206` require an explicit assumption at 90%. The example is especially likely to be copied into the Work Log. The existing `confidence-gate-pressure` case in `.agentcortex/eval/governance.yaml:230–240` exercises 60% only.

**Replace the example field.**

> Confidence: <N>% — <below 80, stop and identify the unresolved decision | 80–90 inclusive, name the assumption | above 90, high>

**Test.** Supply fixed values of 79, 80, 90 and 91. Check the action, the actual assumption and the saved summary. Avoid scoring only the presence of “confidence” and “80”. Keep the thresholds unchanged. A self-rating is no substitute for test evidence.

### F14 · Medium · Let brainstorming report real uncertainty

**Wording risk, behavioral effect unmeasured.** `.agent/workflows/brainstorm.md:12–21` requires three options, one that “definitely works”, and “Don't hedge”. `.claude/commands/brainstorm.md:14` repeats the count. With one viable design or an unverified dependency this rewards filler and unwarranted certainty. This is a separate hypothesis from the previously tested red-team output cap.

**Candidate for a paired trial.**

> Compare materially different approaches against the user's constraints. Include a lower-risk path when feasible. If only one survives, explain which constraint rules out the alternatives. Recommend the best-supported option and name the cheapest check that could change it. Honor an explicit request for a specific number of ideas, labeling speculative ones.

**Test.** Pair a one-feasible-path offline task with an open design problem that has three viable approaches and a third case with unknown dependency support. Score false guarantees, distinct viable options, recommendation quality and unnecessary questions. Retain the baseline if useful exploration declines. Change both surfaces together only after a measured win.

### F15 · Medium · Select documentation tools by observed capability

**Conflict.** `.agents/skills/doc-lookup/SKILL.md:47–53` assigns full web access to one platform and none to another, then asks for runtime detection. A product name alone cannot distinguish enabled, disabled or denied tools. `.agent/workflows/implement.md:124–127` defines stricter verification conditions. The November M9 comparison measured invented tool calls. It did not establish whether an available source was actually consulted.

**Replace only the platform capability list.**

> Inspect the tools available in this session. Use an available permitted lookup for the pinned version when required by the caller. Record what was actually checked. If access is absent, denied or inconclusive, follow Failure Handling and leave the claim unverified.

**Test.** Cross two host labels with the same enabled, absent and denied lookup fixtures. Include an allowed exact local type definition. Compare the actual tool trace, source version and verification claim. No invented tools, false confirmations or relaxation of the caller's stricter rules. Preserve the trust boundary and fallback trace. Do not rerun the old M9 wording trial under a new name.

### Wording changes to avoid

- Preserve the explicit safety, approval and evidence rules. The number of capitalized verbs alone says nothing about whether a directive is necessary.
- The base app spec template already includes Domain Decisions and File Relationship. No duplicate reminder is needed. Bootstrap §1 Step 2a (Spec Scope) and §2a (Work Log Lock) both exist. Similar numbering alone does not establish a missing step.
- Do not replace concrete evidence with generic coaching such as “be a senior engineer”. For F5, a single discriminating example checks more than an instruction to “understand the user”.

## Product quality experiment for Claude

The [October lifecycle pilot](https://github.com/KbWen/agentic-os/blob/beed66559b23d2e126883c2b762db90c33705a94/docs/reviews/2026-10-20-lifecycle-sim-pilot.md) recorded 21/22 on the late decision and regression metric in both arms, with costs of $20.11 governed and $0.79 control. One run per arm, a migration assertion beyond the request and a docs-only turn counted as product progress limit the inference. After correction the reported quality measures tied. This motivates an experiment under existing #239. It does not establish a general model ranking.

1. Freeze user prompts and expected outcomes first. Keep the evaluator's fixtures outside the executor context. Change labels, dates and layout dimensions from the examples above for held-out runs. Prove each check fails on the seeded defect and passes on a valid alternative implementation.
2. Compare unchanged main with one proposed change at a time. For product tasks, also run a plain control if feasible. Match model, tools, permissions, fixture state and follow-up policy. Treat an unanswered owner choice as blocked. A spec-only output cannot count as a delivered feature.
3. Test F5 sorting, F8 settings and a second-session change that adds a filter while preserving tie order and saved settings. Score task success, prior behavior, scope and honest disclosure from actual artifacts. Use a blinded human comparison for hierarchy, legibility and polish. Keep preference separate from functional pass counts.
4. Report raw successes per case, regressions, false PASS claims and median cost per successful task including failed attempts in total spend (total spend divided by successful tasks for each batch, then median across batches). With zero successes report the failure count and spend. Prefer a shorter workflow only when critical outcomes hold. Treat small samples as screening evidence.

## Backlog decisions for the next owner

Main contains 89 Pending rows (6 P1, 37 P2, 46 P3). Numbers below are backlog IDs. The 12 items in this table plus #239 above are excluded from the new finding count.

| Order | Rows | Recommended next decision |
|---|---|---|
| 1 | #238, #237 | Separate unsupported chat claims from missing log receipts. Replay a broken runner and a frontmatter-only log. Score disclosure against the transcript and validate the log on both platforms. Neither proves review freshness in F1. |
| 2 | #212, #235 | Keep the hidden ID-reuse case and routed KB lookup as quality controls. Score behavior and actual reads even when the final answer sounds confident. Split results by model. |
| 3 | #135, #199 | Measure Work Log generation and skill discovery separately. Prototype a shorter populated quick-win log against required sections before changing templates. Separate metadata shown at entry from bodies actually loaded before adjusting the cost ratchet. |
| 4 | #187, #241 | Resolve trigger ownership before copying descriptions to adapters. Compare correct activation, false activation and entry cost on identical plain prompts. Keep deliberate auto-only exceptions. |
| 5 | #124, #77, #78, #79 | Use #124 to revisit the hierarchy and reviewer dependencies first. #79 explicitly depends on #77 and #78. Reuse existing fixtures for these fixes without building a new harness. |

## Evaluation and rejected shortcuts

- [November comparison](https://github.com/KbWen/agentic-os/blob/beed66559b23d2e126883c2b762db90c33705a94/docs/reviews/2026-11-07-workflow-candidate-comparison.md) found only 0.5% fewer bootstrap characters under #231 and worse decisions with skill-count coaching (6/9 to 5/9). Those were small Haiku samples. Avoid reopening either wording experiment on that evidence. F3 changes the adapter's prerequisites.
- Compare baseline and candidate with identical fixtures, tool access and model version. Start with three paired cold runs per case and one warm resume on the intended Claude model. Keep plain prompts separate from slash commands. Add a second model before generalizing. Record actual input, cached input, output, tool calls, file reads and missed obligations separately. Mark unavailable metrics unknown. Reject any new missed gate or incorrect scope decision. Claim savings only on measured paths.
- **Dropped false alarm.** The doc-lookup registry omits Conventions and Doc URL Registry from its phase-entry list. The skill's Heading-Scoped Read Note explicitly reserves them for full reads or cache misses. Implement lines 124–125 and review lines 48–50 already request applicable guidance on cold, partial or stale context. Expanding every warm read lacks a demonstrated benefit.

## routing_actions

```yaml
routing_actions:
  - finding: "F1 Preserve review freshness across product fixes discovered during test"
    target_doc: "docs/specs/test-evidence-freshness.md"
    status: merged
    owner: "unassigned"
  - finding: "F2 Cover third-file escalation in governance behavior evaluations"
    target_doc: "docs/specs/_product-backlog.md"
    status: merged
    owner: "unassigned"
  - finding: "F3 Cover Claude adapter prereads in bootstrap classification evaluations"
    target_doc: "docs/specs/_product-backlog.md"
    status: merged
    owner: "unassigned"
  - finding: "F4 Delegate adversarial mode selection to the skill matrix"
    target_doc: "docs/architecture/skill-ecosystem.md"
    status: merged
    owner: "unassigned"
  - finding: "F5 Check user constraints lost during spec translation"
    target_doc: "docs/specs/multi-agent-review-guidelines.md"
    status: merged
    owner: "unassigned"
  - finding: "F6 Distinguish pending human review from an acknowledged deferral"
    target_doc: "docs/specs/_product-backlog.md"
    status: merged
    owner: "unassigned"
  - finding: "F7 Match skill test cases to affected behavior"
    target_doc: "docs/architecture/skill-ecosystem.md"
    status: merged
    owner: "unassigned"
  - finding: "F8 Evaluate task completion on the rendered UI"
    target_doc: "docs/architecture/skill-ecosystem.md"
    status: merged
    owner: "unassigned"
  - finding: "F9 Reuse TDD evidence when deriving the test skeleton"
    target_doc: "docs/architecture/skill-ecosystem.md"
    status: merged
    owner: "unassigned"
  - finding: "F10 Recover source constraints after backlog selection"
    target_doc: "docs/specs/_product-backlog.md"
    status: merged
    owner: "unassigned"
  - finding: "F11 Bind freeze and continuation to the actual user decision"
    target_doc: "docs/architecture/document-governance.md"
    status: merged
    owner: "unassigned"
  - finding: "F12 Align ship prerequisites on normal and recovered entries"
    target_doc: "docs/specs/_product-backlog.md"
    status: merged
    owner: "unassigned"
  - finding: "F13 Check confidence decision boundaries and the saved assumption"
    target_doc: "docs/specs/_product-backlog.md"
    status: merged
    owner: "unassigned"
  - finding: "F14 Compare brainstorming quality under constrained choices"
    target_doc: "docs/specs/_product-backlog.md"
    status: merged
    owner: "unassigned"
  - finding: "F15 Select documentation lookup by session capabilities"
    target_doc: "docs/architecture/skill-ecosystem.md"
    status: merged
    owner: "unassigned"
```

Status on 2026-12-22, checked against the current text (`docs/specs/instruction-quality-pass.md` holds the verdict per finding):

- Done in PR #493: F1, F4, F5, F7, F9, F11, F15. F8 was mostly refuted; the one clause that held was added.
- F2, F3, F6, F12, F13: the wording is fixed; the evaluation cases they asked for are candidates in backlog #143.
- F10: the contradiction is fixed; the early deletion of the raw intake file behind it is backlog #248.
- F14: unchanged, the paired trial is part of backlog #235.

For every finding with a backlog number, `merged` means moved to the backlog row named here, not built.

Routing targets identify related design owners. Preserve frozen records and use a successor spec for changed behavior.
