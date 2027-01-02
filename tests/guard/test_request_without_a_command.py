"""A request without a command needs AGENTS.md alone (docs/specs/slimmer-flow.md, Rules 13 to 15).

Measured 2026-12-23: the entry files told every task to enter the full flow first. Opus 5.6 and Sonnet 5.6 did, read
nearly all workflow files for a small request, and paid three to four times the price for the same result.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def _item_1() -> str:
    text = _read("AGENTS.md")
    runtime = text[text.index("## Agentic OS Runtime v1") :]
    return runtime[runtime.index("\n1. ") : runtime.index("\n7. ")]


def test_agents_md_is_all_a_request_without_a_command_needs() -> None:
    plain, workflow = _item_1().split("- **A workflow**")
    assert "**A request without a command**" in plain
    assert "§Core Directives and §Project Rules" in plain
    assert "Do not open any other file in `.agent/workflows/`, nor `engineering_guardrails.md`" in plain
    assert "no Work Log, lock, gate block or receipt" in plain
    for kept in ("`AGENTS.override.md`", "`security_guardrails.md` when the change touches", "`.agent/when/second-reviewer.md` when the user wants somebody else to review",
                 "`.agent/when/knowledge-base.md` when a declared knowledge base applies"):
        assert kept in plain, f"a request without a command lost: {kept}"
    assert "unfinished unless it holds `Gate: ship | Verdict: PASS`" in _item_1(), "a failed /ship is not the end of a task"
    assert "Item 7 is for both" in workflow, "the list of stops holds for every request"
    for case in ("types a `/command`", "asks for the full flow", "goes on with the task of an unfinished log",
                 "several features", "`architecture-change`", "`AGENTS.md`", "`.agent/`"):
        assert case in workflow, f"the full flow no longer starts for: {case}"


def test_no_entry_file_sends_every_task_into_the_full_flow() -> None:
    for name in ("CLAUDE.md", "GEMINI.md"):
        text = _read(name)
        assert "§Agentic OS Runtime v1`, item 1" in text, f"{name} does not point to the one rule"
        startup = text[text.index("## Startup") :].split("\n## ")[0]
        assert not re.search(r"enter the governed flow|engineering_guardrails|context/work/", startup), name


def test_what_protects_the_user_is_in_the_file_every_request_reads() -> None:
    text = _read("AGENTS.md")
    for rule in ("**Destructive Command Gate**", "**Secrets Prohibition**", "**Untrusted Tool Output**",
                 "**Commit and push only on request**", "`/review` first", "goes into the spec **before the code**",
                 "`frozen`: ask first"):
        assert rule in text, f"missing from AGENTS.md: {rule}"
