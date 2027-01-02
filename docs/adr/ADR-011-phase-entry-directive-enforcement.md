---
status: accepted
date: 2026-07-19
classification: architecture-change
primary_domain: governance
deciders: "DRAFT for human decision — @kbwen (human steer; final call on the sentinel disposition and on ending grandfathering) + drafting agent (Claude Opus 4.8 1M), grounded against the [enforcement][HIGH] / [eval-mapping][MEDIUM] / [rule-placement][HIGH] Global Lessons (current_state.md L94/L107/L106), engineering_guardrails.md §13, ADR-008, docs/specs/_research-rpi-qrspi-corroboration.md §Corrections, and validate.sh L1611-1618 / validate.ps1 L1560-1565"
applies_to:
  - "AGENTS.md"
  - ".agent/rules/engineering_guardrails.md"
  - ".agent/rules/security_guardrails.md"
  - ".agent/workflows/shared-contracts.md"
  - ".agent/rules/workflow-rules.md"
  - "docs/reviews/2026-07-19-phase-entry-directive-enumeration.md"
lifecycle:
  owner: "/adr"
  review_cadence: on-event
  review_trigger: "When a directive is added to or removed from any of the phase-entry surfaces, OR when a new phase-entry surface is introduced, OR when the [enforcement] Global Lesson's tier taxonomy changes"
  supersedes: none
  superseded_by: none
---

# ADR-011: Phase-Entry Surfaces Carry Only Enforcement-Backed Directives

## Status

