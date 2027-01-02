"""A slash command says in one line what it does, and only the user starts it (#241).

Without `description:` a host showed "bootstrap: /bootstrap". With `disable-model-invocation: true`
Claude Code keeps the 30 lines out of every conversation and does not start a workflow from a plain
request, which needs none (`AGENTS.md` §Agentic OS Runtime v1, item 1).
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COMMANDS = sorted((ROOT / ".claude" / "commands").glob("*.md"))


@pytest.mark.parametrize("path", COMMANDS, ids=lambda p: p.stem)
def test_command_says_what_it_does(path: Path) -> None:
    head = re.match(r'---\ndescription: ("?)(.{10,120})\1\ndisable-model-invocation: true\n---\n', path.read_text(encoding="utf-8"))
    assert head, f"{path.name}: needs a description of one line and disable-model-invocation: true"
    plain = head[2][0].isalpha() and ": " not in head[2] and " #" not in head[2]
    assert '"' not in head[2] and (head[1] or plain), "this text needs double quotes around it in YAML"


def test_all_commands_are_looked_at() -> None:
    assert len(COMMANDS) >= 30
