"""One list of reasons to stop and ask (docs/specs/remove-needless-stops.md, AC-1, AC-6)."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HEAD = "**Stop and ask only when**"
# Each of these made the AI wait although no answer was needed.
RETIRED = [
    "What would you like to do next?", "STOP and ask user for next step", "Otherwise stop and ask",
    "Run /app-init to establish project conventions?", "Run /adr to record this architectural decision",
    "asks once before bootstrap", "AI drives this end-to-end", "Ready to bootstrap. Proceed?", "each phase waits for user input",
    "Reply **PROCEED-", "Only ask for an extra confirmation", "with user acknowledgment", "wait for user confirmation before proceeding",
    "MUST execute before pause, end", "Confirm these still apply?", "never ask again for '[label]'",
]
# One marker per protected reason; losing one means the list no longer protects it.
REASONS = [
    "spec needs approval", "write the draft first", "frozen spec must change", "destructive, irreversible", "push, publish",
    "paid", "scope or classification must grow", "gate fails", "holds the lock", "the answer changes the result",
    "a workflow makes the step the user's decision",
    "ask one question that names your default",
]


def live_files(root: Path):
    dirs = [root / ".agent", root / ".agents", root / ".claude" / "commands", root / ".agentcortex" / "docs"]
    yield root / "AGENTS.md"
    yield root / "CLAUDE.md"
    for d in dirs:
        yield from (p for p in d.rglob("*.md") if "context" not in p.parts)


def problems(texts: dict) -> list:
    agents = texts["AGENTS.md"]
    found = [f"{name}: {old}" for name, text in texts.items() for old in RETIRED if old in text]
    holders = [name for name, text in texts.items() if HEAD in text]
    if holders != ["AGENTS.md"]:
        found.append(f"stop list held by {holders}")
        return found
    item = agents[agents.index(HEAD):].split("\n", 1)[0]
    found += [f"reason missing: {r}" for r in REASONS if r not in item]
    for name in (".claude/commands/bootstrap.md", ".agent/workflows/bootstrap.md", ".agentcortex/docs/guides/antigravity-v5-runtime.md"):
        if "Runtime v1 items 6 " not in texts[name]:
            found.append(f"{name}: no pointer to the stop list")
    if "MUST NOT cover more than the message it answers" not in texts[".agent/rules/engineering_guardrails.md"]:
        found.append("acknowledgment limit missing")
    if "**Commit and push only on request**" not in agents:
        found.append("commit-on-request rule missing")
    if "The request itself (\"clean this up\") is not that confirmation" not in agents:
        found.append("delete request counts as its own confirmation")
    if "first list the files it would remove" not in agents:
        found.append("delete rule does not ask for the file list")
    if "end the turn and wait for user confirmation" not in agents:
        found.append("destructive step does not wait")
    if "then ends before `/ship`, naming that next step" not in texts[".agent/rules/workflow-rules.md"]:
        found.append("a finished task does not end before ship")
    if "## 6. Ship (only when the user asks)" not in texts[".agent/workflows/hotfix.md"]:
        found.append("hotfix ships unasked")
    if "End after step 5: report the fix" not in texts[".agent/workflows/hotfix.md"] or "never hand-write a receipt" not in texts[".agent/workflows/hotfix.md"]:
        found.append("hotfix does not end at the checked fix, or lost its receipt rule")
    if "or `git status --porcelain` lists changes of this task" not in texts[".agent/workflows/handoff.md"]:
        found.append("handoff can leave uncommitted work behind")
    if "a draft waits for the user's approval" not in texts[".agent/rules/state_machine.md"]:
        found.append("state machine plans from an unapproved draft")
    if "`missing: [unfreeze approval]`, and ask" not in texts[".agent/workflows/plan.md"]:
        found.append("plan gate does not ask before a frozen spec changes")
    if "with `status: frozen`; a `draft` goes through the approval step above first" not in texts[".agent/workflows/plan.md"]:
        found.append("plan accepts an unapproved draft spec")
    if "Do not run `git commit` or `git push`" not in agents:
        found.append("commit rule does not name the commands")
    if "`missing: [spec approval]`: show the spec and end the turn" not in texts[".agent/workflows/plan.md"]:
        found.append("plan gate does not ask for spec approval")
    return found


@pytest.fixture(scope="module")
def texts():
    return {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in live_files(ROOT)}


def test_one_stop_list_and_no_retired_prompt(texts):
    assert problems(texts) == []


@pytest.mark.parametrize("name, old, new", [
    ("AGENTS.md", "destructive, irreversible", "large"),
    ("AGENTS.md", "holds the lock", "is busy"),
    ("AGENTS.md", "write the draft first", "later"),
    ("AGENTS.md", "ask one question that names your default", "ask"),
    ("AGENTS.md", HEAD, "**Ask when**"),
    ("AGENTS.md", "**Commit and push only on request**", "**Commits**"),
    ("AGENTS.md", "first list the files it would remove", "name what would be lost"),
    ("AGENTS.md", "`git commit` or `git push`", "those"),
    ("AGENTS.md", "is not that confirmation", "counts"),
    ("AGENTS.md", "(f) a workflow makes the step the user's decision", "(f) other"),
    ("AGENTS.md", "irreversible, paid,", "irreversible,"),
    ("AGENTS.md", "end the turn and wait for user confirmation", "continue"),
    (".agent/rules/workflow-rules.md", "then ends before `/ship`, naming that next step", "then ships"),
    (".agent/workflows/ship.md", "# /ship", "# /ship\n" + HEAD),
    (".agent/workflows/hotfix.md", "## 6. Ship (only when the user asks)", "## 6. Ship"),
    (".agent/workflows/hotfix.md", "AI drives steps 1-5 in one go", "AI drives this end-to-end"),
    (".agent/workflows/hotfix.md", "End after step 5: report the fix", "Run `/ship` now: report the fix"),
    (".agent/workflows/hotfix.md", " (never hand-write a receipt)", ""),
    (".agent/workflows/handoff.md", ", or `git status --porcelain` lists changes of this task", ""),
    (".agent/rules/state_machine.md", ": a draft waits for the user's approval", ""),
    (".agent/workflows/bootstrap.md", "## 6. After the Report", "Run /app-init to establish project conventions? (yes/skip)"),
    (".agent/workflows/bootstrap.md", "## 6. After the Report", "Run /adr to record this architectural decision before /spec? (yes/skip)"),
    (".claude/commands/spec-intake.md", "continue to `/bootstrap` in the same turn", "it asks once before bootstrap"),
    (".agent/workflows/plan.md", "`missing: [unfreeze approval]`, and ask", "a warning"),
    (".agent/workflows/plan.md", "with `status: frozen`; a `draft`", "with `status: draft` or"),
    (".agent/workflows/bootstrap.md", "## 6. After the Report", "What would you like to do next?"),
    (".claude/commands/bootstrap.md", "Runtime v1 items 6 ", "the rules "),
    (".agent/rules/engineering_guardrails.md", "MUST NOT cover more", "may cover more"),
    (".agent/workflows/plan.md", "show the spec and end the turn", "continue"),
])
def test_each_check_can_fail(texts, name, old, new):
    assert old in texts[name]
    assert problems({**texts, name: texts[name].replace(old, new)}) != []
