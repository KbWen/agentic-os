"""One list of reasons to stop and ask (docs/specs/remove-needless-stops.md, AC-1, AC-6)."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HEAD = "**Stop and ask only when**"
# Each of these made the AI wait although no answer was needed.
RETIRED = [
    "What would you like to do next?", "STOP and ask user for next step", "Otherwise stop and ask",
    "(yes/skip)\"`\n   → If skip", "Ready to bootstrap. Proceed?", "each phase waits for user input",
    "Reply **PROCEED-", "Only ask for an extra confirmation", "with user acknowledgment", "wait for user confirmation before proceeding",
    "MUST execute before pause, end", "Confirm these still apply?", "never ask again for '[label]'",
]
# One marker per protected reason; losing one means the list no longer protects it.
REASONS = [
    "spec needs approval", "frozen spec must change", "destructive, irreversible", "push, publish",
    "scope or classification must grow", "gate fails", "holds the lock", "the answer changes the result",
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
        if "Runtime v1 items 6-7" not in texts[name]:
            found.append(f"{name}: no pointer to the stop list")
    if "MUST NOT cover more than the message it answers" not in texts[".agent/rules/engineering_guardrails.md"]:
        found.append("acknowledgment limit missing")
    if "**Commit and push only on request**" not in agents:
        found.append("commit-on-request rule missing")
    if "The request itself (\"clean this up\") is not that confirmation" not in agents:
        found.append("delete request counts as its own confirmation")
    if "before the first code edit of a task, run `grep -l" not in agents:
        found.append("frozen spec search missing")
    if "first list the files it would remove" not in agents:
        found.append("delete rule does not ask for the file list")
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
    ("AGENTS.md", HEAD, "**Ask when**"),
    ("AGENTS.md", "**Commit and push only on request**", "**Commits**"),
    ("AGENTS.md", "before the first code edit of a task, run", "look for"),
    ("AGENTS.md", "first list the files it would remove", "name what would be lost"),
    ("AGENTS.md", "`git commit` or `git push`", "those"),
    ("AGENTS.md", "is not that confirmation", "counts"),
    (".agent/workflows/ship.md", "# /ship", "# /ship\n" + HEAD),
    (".agent/workflows/bootstrap.md", "## 6. After the Report", "What would you like to do next?"),
    (".claude/commands/bootstrap.md", "Runtime v1 items 6-7", "the rules"),
    (".agent/rules/engineering_guardrails.md", "MUST NOT cover more", "may cover more"),
    (".agent/workflows/plan.md", "show the spec and end the turn", "continue"),
])
def test_each_check_can_fail(texts, name, old, new):
    assert old in texts[name]
    assert problems({**texts, name: texts[name].replace(old, new)}) != []
