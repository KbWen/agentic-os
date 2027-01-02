"""Guard contracts for #262 (handoff decision continuity + resume prompt) and
#265 (defer `Gate: ship | Verdict: PASS` until after post-sync re-test).

spec_ref: docs/specs/slimmer-flow.md Part 2 (#262, owner-approved 2026-12-23)
and docs/specs/_product-backlog.md (#262, #265).
"""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def check_handoff_continuity(handoff_text: str) -> list[str]:
    problems: list[str] = []
    phase_v = _section(handoff_text, "## 1a. Phase Verification")
    for clause in (
        "**User decisions at handoff**",
        "counts as their approval",
        "engineering_guardrails.md §4.2",
        "including a `frozen` spec",
        "(changed <date>: <who decided>)",
        "if no spec exists yet, record it verbatim in `## Decisions` and `## Resume`",
        "anything the AI infers remains an open question",
    ):
        if clause not in phase_v:
            problems.append(f"handoff §1a missing: {clause}")
    if phase_v.index("**User decisions at handoff**") > phase_v.index("**Uncommitted WIP guard**"):
        problems.append("handoff §1a: user decisions must update the spec before committing WIP")

    blocks = _section(handoff_text, "## 3. Required Output Blocks")
    if "Next prompt" not in blocks or ".agentcortex/context/work/<worklog-key>.md §Resume." not in blocks:
        problems.append("handoff §3 Layer 1 missing copy-pasteable Next prompt pointing to §Resume")

    compaction = _section(handoff_text, "## 6. Work Log Compaction Trigger")
    if "shifts `../` links deeper" not in compaction:
        problems.append("handoff §6 missing relative-link depth hazard warning for archive/work/")
    return problems


def check_ship_deferred_pass_receipt(ship_text: str) -> list[str]:
    problems: list[str] = []
    gate = _section(ship_text, "## Gate Engine")
    if "Gate: ship | Verdict: FAIL" not in gate:
        problems.append("ship Gate Engine must record Verdict: FAIL when verdict: fail")
    if "Do not write `Gate: ship | Verdict: PASS` here." not in gate:
        problems.append("ship Gate Engine must explicitly defer Gate: ship | Verdict: PASS")
    if "Verdict: <PASS|FAIL>" in gate:
        problems.append("ship Gate Engine still writes PASS before sync and re-test")

    skill_checks = _section(ship_text, "## Skill-Aware Ship Checks")
    if "the run itself must exit 0 AND `record_test_run.py check` must report zero `WARN:`/`FAIL:` lines" not in skill_checks:
        problems.append("ship Pre-merge step 3 must require run exit 0 and zero WARN/FAIL from check before PASS receipt exists")
    if "else append `Gate: ship | Verdict: FAIL` and STOP" not in skill_checks:
        problems.append("ship Pre-merge step 3 must write Verdict: FAIL and STOP on failed re-test")
    if "Once this passes, append `- Gate: ship | Verdict: PASS" not in skill_checks:
        problems.append("ship Pre-merge step 3 must append Verdict: PASS only after post-sync re-test passes")
    return problems


def test_handoff_decision_continuity_and_resume_prompt() -> None:
    assert check_handoff_continuity(_read(".agent/workflows/handoff.md")) == []


def test_ship_defers_pass_receipt_until_post_sync_retest() -> None:
    assert check_ship_deferred_pass_receipt(_read(".agent/workflows/ship.md")) == []


@pytest.mark.parametrize(
    "old, new",
    [
        ("including a `frozen` spec", "for draft specs only"),
        ("engineering_guardrails.md §4.2", "local convention"),
        ("if no spec exists yet, record it verbatim in `## Decisions` and `## Resume`", "skip if no spec exists"),
        ("anything the AI infers remains an open question", "infer missing details"),
        (".agentcortex/context/work/<worklog-key>.md §Resume.", "the repo"),
        ("shifts `../` links deeper", "keeps links working"),
    ],
)
def test_handoff_guard_kills_mutants(old: str, new: str) -> None:
    text = _read(".agent/workflows/handoff.md")
    assert old in text
    assert check_handoff_continuity(text.replace(old, new, 1)) != []


@pytest.mark.parametrize(
    "old, new",
    [
        ("Do not write `Gate: ship | Verdict: PASS` here.", "Write PASS immediately."),
        ("the run itself must exit 0 AND `record_test_run.py check` must report zero `WARN:`/`FAIL:` lines", "its `check` must then exit 0"),
        ("else append `Gate: ship | Verdict: FAIL` and STOP", "else continue"),
        ("Once this passes, append `- Gate: ship | Verdict: PASS", "Then archive"),
    ],
)
def test_ship_guard_kills_mutants(old: str, new: str) -> None:
    text = _read(".agent/workflows/ship.md")
    assert old in text
    assert check_ship_deferred_pass_receipt(text.replace(old, new, 1)) != []
