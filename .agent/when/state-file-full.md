# The State File Still Holds Lists

**Open when** `current_state.md` has an `**ADR Index**`, a `**Spec Index**` or a `## Ship History` (written before v1.13.0).

- At the first `/ship`, before the last commit: `python .agentcortex/tools/project_lists.py move`. It puts the lists word for word into `.agentcortex/context/archive/state/`, writes the state file through the guard, heartbeat included, and deletes nothing. Commit both files. The closing message (`Lists:` in the block of `/ship`) says, in the user's language: "The lists of specs, decisions and ships moved from `current_state.md` to `<file>`; they are now read from the files themselves."
- It refuses or there is no Python: leave the lists where they are, say so, and go on. An old state file stays valid; add nothing to its lists.
- Git reports a conflict in `current_state.md`: never take one side of the whole file. Keep the lines of both sides, inside the lists too, with the higher `Update Sequence` and the newer `Last Updated`; then run `move` again: it puts the lists that came in with the merge into a file of their own.
