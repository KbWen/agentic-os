---
status: living
title: Where the Rules about the State File's Lists Went
created: 2027-01-02
primary_domain: governance
spec: docs/specs/slimmer-flow-part-2.md
---

# Where the Rules about the State File's Lists Went

Rule 16 of [`slimmer-flow-part-2.md`](../specs/slimmer-flow-part-2.md), Step 2. 158 sentences of v1.12.0 do not stand word for word
in the new files. The whole list, sentence by sentence, is in [`2027-01-02-step-2-duties.tsv`](2027-01-02-step-2-duties.tsv):

| Result | Sentences |
|---|---|
| The same duty in other words, with the place | 78 |
| Done by the command (`project_lists.py`): writing, sorting, folding and repairing the lists | 45 |
| No duty: the list of commands in the template of the state file | 35 |

**Dropped duties: none.**

Three things work in another way than before; they follow from Rule 6 and are named here, so that nobody has to find them:

- `/ship` raised `Update Sequence` every time. Now it does so when it writes the state file. The question "somebody else changed the
  state file meanwhile, merge?" comes when there is something to merge.
- The validators failed when a spec or ADR was missing from its list. There is no list to forget now. They fail when a spec or an ADR
  that `main` has is gone and no document says what became of it.
- That check needs Python, git and a commit it shares with the main branch; the old one needed none of them. Where it cannot compare,
  the validator says so.

**What the review of this list found.** In the first draft seven rows said "kept" and were weaker than before: a ship without Python
left no record of what was shipped; a search by status missed specs with another status or none; the head of an ADR was described and
no longer demanded; a project with its own older `ship.md` was not told which text holds; the question about a changed state file came
after the log was closed; the advice for a merge conflict lost lines; and the read budget no longer named the state file. All seven are
repaired in the text, and the rows name the new place.

Rule 16 asks for the list before the first line changes. This list was written from the old files after the first draft of the
change, before its review. So was the one of Step 1. Step 3 has to start with it.
