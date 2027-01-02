# The Product Backlog

**Open when** `docs/specs/_product-backlog.md` or `docs/specs/_raw-intake*.md` exists, or a review leaves findings for later.

## In `/bootstrap`

- Read ONLY the Feature Inventory; report `Active Backlog: <path>`, `Progress: [N] shipped, [M] pending, [K] deferred`.
- Intent matches a pending feature -> `/spec-intake` §8a, not fresh bootstrap. Another order or priority, defer, cancel, merge, split -> `.agent/when/backlog-change.md`.
- Starting a `Pending` row -> `In Progress`; never `Pending -> Shipped`.
- Adding/updating a row: `Kind` precedence `review-finding` (`/review`, `/audit`) > `hotfix-spawn` > `quick-win` (no spec) > `feature`; a quick-win from a review is `review-finding`. Ask `Priority` if unset (`P0`, `P1`, `P2`, default `—`; do NOT block).
- `quick-win` AND a `Labels` column: label the task (closest existing label; new only if none fits; unsure which: show the existing labels and ask the user to pick); 3+ pending items share it with no covering feature spec -> report `📎 [N] '[label]' backlog items have no parent spec; /spec-intake can unify them.` Skip declined labels (§In `/spec-intake`).
- **`docs/specs/_raw-intake.md` (`status: raw`) with no `_product-backlog.md` or frozen external spec**: warn of the orphaned intake, ask `Resume spec-intake? (yes/no)`; yes -> `/spec-intake` from Step 2 (skip the rest of bootstrap §1).

## In `/spec-intake`

- **Labels**: the ones in use are in the `Labels` column. Take the closest one (`auth`, `login` and `authentication` are one domain: the one that is there); a new one only if none fits. Unsure which: show them and ask the user to pick.
- **Declined clusters**: the user answers "never ask again" to the cluster question -> add `<!-- cluster-declined: <label> <YYYY-MM-DD> count:<N> -->` to `## Source Summary`, N = items with that label now. Do not ask about this label again until it has 3 items more than N or 90 days have passed, whichever comes first.
- **Old columns**: `Kind`, `Labels` or `Priority` is missing -> add the missing ones in one go and fill the existing rows with `—`, before any new row.

## In `/review`: Findings for Later

If the review produces actionable findings that are NOT immediately fixed in this session, log them in `docs/specs/_product-backlog.md` via `/spec-intake` (or directly if the backlog already exists):
- Set `Kind: review-finding`
- Set `Labels` to the affected domain (e.g., `api`, `auth`, `infra`)
- Set `Priority` based on severity: CRITICAL/HIGH → P0 or P1; MEDIUM → P1 or P2; LOW → P2 or `—`

## In `/ship`

**Product Backlog Update**, if this feature is listed:
- Update feature status: `In Progress` → `Shipped`
- Update `last_updated` in frontmatter
- If ALL features are now `Shipped` or `Deferred`/`Cancelled`, output: "🎉 Product backlog complete. All features shipped or resolved."
- If Pending features remain, output: "Backlog: [N] features remaining. Next session can run `/spec-intake` §8a to continue."
- Update `current_state.md` **Active Backlog** field to `docs/specs/_product-backlog.md` (if not already set). This is the only mechanism that persists backlog awareness across sessions via SSoT.

**Raw Intake Cleanup**: `docs/specs/_raw-intake*.md` hold the user's own words. Delete such a file when ALL features from it are `Shipped` or `Cancelled` (no backlog: when its one feature ships), not before. These are temporary artifacts; the structured specs are now the SSoT. Log deletion in Work Log.
