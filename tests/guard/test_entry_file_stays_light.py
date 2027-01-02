"""`AGENTS.md` holds what every conversation needs; the rest is in `.agent/rules/workflow-rules.md`.

Spec: docs/specs/lighter-entry-file.md. `AGENTS.md` is read at the start of every session of every project that
installed the framework, so each line costs all of them, also for a one-line question.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RULES = ".agent/rules/workflow-rules.md"
ENTRY_CAP = 4300 * 4  # characters, about 4,300 tokens (Rule 1)
BOTH_CAP = 24753 + 400  # AGENTS.md of v1.10.0 plus 100 tokens (Rule 7)


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_the_entry_file_has_a_limit() -> None:
    size = len(read("AGENTS.md"))
    assert size <= ENTRY_CAP, (
        f"AGENTS.md has {size} characters, limit {ENTRY_CAP}. Every session of every adopter reads it. "
        f"A rule that only a /command needs belongs in {RULES}; else shorten something here in the same change."
    )


def test_the_full_flow_does_not_pay_for_it() -> None:
    assert len(read("AGENTS.md")) + len(read(RULES)) <= BOTH_CAP


@pytest.mark.parametrize("rel", ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".agent/workflows/bootstrap.md", ".agent/workflows/shared-contracts.md"])
def test_every_way_into_a_workflow_names_the_second_file(rel: str) -> None:
    """Every phase loads shared-contracts.md, so a session that starts at /implement or /ship is covered too."""
    assert RULES in read(rel)


def test_what_moved_is_in_one_file_only() -> None:
    lines = {l for l in read(RULES).splitlines() if l.strip() and not l.startswith("#")}
    assert not lines & set(read("AGENTS.md").splitlines())


def names(text: str) -> list[str]:
    """Headings, and the bold name that opens a rule."""
    return [n.strip() for n in re.findall(r"(?m)^#{2,3} (.+)$|^\s*(?:> )?(?:- |\d+\. )?\*\*(.+?)\*\*", text) for n in n if n]


def dangling(text: str) -> list[str]:
    found = []
    for file, name in re.findall(r"`?(AGENTS|workflow-rules)\.md`? ?§([A-Z][\w&/ .-]*\w)", text):
        known = names(read("AGENTS.md" if file == "AGENTS" else RULES))
        first = " ".join(re.split(r"(?<=\w)/", name)[0].split()[:2])
        if not any(n.startswith(first) for n in known):
            found.append(f"{file}.md §{name}")
    gone = [n for n in names(read(RULES)) if len(n.split()) > 1 and not any(k.startswith(n) for k in names(read("AGENTS.md")))]
    for name in gone:  # the same without "§": "per AGENTS.md Work Log Contract", "AGENTS.md#work-log-contract"
        plain = r"\W+".join(re.escape(w) for w in re.findall(r"\w+", name)[:3])
        if re.search(rf"AGENTS\.md\W{{1,4}}{plain}\b", text, re.I):
            found.append(f"AGENTS.md {name}")
    return found


def test_no_pointer_to_a_section_that_is_gone() -> None:
    listed = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.splitlines()
    live = [f for f in listed if (ROOT / f).is_file() and f != "tests/guard/test_entry_file_stays_light.py"
            and not f.startswith((".agentcortex/context/", "docs/specs/", "docs/reviews/", "docs/adr/", "docs/architecture/", "docs/audit/")) and f != "CHANGELOG.md"]
    assert len(live) > 80, "the file list is empty or cut short"
    gone = {f: d for f in live if (d := dangling((ROOT / f).read_text(encoding="utf-8", errors="ignore")))}
    assert not gone


def test_the_pointer_check_can_fail() -> None:
    assert dangling("see `AGENTS.md §Context Pruning`") and dangling("`AGENTS.md` §Multi-Person / Multi-Session Collaboration")
    assert dangling("# evidence chain (per AGENTS.md Work Log Contract)") and dangling("AGENTS.md#context-bound-confirmation")
    assert not dangling("see `workflow-rules.md §Context Pruning` and `AGENTS.md §Secrets Prohibition`")


@pytest.mark.parametrize("rel", [".agentcortex/bin/validate.sh", ".agentcortex/bin/validate.ps1", ".github/workflows/validate.yml"])
def test_the_validators_look_for_the_second_file(rel: str) -> None:
    """Without the file the Work Log, gate and lock rules are gone, and nothing else would say so."""
    text = read(rel)
    block = {"sh": r"worklog_contract_files=\((.*?)\n\)", "s1": r"\$worklogContractFiles = @\((.*?)\n\)",
             "ml": r"critical = \[(.*?)\]"}[rel[-2:]]
    assert RULES in re.search(block, text, re.S).group(1)
