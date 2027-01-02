"""`/handoff` is for handing over and `/ship` does a missing review or test itself.

spec_ref: docs/specs/slimmer-flow.md Rules 1 to 5 and 9 (ADR-012). What the AI does with these texts was
measured in the trial of that spec; here only their agreement with each other is held.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def test_no_text_asks_for_a_handoff_before_ship() -> None:
    files = ["AGENTS.md", "CONTRIBUTING.md", "README.md", "docs/README_zh-TW.md", "docs/INSTALL.md", "docs/reference.md", *(
        p.relative_to(ROOT).as_posix()
        for folder in (".agent/rules", ".agent/workflows", ".claude", ".agentcortex/docs", ".agentcortex/templates")
        for p in (ROOT / folder).rglob("*.md"))]
    old = re.compile(r"(?i)handoff`? ?(→|->|\+) ?`?/?ship|TESTED ?(→|->) ?`?HANDEDOFF|handoff_ok|before `?/ship`?, you must have a|`/handoff` \(required|(?<!not )require[sd]? `/handoff`")
    found = [f"{f}: {m.group(0)}" for f in files for m in [old.search(read(f))] if m]
    assert not found, found


def test_ship_does_the_missing_review_and_test() -> None:
    text = section(read(".agent/workflows/ship.md"), "## Finish What Is Missing (before the gate)")
    assert "`feature`, `architecture-change`, `hotfix`" in text
    for clause in ("Do not refuse", "`review.md`, then `test.md`", "each by its own rules and with its own receipt",
                   "A step that did not take place gets no PASS", "Review the fix too (`review.md §What Blocks`), and show it in the closing message.",
                   "would change a rule of the spec, or give the user something the spec does not say: stop and ask first",
                   "a review or test that had already failed, with no new implement PASS after it"):
        assert clause in text, clause
    assert "(`/ship`: after `ship.md §Finish What Is Missing`)" in read(".agent/rules/workflow-rules.md")
    assert read(".agent/workflows/ship.md").index("## Finish What Is Missing") < read(".agent/workflows/ship.md").index("## Entry Conditions (HARD)")


def test_ship_took_over_what_the_handoff_checked() -> None:
    """The three duties that left the ship path with the handoff: H3, H12 and H14 of the list."""
    entry = section(read(".agent/workflows/ship.md"), "## Entry Conditions (HARD)")
    assert "at least one document, one code file and the Work Log" in entry
    assert "is approved, not `draft`" in entry
    assert "Nothing stays behind: every file in `git status --porcelain`" in entry
    assert "No unresolved CRITICAL/HIGH security findings" in entry
    assert "Its text: context, scope, validation, risks, questions for the reviewer" in read(".agent/workflows/ship.md")


def test_every_duty_has_a_place() -> None:
    text = read("docs/reviews/2026-12-23-slimmer-flow-duties.md")
    for letter, last in (("H", 18), ("S", 34), ("R", 16)):
        rows = [int(n) for n in re.findall(rf"(?m)^\| {letter}(\d+) \|", text)]
        assert rows == list(range(1, last + 1)), letter
    assert "**Dropped: none.**" in text


def test_raw_notes_live_until_their_last_feature_ships() -> None:
    """Backlog #248: `/ship` kept them, `/spec-intake` deleted them after the first spec."""
    intake, ship = read(".agent/workflows/spec-intake.md"), read(".agent/when/backlog.md").split("## In `/ship`", 1)[1]
    assert "`_raw-intake*.md` exists: `.agent/when/backlog.md`" in read(".agent/workflows/ship.md")
    assert "**Keep it until the last feature from it has shipped.**" in intake
    assert "`_raw-intake.md` MUST be deleted" not in intake
    assert "Delete such a file when ALL features from it are `Shipped` or `Cancelled`" in ship


def test_ship_alone_approves_no_spec_the_user_never_saw() -> None:
    """Trial of v1.12.0: with the old text and with the new one, Sonnet took a typed /ship as the OK on an unseen draft."""
    assert "a `draft` not approved before is approved by `/ship` only if the user was shown it in this conversation" in read(".agent/workflows/ship.md")


def test_an_ok_settles_a_question() -> None:
    assert 'a plain "OK" takes it, and you do not ask it again' in read("AGENTS.md")


def test_new_rules_in_a_shipped_spec_wait_for_the_ok_under_bootstrap() -> None:
    """A Haiku session wrote new rules into the shipped spec of the topic, left `shipped` there and passed the plan gate."""
    plan = (ROOT / ".agent/workflows/plan.md").read_text(encoding="utf-8")
    assert "or a `shipped` one whose rules this task changed and the user has not approved (set it back to `draft`): `missing: [spec approval]`: show the spec and end the turn" in plan
    bootstrap = (ROOT / ".agent/workflows/bootstrap.md").read_text(encoding="utf-8")
    assert "New rules in a `shipped` spec make it a `draft` again: show it and wait for the OK before code." in bootstrap
    # not in AGENTS.md: a plain request then left its built spec at `draft` after the commit
    assert "is a `draft` again" not in (ROOT / "AGENTS.md").read_text(encoding="utf-8")
