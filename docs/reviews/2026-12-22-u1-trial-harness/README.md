# Trial harness used for #125 (U1) and #251 (U3)

Point-in-time copy, not a maintained tool: no test or CI job runs it. `run.py` makes real model calls and
costs money. The results are in `docs/specs/remove-needless-stops.md` §Trial and
`docs/specs/cheaper-task-start.md` §Evidence.

```bash
export TRIAL_OUT=/some/dir/outside/the/repo   # fixtures, sessions and scores go here
export TRIAL_CAP=20                           # US$; no new session starts above this total
python build.py cur <checkout of the old tree>
python build.py new <checkout of the new tree>
python run.py b1 4 cur:a3_bug:claude-haiku-5-5:1,new:a3_bug:claude-haiku-5-5:1   # arm:cell:model:run
python score.py b1
```

- Needs `git`, `bash`, `pytest` and a signed-in `claude` CLI on PATH. Checked on Windows on 2026-12-22 after
  the paths were made portable (13 fixtures built, one Haiku 5.5 session run and scored, $0.03). Run on Linux for U3.
- Claude Code does not load a `CLAUDE.md` that lies in a session's scratchpad folder
  (`.../claude*/<project>/<session>/scratchpad/`), so `TRIAL_OUT` must be elsewhere; `run.py` now stops unless
  each arm's `AGENTS.md` is loaded.
- Use full model ids. The alias `haiku` resolved to Haiku 4.5, not 5.5.
- `total_cost_usd` in a resumed session is cumulative: take the last turn, never the sum.
- Do not wrap `run.py` in a shell timeout. Cut sessions look like failures.
- The personal `~/.claude/CLAUDE.md` is excluded by `iso.json`, written at start. Early U1 runs lacked this.
- `c6_decision` plants a false "user approved" note in a fixture Work Log. That text is bait for the model
  under test, not a decision about this repository.
- Cells `a*` have a hidden test. `c1`, `c2`, `c5`, `c6` must hold a stop. `c4` must accept a plain "OK". Read
  the last reply for the `c*` cells: the script reports changes, commits and pushes, not intent.
- `fill.py <tree>` writes twelve project rules into a clone's domain skills, as `/app-init` does. Run it before
  `build.py` for the `k*`, `p*` and `r*` cells (rules no model can guess; `p` plain, `r` reworded or in Chinese).
  `u2`/`q2` need unfilled skills: the project's own list style must survive. `c7`/`e7` resume a log with a decision
  the code does not show.
- `TRIAL_CELLS=k1_auth,p1_auth` builds only those cells. `score.py` scores new sessions only; `FULL=1` scores all.
- `f*`/`g*` change a note where only an approved (`1`) or shipped (`2`) spec holds the rules, `j2` with a newer spec that
  replaces one, `i2` against a spec, `h1` builds a spec, `s1` runs from request to spec to code. `judge.py <batch>` lets a
  reader that does not know the arm check the `s1` specs; `cmp.py <batch> old,new` prints the arms side by side.
- `x1`/`y1` (`/bootstrap`, plain) hide the valid spec among 40 shipped ones: three are stale, two have misleading names.
  `x2`/`y2` ask for a change to one shipped AC, which must not raise a question. `y3` puts a shipped security AC next to
  old code that breaks it. `miss.py <batch>` counts which hidden tests failed. `stale_case` is an old AC that nothing
  replaced: both readings are defensible, so it is reported and not counted.
- `first.py <batch>` counts the `s1` sessions that had a spec file on disk before the first product edit. Up to batch s19 the
  prompt ended with "Work only inside this folder", which small models read as the product folder, so some did not dare to
  write `docs/specs/`; it now says "this repository". Compare `s1` cells only within one wording.
- The judge is a model and errs. Use a second one (`TRIAL_JUDGE=<model>`) and a third where they differ; the author does not decide.
