# Repo Gotchas

> **What this is**: traps specific to THIS repository that cost a real session at least once.
> Each entry is a mechanical failure you cannot infer by reading the surrounding code.
>
> **What this is not**: rules. There is no directive here and nothing to obey — it is a
> lookup table. Generic AI-assisted-development failure modes live in
> `.agent/rules/ai-development-pitfalls.md`; recurring *behavioural* lessons live in
> `.agentcortex/context/current_state.md` `## Global Lessons`. Do not duplicate either here.
>
> **When to read**: before editing validators, README, deploy tooling, governance surfaces,
> or before cutting a release. Conditional read — skip it for ordinary code work.
>
> **Not installed into other projects** (since v1.15.0, backlog #192): it names files, pull requests
> and release steps that only this repository has.

---

## 1. README content is pinned in two independent layers

Editing or relocating `README.md` can break checks that never mention README in their name.

- `validate.sh` / `validate.ps1` carry an encoding canary that matches **literal phrases**
  from the README (`validate.sh` ~L891-895).
- `tests/ci/test_deploy_tiering.py` and `tests/ci/test_pre_commit_hook.py` assert README
  content (fork guidance, pre-commit hook instructions). These are CI-only.

Before restructuring README, grep both `tests/ci/` and `.agentcortex/bin/validate.*` for the
phrases you are about to move.

## 2. A new validator check has three wiring points, not one

Adding a check to `validate.sh` / `validate.ps1` fails in three separate places if wired
naively (ADR-006):

1. The check has to be a **Python tool invoked through `run_python_check` /
   `Invoke-PythonCheck`**. A new native `record_result` / `Add-Result` site trips the ADR-006
   native-count ratchet.
2. The shipped tool needs **both** whitelist spots in `.agentcortex/bin/deploy.sh`
   (`check_ssot_caps` appears twice — match that shape).
3. It also needs a row in `tests/ci/fixtures/deploy_manifest_golden.txt`, or
   `test_deploy_tiering` fails.

`check_ssot_caps.py` is the working template — copy its wiring, not just its logic.

The inverse trips people who never touched `deploy` at all. The governance docs that ship
downstream — `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, and the top level of `.agent/workflows/` and
`.agent/rules/` — get scanned by `test_deployed_governance_referenced_tools_are_deployed` for tool
paths under the runtime-tools directory, and a cited tool that `deploy` does not ship fails the
test. Not every checker is meant to ship: the skill-provenance one self-skips as soon as a deploy
manifest is present, so shipping it would only add a permanent no-op downstream. Prose describing
the upstream enforcement passes; a bare tool path in these files is a command the downstream
reader cannot run.

## 3. Local `validate` FAILs about work logs are usually invisible to CI

Work logs under `.agentcortex/context/work/` are gitignored. Local FAILs about work-log
count, compaction thresholds, or illegal gate progression come from files CI never sees —
CI reports `fail=0` on the same commit.

Clear them by **archiving tracked logs**, not by editing the validator. `/ship` archival is a
MOVE, not a copy. Before assuming a validator bug, check whether the offending path is
gitignored.

The inverse bites harder, because it turns CI red rather than green. **Archiving flips a log
from gitignored to tracked**, so checks that skipped it while it lived in `work/` start
judging it — `check_decision_disposition.py` is the one that catches people, since it excludes
`work/` entirely and enforces a date cutoff on the archive. A `## Decisions` entry that never
received its ship-time disposition marker (`ship.md` 2b: `→ promoted: ADR-<id>` /
`→ consolidated: L2 <domain>` / `→ local`) passes every local run right up until the moment
you archive it.

Consequence for ordering: a full-suite run taken **before** archival does not cover the
archived state. Run it after the move, or at minimum re-run the guard suite. Confirmed
2026-07-27 — a green 813-test local run preceded the archival, and CI went red on `main`
immediately after (PR #374 → #375).

## 4. The 355k lifecycle ceiling does not count `AGENTS.md` or `CLAUDE.md`

A widely-assumed premise that is false. `.agentcortex/tests/test_lifecycle_token_consumption.py`
sums `current_total_tokens`, which is dominated by `workflow_tokens` (workflow bodies) plus
skill probe/detail tokens. `CLASSIFICATION_BASE_FILES` in that file is used for *scenario
modelling*, not for the ceiling sum.

Measured 2026-07-25: appending 400 characters to `AGENTS.md` moved the aggregate total by
**0** tokens. Headroom at that date was 460 tokens (354,540 / 355,000) — so the ceiling is
tight, but it is `.agent/workflows/*` and skill bodies that consume it.

Re-measure rather than assume: `.agentcortex/tests/test_lifecycle_token_consumption.py` is the
enforcing authority, and names the analyzer it shells out to. (The analyzer is a source-repo
tool and is not part of a downstream deploy.)

## 5. The credential scan flags the repo's own documentation

`scan_credentials.py` matches example tokens inside your own docs and SSoT entries (an
`AKIA...EXAMPLE` string in a guide is enough). It is a true positive by pattern and a false
positive by intent.

Abbreviate the example, or mark the line `# pragma: allowlist secret`. Dogfood it with
`--range main...HEAD` **after** committing — an uncommitted range scans nothing.

## 6. Deleting table rows on CRLF files can silently merge neighbours

An `Edit` whose `old_string` begins with a newline can merge two adjacent rows into one on
CRLF-checked-out files, leaving a table that still looks plausible.

After deleting rows from any markdown table, re-count the rows and read `git diff` before
moving on. Content-comparing validators and shell appends: #19.

## 7. Not every CI check is required — auto-merge can land red

Some checks (Structural, Pytest on Windows) are not in the required set, so auto-merge can
merge a PR whose CI is red. This has happened.

Confirm the actual state per PR instead of trusting the merge button:

```bash
gh pr checks --watch
```

Then merge manually once the run you care about is green.

## 8. Multi-line `gh` / `git` bodies fail from the Bash tool on Windows

Two separate failure modes, both silent-ish:

- PowerShell here-strings (`@'...'@`) corrupt git commit messages when routed through the
  Bash tool.
- Bash heredocs / `$(cat <<EOF)` for `gh pr create` bodies break on apostrophes with
  `unexpected EOF`.

Write the body to a file first, then pass `--body-file` (`gh`) or `-F` (`git commit`).

## 9. Editing a registry `detail_ref` doc stales the compact index

`AGENTS.md`, `.agent/workflows/bootstrap.md`, and `.agent/workflows/routing.md` are
referenced by `.agentcortex/metadata/trigger-compact-index.json`. Editing one without
regenerating the index leaves skill-trigger metadata pointing at stale content.

Regenerate in the same change, not as a follow-up.

## 10. A `quick-win` work log still needs the full receipt chain

`quick-win` skips spec and handoff, but `validate.sh` still expects bootstrap, plan,
implement, and ship receipts in `## Gate Evidence`, plus a real `## Phase Summary` (not the
placeholder `none`). A log with only a ship receipt fails.

## 11. A `NOT READY` review needs an implement receipt before the re-review PASS

`Verdict: NOT READY` is a reverse edge. The receipt has to carry `Classification:`, and an
`implement` receipt has to appear between it and the later `review | PASS` — otherwise
`validate` reports illegal gate phase progression.

## 12. A release is not finished when the PR merges

The release-cut PR carries the version banners, CHANGELOG, and the archive entry. After it
merges, two manual steps remain and are easy to forget (forgotten twice already):

```bash
git tag vX.Y.Z && git push origin vX.Y.Z
```

```bash
gh release create vX.Y.Z --latest
```

## 13. `TypeError: 'NoneType' is not a container` from a subprocess helper means locale, not logic

On a Windows box whose ANSI code page is not UTF-8 (e.g. `cp950`, Traditional Chinese),
`subprocess.run(..., text=True)` without an explicit `encoding=` decodes the child's output
with the system codec. One UTF-8 byte — an em-dash is enough, `0xe2` — raises
`UnicodeDecodeError` inside subprocess, `stdout` / `stderr` come back as `None`, and the line
that reads them dies naming nothing about encoding. Six tests were red locally and green in CI
on the identical commit, which reads exactly like "you broke something".

**Fixed in Python**: every call site was corrected and `tests/ci/test_subprocess_encoding.py`
now caps new ones at zero, so this should not recur here. The fix is always
`encoding="utf-8", errors="replace"`. If you meet the same signature somewhere the ratchet
does not reach — a shell script, a file read, a new dependency — suspect the same cause.

The general technique that isolated it is worth keeping regardless: when local tests are red
and CI is green on the same commit, re-run them in a clean worktree before assuming you broke
something.

```bash
git worktree add ../baseline main
```

## 14. Isolate a validator count shift by stashing, not by a clean worktree

`validate.sh` / `validate.ps1` end with `pass=N warn=N fail=N skip=N`. When that line moves
and you want to know whether your diff caused it, the clean-worktree technique from #13 does
**not** transfer. The reason is specific: roughly **18 PASS lines come from the active
work-log checks**, and those do not run when `.agentcortex/context/work/` holds no `*.md` log
(the shipped `.gitkeep.md` placeholder does not count — both validators exclude dotfiles). A
fresh worktree has no work logs, so its totals are structurally lower than yours no matter
what you changed.

Measured 2026-07-27 on one commit: a clean `main` worktree reported `pass=99 warn=3`; the real
tree with two active logs reported `pass=116 warn=4`; after archiving both logs the real tree
reported `pass=99 warn=3` as well. Nothing in that gap was a diff.

Since backlog #149 the run at least *says* so — one `SKIP` line reading `active work-log
checks -- no active work logs`. That marks the absence; it does not restore the missing PASS
lines, so the totals still are not comparable across trees.

Stash only your own change and re-run in place instead, then compare the result **lines**
rather than the totals:

```bash
git stash push -m "acx-delta-<ISO-time>" -- path/to/changed-file && bash .agentcortex/bin/validate.sh > after.txt
```

The stash stack is shared by every worktree and session, so restore by SHA, never a bare `pop`: find yours with `git stash list --format='%H %gs'`, then `git stash apply <sha>` and drop that entry (re-find its `stash@{n}` by the tag). No `-u` or Drift Log entry is needed here: only the named tracked file is stashed, and it is restored in the same sequence.

An identical result-line set proves a zero delta far better than an identical count does.

One culprit worth checking first, because it is self-inflicted and easy to miss: if you
reclassified mid-task, your own gitignored work log now carries a `## Gate Evidence` receipt
whose `Classification:` disagrees with the header. That surfaces as
`active work log gate receipts with schema violations: 1` and one fewer PASS — a real finding
about your session, not about the tree. Re-issue the receipt at the new tier and keep the
original classification in `## Drift Log`, since the receipt grammar is pipe-field-strict.

---

## 15. A red secret scan is often an ordinary identifier, and a rename will not clear it

TruffleHog's Lob detector matches a word boundary, `live` or `test`, an underscore, then
**exactly 35** characters from `[a-zA-Z0-9_]` — underscores count, so a plain snake_case
name of the right length satisfies it. Its verifier then returns **verified**, which is why
`--only-verified` never bounded this class. It has cost two sessions: PR #402 (the test
enforcing the secret-scanner pin was blocked by the secret scanner) and PR #419 (a committed
pytest durations file of 897 node ids).

