---
description: "Look back: what went well, what did not, which lesson to keep."
---
# /retro

Conduct a retrospective for the current task.

Output Format:

Apply `shared-contracts.md §Phase Output Compression`. Chat response is the compact KPT block below (≤ 6 lines). Everything under items 4–7 is Work Log content — do NOT emit it in chat unless the user asks.

```
Keep: <1-line — what went well>
Problem: <1-line — what to improve>
Try: <1-line — action for next time>
Lessons: <count appended to Work Log | none>
Spec Seeds: <count | none>
```

Work Log content (NOT chat):

1. Keep / Problem / Try — expanded bullets if the session had multiple themes.
2. Doc Health: Did this task create or reference more than 1 spec file for the same feature?
   - If YES: record the proposed merge in the Work Log and name it to the user. With their OK the rules of the one go into the other, and only then the empty one gets `status: cancelled`.
3. Lessons Append: If Problems exist, append to the current Work Log (max 3 bullets) AND convert repeatable lessons to structured Global Lessons format.
   - Structured format: `- [Category: <tag>][Severity: <HIGH|MEDIUM|LOW>][Trigger: <normalized-trigger>] <lesson>`
   - **At the cap** (`document_lifecycle.global_lessons_max_entries` in `.agent/config.yaml`, default 20 `- [Category:` entries in `current_state.md` `## Global Lessons`), make room in this order:
     1. **Merge** lessons that say the same: put one short text for them to the user; with their OK archive each of the old ones, then append the one.
     2. **Retire** a lesson whose cause is now enforced. Record in the Work Log the mechanism (`file:line` or test name), what runs it (validator, CI job, hook), and that no recurrence postdates it. A checker nothing runs does not count.
     3. Archive the oldest LOW entry.

     Never delete a bullet by hand: each `[prev:]` hashes the lesson before it, and `check_lesson_chain.py` FAILs on a gap. The tool moves the entry to `.agentcortex/context/archive/global-lessons-archive.md`, closes the gap and records it in `INDEX.jsonl`. A HIGH entry is pinned: ask the user first, and give their words with `--user-ok`.

     ```bash
     # N = position of the entry in §Global Lessons, counted from 1; once per entry
     python .agentcortex/tools/append_lesson.py --archive --index N [--user-ok "<their words>"]
     ```
   - **Append the new lesson** with `append_lesson.py` (it section-locates `## Global Lessons`, computes the `[prev:]` chain hash, and inserts at the end of that section — do NOT use `guard_context_write.py --mode append`, which writes at the file end):

     ```bash
     python .agentcortex/tools/append_lesson.py \
       --category <tag> --severity <HIGH|MEDIUM|LOW> \
       --trigger <normalized-trigger> --body "<lesson>"
     ```

     **Python-unavailable fallback** (Python genuinely absent): hand-insert the bullet (with a correct `[prev:]` — sha256[:8] of the previous entry's canonical form per `check_lesson_chain.py`) directly inside `## Global Lessons`, and record `"Direct SSoT write: python unavailable"` in the Work Log `## Drift Log`. This is the only non-ship SSoT write exception. See `.agentcortex/docs/guides/guarded-context-writes.md`.
4. Spec Seeds: Did the AI make any architectural decisions or discover new feature requirements during development that are NOT currently written in any formal Spec?
   - If YES: Append these to the current Work Log under a `## Spec Seeds` heading, and proactively ask the user: "I recorded [N] undocumented design decisions. Would you like me to formally add them to the Specs now?"
5. Spec Gap Check: Did this task modify code in a module/feature area that has NO Spec coverage at all?
   - If YES and the change was `quick-win` or higher: Append to `## Spec Seeds` with tag `[NEW-SPEC-NEEDED]` and notify: "⚠️ Module [name] has no Spec coverage. Recommend creating `docs/specs/<module-name>.md` to prevent future documentation decay."
   - Advisory for `quick-win`; MANDATORY action for `feature` and above.

```markdown
## Lessons
- [Pattern]: [What went wrong + why]
- [Pattern]: ...

## Global Lessons Candidate
- [Category: path-safety][Severity: HIGH][Trigger: bulk-rename] Validate path rewrites immediately after bulk rename operations.

## Spec Seeds
- [Decision/Requirement]: [Context]
```
