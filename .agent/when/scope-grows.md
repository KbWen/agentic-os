# The Task Grows Beyond Its Class

**Open when** actual changes exceed the class of the log: for example a `quick-win` that touches more than 2 modules or adds a new directory; the transition is `IMPLEMENTING → CLASSIFIED`.

AI MUST pause. The exact procedure:

1. **Hard-block thresholds**: if actual diff > 200 lines OR > 2 modules touched OR new directory added, the escalation is MANDATORY. The agent does NOT ask "Escalate? (yes/no)"; the only user choice is which higher tier to escalate to.
2. **Soft-block thresholds** (everything else within the original classification): AI asks "⚠️ Scope has grown beyond `[current-tier]`. Recommend escalating to `[higher-tier]`. Proceed with reverse-transition? (yes/no)" — user "no" is acceptable here; agent records the explicit user-acknowledged scope override in `## Drift Log`.
3. **On escalation (mandatory or accepted)**:
   a. `git stash push -u -m "scope-creep escalation: <branch> <ISO-time>"`, then capture its SHA with `git stash list --format='%H %gs'` (the stash stack is shared across worktrees and sessions: never a bare `pop`).
   b. Append to Work Log `## Drift Log`: `- Reclassification: <old-tier> → <new-tier> on <ISO-date>; reason: <one-line scope-creep summary>; stashed-WIP: <stash SHA> (tag: <message>); original-checkpoint-SHA: <prior commit>`.
   c. Update Work Log header `Classification: CLASSIFIED` (rollback to bootstrap classification state).
   d. Re-enter `/bootstrap §0–§3` to re-classify at the higher tier (the new classification's full gate sequence applies). **For escalation to `feature` or `architecture-change`: `/spec` is now mandatory before `/plan` — the escalated task MUST produce a frozen spec at `docs/specs/<feature>.md` before reaching IMPLEMENTABLE. Do not resume the stash until the spec gate passes.**
   e. After re-bootstrap completes the new tier's CLASSIFIED → ... → IMPLEMENTABLE path, `git stash apply <stash SHA>` to restore the WIP, drop that entry (re-find its `stash@{n}` by the tag), then continue under the new classification's gates.
4. Nothing written so far (`IMPLEMENTABLE`): the same without the stash.