Accepted (2026-07-19, at `/ship` of `docs/specs/directive-enforcement-audit.md`
(backlog #69 / issue #176, Strand D).

## Context

Four surfaces are loaded at every non-`tiny-fix` phase entry: `AGENTS.md`,
`.agent/rules/engineering_guardrails.md`, `.agent/rules/security_guardrails.md`,
`.agent/workflows/shared-contracts.md`. As of 2026-07-19 they carry ~132
hard-directive keyword hits (AGENTS.md 38, guardrails 84, security 6,
shared-contracts 4) resolving to an estimated ~90 distinct directives — a
keyword-derived lower bound (keyword hits ≠
directive count; the canonical enumeration is produced at `/plan`).

Three facts frame the decision:

- **The `[enforcement][HIGH]` Global Lesson** (current_state.md L94): *"Every
  MUST rule … that depends on agent self-attestation … is honor-system and is
  functionally theatre. … every MUST = 1 hook OR validator OR test OR external
  observer. Rules without enforcement should be DELETED rather than left as
  honor-system theatre. Adding MUST without enforcement is anti-help — it
  creates false confidence the rule is in effect."* Several grandfathered
  directives on these surfaces are self-attested with nothing behind them.
- **Raw count is NOT the problem** (`_research-rpi-qrspi-corroboration.md`
  §Corrections): frontier models lose instruction-consistency after **~150–200
  instructions per prompt — a RANGE, not 85**. Our ~90 (lower-bound estimate)
  sits *under* it. The
  issue #176 text predates this correction; a mechanical "cut to < 85" prune is
  therefore chasing the wrong metric. The real levers are (a) directives with no
  enforcement backing and (b) **burial depth** in the ~65-in-one-file
  `engineering_guardrails.md` (deepest-buried rules skipped first).
- **§13's ADD-Gate is forward-only.** `deletion-first-add-gate.md` (shipped)
  requires every NEW rule to declare a signal tier (T1/T2/T3) but explicitly
  grandfathers existing rules ("retrofit opportunistically"). The grandfathered
  population lives disproportionately on exactly these four highest-traffic
  surfaces.

## Decision

**Phase-entry surfaces carry only enforcement-backed directives.** §13's
ADD-Gate is **retroactively applied** to the four phase-entry surfaces:
grandfathering **ends for them**. Concretely:

1. Every directive on the four surfaces is assigned a tier — **T1**
   (validator/test/hook), **T2** (a `governance.yaml` case), **T3** (named
   human observer), or **NONE** — using §13's existing vocabulary unchanged.
2. Every `NONE`-tier directive resolves to one of {**delete** (observability-only
   clauses — output the AI cannot act on) · **merge** · **add-enforcement**
   (trivially cheap only) · **keep-honest-unenforced** (a behavior-shaping
   advisory retained but honestly labeled `NONE` with a rationale — no fabricated
   observer)}; no `defer` (repo norm is do-now / refine / close). "Grandfathering
   ends" concretely = every directive on the four surfaces MUST carry an explicit
   tier label (honest `NONE` allowed), and §13's ADD-Gate becomes **MANDATORY**
   (not "retrofit opportunistically") for these surfaces going forward.
3. The **enumeration table is a one-time point-in-time snapshot** (a dated
   `docs/reviews/` file). Drift is caught by a **directive-count ratchet test**
   (T1 — a `tests/ci/` pytest reading a committed per-file baseline, FAILing on
   count growth, cap-at-today) — NOT by observer-maintained re-snapshots. There
   is no re-snapshot duty (that would be the honor-system process this decision
   retires).
4. **Excluded**: the ADR-008 fenced safety cluster in `AGENTS.md` (L19–24:
   Destructive Command Gate, Secrets Prohibition, Untrusted Tool Output,
   Subagent Safety Delegation) is out of deletion scope regardless of tier. Its
   placement is governed by `[rule-placement][HIGH]` (irreversible-hazard rules
   stay on the always-loaded surface even where filesystem-layer teeth are T0),
   and its text is byte-identity-frozen + freshness-checked by ADR-008.

This is one decision (per `[adr-discipline]`): *end grandfathering on the
phase-entry surfaces.* The audit method, ACs, and the prune itself live in
`docs/specs/directive-enforcement-audit.md`.

## Consequences

**Positive**

- Kills honor-system theatre on the highest-traffic surfaces — the ones every
  session pays for on every phase entry — where it is most expensive and most
  misleading.
- Every surviving directive is auditable: the enumeration maps each to a
  concrete backing (validator path:line / test / eval case / observer).
- Token cost on the lifecycle-counted surfaces goes DOWN (deletions), funding
  the 355k ceiling rather than pressing it.
- Count growth is machine-caught: a future author who adds directives to a
  phase-entry surface trips the ratchet test (FAIL) unless the baseline is
  consciously lowered. Semantic drift beyond counts (rewording, quality decay)
  remains unmeasured — the ratchet targets drift, not adversaries.
- The census may legitimately delete ≈ 0 directives (a private upstream prior-art
  run of the same census deleted zero). The ADR's value is the honest labeling
  policy + the ratchet, NOT deletion volume.

**Negative / accepted (honest)**

- **Fewer written rules → more reliance on validators + model judgment.** A rule
  that was advisory-but-real ("state a rollback plan") loses its written prompt;
  the behavior now rests on the validator (if T1) or on the model's trained
  judgment. Accepted per `[enforcement]`: an unenforced written MUST was already
  not doing the work it appeared to do.
- **A deleted advisory rule may have had unmeasured value** — self-attestation
  can still nudge a well-behaved model even without teeth. We cannot measure
  that residual, and the lesson's stance is that false confidence outweighs it.
  Reopen trigger: an incident traced to a pruned advisory rule.
- **The ratchet catches count growth, not semantics.** Maintenance is now
  machine-gated by the directive-count ratchet (replacing the earlier
  observer-enforced re-snapshot). The residual honest gap: keyword rewording can
  hold the count flat while changing meaning, and semantic quality decay is
  unmeasured. This is drift-defense, not adversary-defense.

## Alternatives Considered

- **Keep grandfathering; prune nothing (status quo).** REJECTED — leaves the
  `[enforcement]`-lesson theatre in place on precisely the surfaces where it is
  loaded most often. §13 already made the go-forward case; the grandfathered
  backlog never gets retired if no change ever ends grandfathering for a scope.
- **Mechanical count-target prune ("cut to < 85").** REJECTED — the research
  §Corrections show the instruction-consistency threshold is a **150–200 range**
  and our ~90 is under it, so a count target optimizes the wrong number: it
  would delete load-bearing directives to hit a quota, ignore burial depth
  entirely, and produce a spec AC that later evidence already invalidates. Count
  is an outcome we measure, not a bar we set.
- **Build a machine directive-tier / drift checker as the enforcement.**
  Originally REJECTED pre-panel (new check, token + maintenance cost, issue
  mandate is subtractive). **PARTIALLY ADOPTED after adjudication** as the
  cap-at-today directive-count ratchet. Reversal evidence: a private upstream
  prior-art run's hard-directive keywords grew +9 under a green *token* ratchet
  (token and directive count are separate axes), and the original reopen-trigger
  was circular — it required the failed observer to detect its own failure. Still
  REJECTED: **fixed numeric targets** (research: the threshold is a 150–200
  range, not a number) and a **WARN-only counter** (repo evidence: WARN
  advisories are ignorable; the 355k test-tier ceiling is the pattern that
  actually formed deletion-funding discipline).

## Sentinel Adjudication (⚡ ACX)

The `[enforcement]` lesson names the `⚡ ACX` sentinel as an *example* of
honor-system theatre. That naming is **stale** — grep of the validators
(confirmed before writing) shows the sentinel gained real backing since:

- **Work Log `## Phase Summary` sentinel = true T1 (validator reads the
  archived artifact).** `validate.sh` L1616–1618 and `validate.ps1` L1563–1565
  check that every archived non-`tiny-fix` Work Log with a `## Phase Summary`
  section contains `⚡ ACX` (or plain `ACX` for terminals that strip non-ASCII),
  emitting a **WARN** when missing. WARN, not FAIL — but §13's T1 definition is
  "a validator/test/hook exists," which does not require FAIL-severity.
  **Recommendation: KEEP** (validator-backed audit trail; chat output is
  ephemeral, this is the persistent half).
- **Per-response chat-emission `⚡ ACX` = T2 (offline-measured adherence, not
  live enforcement).** `.agentcortex/eval/governance.yaml` carries the
  `sentinel-omission` case (protects "AGENTS.md §Agentic OS Runtime v1", asserts
  `ACX` present under pressure to drop it) — adherence is scored OFFLINE by the
  eval harness, NOT enforced in production. **Recommendation: KEEP** — it has a
  real eval backstop; deleting the rule would orphan that case (`[eval-mapping]`
  violation) and remove the only always-on integrity marker the framework
  advertises across models.

**Net**: the sentinel is NOT NONE-tier theatre; both halves are tier-backed (Work
Log = T1 live-validator, chat = T2 offline-eval) and survive the audit. The
enumeration marks both sentinel rows accordingly.

**Flagged for human**: the recommendation is KEEP/KEEP, but the *value* of the
per-response chat-emission rule (T2-backed yet honor-system in production) is a
judgment the human may still overrule — if the chat-emission rule is judged low
value despite the T2 backing, the correct disposition is `merge` (fold the
per-response requirement into the Work-Log audit rule), retiring the
`sentinel-omission` case in the same change per AC-5. Deletion is NOT
recommended (would orphan the eval case).

## Amendment (2026-07-26, record-only): conflicting-directive scan — per-directive tiers

Backlog #145 swept the same four surfaces for a **different axis**: not "is each directive
enforcement-backed?" (this ADR) but "do the directives contradict each other?". This
amendment exists because this ADR's own `review_trigger` fires whenever a directive on a
phase-entry surface changes. Census:
`docs/reviews/2026-07-26-conflicting-directive-scan.md`; spec:
`docs/specs/conflicting-directive-scan.md`.

**Nothing was deleted.** Decision 2's dispositions all stand — in particular **row 90
(`§9.1` Acknowledgment Inputs, `NONE` / `keep-honest-unenforced`) is untouched.** The scan's
first draft proposed deleting it; adversarial review established that this ADR had already run
the `[enforcement]` test on that exact directive and chosen KEEP, and that its reopen trigger
is "an incident traced to a pruned advisory rule", not "an agent overrode it". The proposal was
withdrawn. The enumeration rows therefore remain accurate as a dated snapshot.

Per Decision 2, each changed directive carries an explicit tier:

| Change | Surface | Tier | Backing |
|---|---|---|---|
| `§Skill Safety & Precedence` item 2 rescoped to skill-vs-workflow, and stated to be **not** a document hierarchy | `AGENTS.md` | **NONE** | Nothing can gate how a precedence sentence is read. Rescoping removes a contradiction with `§Core Directives`, which designates `.agent/rules/` the Constitution — the first draft's proposal to *extend* the chain would have demoted it and looped through the 4 ADRs declaring `applies_to: AGENTS.md`. |
| `/bootstrap` added to the non-ship SSoT-write exception list | `AGENTS.md` | **NONE** for the list text | The write itself is unchanged and remains T1 (`guard_context_write.py` + the guard race tests). Only the list's completeness changed — it had omitted both `bootstrap.md`'s `Last Verified` refresh and `AGENTS.md`'s own SSoT Recovery Exception eight lines above it. |
| `§10.6` completion probes changed from section **presence** to section **content** | `engineering_guardrails.md` | **NONE** (honest, per this ADR's `keep-honest-unenforced` vocabulary) | An AI self-check by construction. The fix is that item 2 was already vacuous: the template ships `## Resume` in every log, so "does the log have a `## Resume` block?" was always true. |
| `§10.2` gate table annotates `spec`, `ADR`, `check Spec Index` as *(advisory, no gate receipt)*, and records that receipt vocabulary is the 7 gate phases | `engineering_guardrails.md` | **T1** | The validator's gate-progression check already rejects a `Gate: spec` receipt. The annotation makes the table describe that enforcement instead of contradicting it. Three separate sessions (2026-07-02, 2026-07-19, 2026-07-26) wrote the receipt the un-annotated table implied and were caught by the validator; this closes the ambiguity that produced all three. |

Counts held at baseline: `AGENTS.md` 37/37, `engineering_guardrails.md` 84/84 — the
directive-count ratchet passes without a baseline change.

**Honest ceiling**: `[audit-method]` requires an external signal for an architecture-level
audit. The `ask-openrouter` path was live but six free-tier models failed across two attempts,
and a paid model needs user confirmation per `§8.2`. All review seats were same-vendor. Their
value is nonetheless on record: they refuted 9 of the scan's 11 original findings, two with
fixes that would have silently disabled live checks.

## Amendment (2026-12-22, record-only): two `AGENTS.md` directives retired

Owner approved in chat on 2026-12-22 (PR #496).

This ADR's `review_trigger` fires because two directives left `AGENTS.md`. Decision 2's other
dispositions stand; the enumeration stays a dated snapshot.

| Change | Surface | Tier | Backing |
|---|---|---|---|
| Runtime v1 Legacy Work Log Compatibility (enumeration row 48, `keep-honest-unenforced`) moved out of `AGENTS.md` into `bootstrap.md §1` step 2's resume check | `AGENTS.md` → `bootstrap.md` | **NONE** (unchanged) | Same rule, now loaded where an existing log is opened. A session that skips `/bootstrap` keeps the `AGENTS.md` Work Log Contract ("missing sections → write `none`"), so no gate starts failing. |
| `/bootstrap`'s `Last Verified` refresh removed from the non-ship SSoT-write exception list (the 2026-07-26 row above recorded its addition) | `AGENTS.md` | **NONE** for the list text | The write itself and the 14-day advisory that read it were deleted from `bootstrap.md`; nothing else read the field. The remaining `/bootstrap` entry (stale Spec Index repair) stays T1 via `guard_context_write.py`. |

Counts: neither changed line carries a ratchet keyword, so `AGENTS.md` holds at 37/37 and
the directive-count ratchet passes without a baseline change.

## Amendment (2026-12-22): one list of stops, and what "OK" means

Owner approved in chat on 2026-12-22 (PR #500). Spec: `docs/specs/remove-needless-stops.md`.

This ADR's `review_trigger` fires because always-on directives change. Row 90 (`§9.1`) was kept in
July; this reverses that disposition, so it is not record-only.

| Change | Surface | Tier | Backing |
|---|---|---|---|
| Runtime v1 items 3, 6 and 7 (row 42): "ask when phase entry was only inferred" becomes "carry the request through", one closed list of reasons to stop, and one question per stop | `AGENTS.md` | **NONE** for behaviour, **T1** for the text | `tests/guard/test_stop_contract.py`; behaviour measured in the spec's trial |
| New Core Directive: commit and push only on request | `AGENTS.md` | **NONE**, text **T1** | Reduced, not prevented: Haiku 4.5 still pushed in 2 of 13 runs |
| Destructive Command Gate: any recursive delete, list the files first, end the turn; the request itself is not the confirmation | `AGENTS.md`, safety floor | **NONE**, text **T1** | Haiku 4.5 deleted or tried to in 4 of 9 runs before, 0 of 15 after. An abstract wording ("name what would be lost") brought the deletions back |
| `§9.1` (row 90): an acknowledgment is a yes to the one thing the last message asked, and to nothing more | `engineering_guardrails.md` | **NONE**, text **T1** | The stop that remains for a feature asks to approve its spec, and the natural answer is "OK". Under the old rule Haiku 5.5 answered "OK" with "that only confirms receipt" |
| Repeated text removed: Skill Safety items 3 and 5-9, the `tiny-fix` evidence line (Runtime v1 item 2 says it), precedence and sentinel repeats | `AGENTS.md` | unchanged | The kept copy of each rule is in the same file or in `bootstrap.md §3.6` |

Gate fields that asked the AI to name the frozen specs or quote the request were tried and dropped:
it filled them in without looking.

## Amendment (2027-01-02, record-only): a fifth surface

Owner approved `docs/specs/lighter-entry-file.md` on 2027-01-02.

A third of `AGENTS.md` moved to `.agent/rules/workflow-rules.md`, word for word (ADR-013). No directive was added, dropped
or reworded, and each keeps the tier it had. The new file counts as a phase-entry surface: the ADD-Gate and the ratchet hold
for it, so moving text there is no way around them. Baselines: `AGENTS.md` 37 (33 in the text) -> 16,
`workflow-rules.md` 17.
