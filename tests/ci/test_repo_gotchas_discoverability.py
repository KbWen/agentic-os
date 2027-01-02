"""`docs/repo-gotchas.md` is found by whoever works in this repository, and is not installed into other projects.

It is only useful if the next AI session finds it without a human remembering it. One pointer does
that, in `.agentcortex/context/current_state.md`, which `AGENTS.md` tells every session to read and
which the installer never copies. It held in `AGENTS.md` until v1.15.0, which every adopter reads
(backlog #192). That one line is enough only while every platform entry point inherits `AGENTS.md`,
so both halves are pinned here.

Gotchas are knowledge, not rules: free of hard-directive keywords, the file cannot quietly grow
into directives that nothing enforces.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GOTCHAS_REL = "docs/repo-gotchas.md"
GOTCHAS_PATH = ROOT / GOTCHAS_REL
STATE_REL = ".agentcortex/context/current_state.md"

# Canonical source: tests/ci/test_directive_count_ratchet.py::DIRECTIVE_PATTERN
# (and the `pattern` field of .agentcortex/metadata/directive-count-baseline.json).
# Duplicated deliberately — tests do not import each other.
_DIRECTIVE_RE = re.compile(r"MUST NOT|MUST|NEVER|PROHIBITED|STRICTLY|Gate FAIL")

# Platform entry points and the token each one uses to inherit AGENTS.md.
PLATFORM_ENTRIES = [
    ("CLAUDE.md", "@AGENTS.md"),
    ("GEMINI.md", "@AGENTS.md"),
    (".github/copilot-instructions.md", "AGENTS.md"),
]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_gotchas_file_exists() -> None:
    assert GOTCHAS_PATH.is_file(), f"{GOTCHAS_REL} is missing"


def test_the_state_file_points_at_gotchas() -> None:
    """The single pointer every platform inherits: entry point, AGENTS.md, state file."""
    assert STATE_REL in read("AGENTS.md")
    assert GOTCHAS_REL in read(STATE_REL), f"{STATE_REL} no longer names {GOTCHAS_REL}: no session finds it then."


def test_adopters_do_not_get_it() -> None:
    """It names files, pull requests and release steps that only this repository has (#192)."""
    assert "repo-gotchas" not in read("tests/ci/fixtures/deploy_manifest_golden.txt")
    assert "repo-gotchas" not in read("AGENTS.md")


@pytest.mark.parametrize("entry,token", PLATFORM_ENTRIES)
def test_platform_entry_inherits_agents_md(entry: str, token: str) -> None:
    """Inheritance is the assumption that makes ONE pointer sufficient."""
    path = ROOT / entry
    assert path.is_file(), f"{entry} is missing"
    assert token in path.read_text(encoding="utf-8"), (
        f"{entry} no longer carries '{token}', so it stops inheriting AGENTS.md — "
        f"the {GOTCHAS_REL} pointer would silently stop reaching this platform."
    )


def test_gotchas_carries_no_hard_directives() -> None:
    """Knowledge, not rules — keeps §13 ADD-Gate tiering inapplicable."""
    hits = _DIRECTIVE_RE.findall(GOTCHAS_PATH.read_text(encoding="utf-8"))
    assert not hits, (
        f"{GOTCHAS_REL} gained hard-directive keyword(s) {sorted(set(hits))}. "
        "This file is a lookup table, not a rule surface: a directive here would be "
        "unenforced honor-system text. Move the rule to a surface that can enforce it."
    )
