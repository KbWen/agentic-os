"""Who reviews and what blocks. spec_ref: docs/specs/slimmer-flow.md Rules 6 to 8.

What the AI does with this text was measured in the trial of that spec; here only its parts are held.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / ".agent/workflows/review.md").read_text(encoding="utf-8")


def section(heading: str) -> str:
    return TEXT.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def test_the_reviewer_did_not_write_the_code() -> None:
    who = section("Who Reviews")
    assert who.lstrip().startswith("`feature`, `architecture-change`, `hotfix`: a subagent that did not write the code.")
    for part in ("Read only: change no file, write no record.", "`git diff <Diff Base SHA>`", "Spec: <path | none>",
                 "The user's words: <User request (verbatim), all of it>", "the project's rule files for this kind of code",
                 "no reasons why the code is as it is"):
        assert part in who, part


def test_the_file_everybody_reads_says_so_too() -> None:
    """Haiku sessions of the trial wrote a review receipt without opening review.md."""
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "The `/review` of a `feature`, `architecture-change` or `hotfix` is done by a subagent that did not write the code (`review.md §Who Reviews`)." in agents


def test_the_reviewer_starts_no_reviewer() -> None:
    assert "(Were you started as that reviewer? Then start no other: go to `Minimum Checks`.)" in section("Who Reviews")


def test_a_tool_without_subagents_says_so() -> None:
    assert "write `Reviewer: same session` in `## Review Feedback` and in the closing message" in section("Who Reviews")


def test_the_outside_signal_stays() -> None:
    assert "`architecture-change` and trust-boundary work: the review MUST add at least one external signal" in section("Who Reviews")


def test_what_blocks_in_each_round() -> None:
    blocks = section("What Blocks")
    for part in ("names what it breaks", "an input and its wrong result", '"Could be misused" alone goes on the list and does not block',
                 "**Second round**: the same reviewer looks at the fixes", "a CRITICAL or HIGH security finding", "is settled by a test for it that passes, in either round",
                 "Still blocked after the second round: ask the user, naming your default."):
        assert part in blocks, part


def test_the_prompt_names_headings_that_exist() -> None:
    order = [TEXT.index(f"\n## {h}") for h in ("Who Reviews", "What Blocks", "Minimum Checks", "Security Scan", "Red Team Scan", "Burden of Proof Protocol", "Self-Check Protocol")]
    assert order == sorted(order)
