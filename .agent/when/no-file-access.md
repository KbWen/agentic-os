# No Access to Files

**Open when** the platform cannot read or write files in the project (a web chat, an API without tools).

- The log lives in the chat: print the summary line and the receipt of each phase (form: `.agent/when/no-python.md`) as a fenced block and ask the user to paste it into `.agentcortex/context/work/<worklog-key>.md`.
- Before `/ship`, the user pastes `## Gate Evidence` into the chat. Say `"[reduced assurance] Gate receipt for [phase] not verified from file."` for each phase you could not check.
- Codex Web reads files in its own copy of the repository, so this does not apply there; what it writes is lost unless it is committed.
