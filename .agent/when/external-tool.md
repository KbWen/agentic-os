# Work Given to an External CLI

**Open when** you hand work to `ask-openrouter`, `codex`, `claude` or another external tool.

External CLI tools (e.g., `ask-openrouter`, `codex`, `claude`) are **OPTIONAL accelerators**; projects MAY operate without any.

**Pre/Post-Flight (mandatory, canonical order)**:

- **Pre-Flight** (in order — fail fast):
  1. **Cost-Tier** (memory-only): low-cost → auto-execute; high-cost → confirm with user first.
  2. Record `Requested Executor: <tool>` in the Work Log **before** probing availability, then **Baseline Capture** the worktree (`git status --porcelain` + `git diff`) so scope reverts can tell executor edits from files already **dirty at baseline**.
  3. **Availability (silent)**: health-check the tool; if unavailable, silently fall back for *implicit* acceleration (no install prompt; cache per session), but an *explicit* executor request MUST **disclose** the fallback (final handoff at latest). Record `Actual Executor: <tool | native>` (+ reason when it differs from Requested).
- **Post-Flight**: read output, verify scope, update Work Log, Gate Check per `class-in-doubt.md §10.2`. On **abnormal exit** (timeout / nonzero / kill): STOP retries, wait for termination, re-derive state from the baseline diff, record partial state, reconcile explicitly before re-invoking. Never whole-file-revert (`git checkout -- <path>`) a path **dirty at baseline** — reverse only executor hunks or escalate.
- External tool output = **Junior Tool output** — AI MUST review before accepting.
