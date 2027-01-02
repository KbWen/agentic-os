# A Change to the Backlog

**Open when** the request is about features that are already in `docs/specs/_product-backlog.md`: the next one, another order or priority, defer, cancel, merge, split.

## The Next Feature

Read the backlog, decompose nothing again. Show what is left, with its dependencies:

```
Pending: #2 Dashboard (depends on #1 ✅), #3 DB Schema (ready)
Deferred: #4 Notifications (say "un-defer #4" to resume)
```

The user picks (a feature already named in the request is picked), then `/spec-intake` §3 to §7, which also checks the dependencies.

**Raw File Gone** (`_raw-intake*.md` was deleted by an older version): write the spec from its backlog row and the `## Source Summary`, and from the specs it depends on. Ask about critical details that are missing. Mark everything that is not obvious `[INFERRED]`.

## Order and Status

| Action | Said as | What to do |
|---|---|---|
| Reorder | "先做 #5" | Change the order; check it against the dependencies. |
| Reprioritize | "這個 P0", "#3 改成 P1" | To `P0` while 3 or more pending items are `P0`: ask `"You currently have N P0 items (#A, #B, #C). Confirm adding another P0, or tell me which to downgrade?"` and write nothing before the answer. Two `P0` of which one depends on the other: `"⚠️ Both #N and #M are P0 but #M depends on #N — confirm ordering?"` Then change `Priority`, and add to `## Source Summary`: `- <YYYY-MM-DD>: #N Priority <old>→<new>`. |
| Defer | "先不做 #3" | `Deferred`. A spec that exists stays `draft`, not frozen. |
| Un-defer | "恢復 #3" | `Pending`. Its `draft` spec can still be used. |
| Cancel | "不做 #3 了" | `Cancelled`. Its spec, if any: `status: cancelled`. |

A change to a spec that is big enough to be a feature of its own gets a row of its own.

## Merge and Split

1. A feature concerned is `In Progress` or has a Work Log: ask first.
   - Merge: `"⚠️ #N is in progress with existing work. Merge will require re-bootstrap. Proceed?"`
   - Split: `"⚠️ #N is in progress. Split will require re-bootstrap for both new features. Proceed?"`
2. Write the new spec or specs as `draft` (`/spec-intake` §3). Every AC of the old ones that still holds goes into one of them.
3. Each old spec: `status: cancelled` in its head, so that its rules no longer bind beside the new ones, and under `## File Relationship` `REPLACED-BY <new>` or `REPLACED-BY <new-a>, <new-b>`. Keep the file.
4. Move the Work Logs concerned to `.agentcortex/context/archive/`.
5. In the backlog: a row for each new feature, the old rows `Cancelled`, and dependencies on an old number changed to the new one.