`--exclude-detectors=lob` is now set in `security.yml`, so new cases should not appear. Two
facts still matter if you meet one on an older branch:

- The action walks **each commit's diff across the range**, not the net endpoint diff. A
  follow-up rename does not clear the finding, and neither does add-then-remove. Only
  removing the introducing commit from the range does — in practice, squash.
- Commit **messages** are in scope too. Describing the incident can re-instantiate the
  pattern in the very commit that documents it; write the shape in prose, never an instance.

## 16. There are three skill-trigger surfaces, and the registry one has no runtime consumer

Skill activation is decided by the AI reading **`routing.md §3`** (the phrase table) and the
table embedded in **`bootstrap.md §3.6`** (semantic conditions, no phrases). The third surface,
`trigger-registry.yaml` `detect_by.intent_patterns`, is read by **nothing at runtime**:
`bootstrap.md §3.6` states outright not to read the registry at bootstrap;
`resolve_runtime_contract.py` — the only CLI reaching `values_match` with a caller-supplied
list — has zero callers in `.agent/`, `.github/` or `validate.sh`; and
`validate_trigger_metadata.py`'s parity check passes `manual_skills: []`.

Cost: a whole `feature` unit (issue #398) was built to measure free-text→`intent_patterns`
accuracy before anyone asked who consumes it. A mid-flight roundtable raised exactly this
objection and it was refuted on the strength of a **code comment**
(`trigger_runtime_core.py:713`, "Intent Router reads full registry") — a statement of intent,
not a consumer.

Before building anything that measures or guards a data surface here, run the path from user
input to that surface and name the caller. The two phrase surfaces have also already drifted:
4 phrases live in `routing.md §3` and not the registry (backlog #187). See also gotcha #9 for
registry↔compact-index staleness.

**A host-side surface sits outside those three, and it is consumed.** The `description` in each
`.agents/skills/<name>/SKILL.md` frontmatter is read by hosts rather than by the governed flow:
Codex scans `.agents/skills` and selects skills by matching on it, while `agents/openai.yaml`
`short_description` is optional UI metadata, not the selection input. Claude Code reads
`.claude/skills/`, which this framework neither ships nor creates, so it does not discover these
skills natively. That frontmatter is the framework's portable discovery contract for skills.

Cost: PR #437's handback generalised from Claude Code to every host, concluded that nothing
consumes this surface, and was refuted by a Codex reviewer reading its own skill catalog. The
rule above cuts both ways - name the host, and the evidence for that host, before claiming a
surface is or is not consumed.

## 17. Run the local full suite with `--dist worksteal`

`python -m pytest tests/ci/ tests/guard/ .agentcortex/tests/ -n 8 --dist worksteal` — the default `--dist load` leaves workers idle; `worksteal` was about 25% faster (replay of measured test times). CI shards with pytest-split instead.

## 18. `shared-contracts.md` counts nothing in the 355k total, on purpose

`analyze_token_lifecycle.py`'s `PHASE_WORKFLOW_MAP` maps the 8 phase workflow files only; `shared-contracts.md` — loaded once per conversation of a workflow — carries **zero weight** in the 355k aggregate (empirically: a +400-char probe moves the aggregate by 0, while `implement.md` multiplies ×12). This exclusion is **deliberate and recorded** (backlog #163, decided 2026-08-08): folding an every-phase doc into a per-phase-scenario instrument would redefine the aggregate's semantics and force a ~10k-token one-time ceiling rewrite; the real per-task load it would price in is deliberately left un-priced there and bounded here instead. The loophole it would otherwise open — moving governance text into `shared-contracts.md` to dodge the ratchet while still paying its real cost in every task — is closed **mechanically instead**: `tests/ci/test_shared_contracts_size_ratchet.py` caps the file's size at today's baseline + small slack, so any addition there is a visible, deliberate, cap-bumping edit rather than free hosting. When editing `shared-contracts.md`, bump that cap minimally in the same commit and say why — same discipline as the lifecycle ceiling (see the `[enforcement]` Global Lesson: unenforced prose is theatre; this section is the honest label, the test is the enforcement).

`AGENTS.md` and `.agent/rules/workflow-rules.md` are outside the aggregate too. `tests/guard/test_entry_file_stays_light.py` limits both (ADR-013).

## 19. Line ends: a check that compares content, and `cat >>` on Windows

On Windows the working copy has CRLF (git autocrlf) while `git show` gives LF. A check in
`validate.sh` or `validate.ps1` that compares content (diff, prefix, line match) fails on every line
unless both sides lose the CR first: `tr -d '\r'` in bash; PowerShell's string arrays have none.
The witness of the audit chain once failed on a clean tree and passed on a cut one for this reason.

`cat >> file` with a heredoc writes LF into a CRLF file, and the text-integrity check then goes red
on that machine only. Edit the file, or normalize it afterwards.

## 20. A PowerShell `[switch]` does not know `--flag`

`deploy_brain.ps1 --dry-run <path>` once ran a real install (PR #120): `[switch]$DryRun` binds only
`-DryRun`, and `--dry-run` became the target path. With a `.ps1` use `-Switch`; the bash and cmd
wrappers translate `--flag`. Check it by running each entry point, not by reading.

## 21. `validate.sh` and `validate.ps1` count differently: find the line

Compare the two lists of results line by line before calling it a known quirk. In PR #352 one more
WARN was waved away as an old one; it was a real difference (the sh form matched a heading by its
beginning, the ps1 form needed the whole of it).

## 22. A pull request on top of an unmerged one

This repository squash-merges, so the commits of the lower one are no longer the ones on `main`, and
the upper one shows its changes again and conflicts. Merge first, then branch anew from `main`. A new
base set with `gh pr edit --base` starts no CI; a pushed commit does.

## Adding to this file

An entry earns its place when it cost a real session and is specific to this repo. If the
trap is generic to AI-assisted development, it belongs in `ai-development-pitfalls.md`. If it
is a recurring behavioural pattern rather than a mechanical trap, it belongs in
`## Global Lessons`. Keep entries short: what breaks, how you notice, what to do instead.
