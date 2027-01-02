"""What a handoff and a stopped `/ship` leave for the next session (#262, #265).

spec_ref: docs/specs/slimmer-flow.md Part 2. Only the agreement of the texts is held here. What the tools do is
tested in tests/ci/test_record_test_run.py (`--ship`) and test_gate_progression_check.py.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _section(path: str, heading: str) -> str:
    text = (ROOT / path).read_text(encoding="utf-8")
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def test_a_decision_at_the_handoff_goes_into_the_spec_before_the_commit() -> None:
    text = _section(".agent/workflows/handoff.md", "## 1a. Phase Verification")
    for clause in ("is their OK, for a `frozen` spec too", "`(changed <date>: <who decided>)`",
                   "no spec yet: into `## Decisions` and `## Resume`", "list it as an open question"):
        assert clause in text, clause
    assert text.index("**User decisions at handoff**") < text.index("**Uncommitted WIP guard**")


def test_the_handoff_gives_the_line_to_start_with() -> None:
    text = _section(".agent/workflows/handoff.md", "## 3. Required Output Blocks")
    assert "`Continue from .agentcortex/context/work/<worklog-key>.md §Resume.`" in text
    # the log is gitignored, so a fresh clone does not have it
    assert "in a fresh clone, print the Resume Block and the `## Gate Evidence` lines in chat too" in text


def test_ship_writes_its_pass_as_the_last_line_of_the_log() -> None:
    """A log that holds the PASS counts as finished (`AGENTS.md` Runtime item 1), so nothing that can
    still stop the ship or needs the user's answer may come between the PASS and the archive."""
    gate = _section(".agent/workflows/ship.md", "## Gate Engine")
    assert "`verdict: pass` → no receipt yet." in gate
    assert "`verdict: fail`, here or in any later step → append it with `FAIL`" in gate
    closure = _section(".agent/workflows/ship.md", "## Skill-Aware Ship Checks")
    assert closure.index("git merge origin/") < closure.index("`record_test_run.py check --ship` must then exit 0")
    assert "`PASS` receipt" not in closure
    archive = _section(".agent/workflows/ship.md", "## State Update & Archival")
    order = ("**Ship Guard", "**Decision Disposition**", "settle first what can still stop the ship or needs the user's answer",
             "append the `PASS` receipt and **move**")
    assert [archive.index(s) for s in order] == sorted(archive.index(s) for s in order)
    assert "unless it holds `Gate: ship | Verdict: PASS`" in (ROOT / "AGENTS.md").read_text(encoding="utf-8")
