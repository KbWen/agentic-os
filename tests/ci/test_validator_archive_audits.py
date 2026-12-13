"""Behaviour of the four archived-markdown audits in validate.sh.

Each audit runs as one process over all files. This pins which files each one
scans, how it reads them and what counts as a violation, on one planted archive:

- Phase Summary: archive root only; ship-history / lessons archives ignored.
- Gate completeness (M7): recursive; a ship PASS needs plan and implement PASS.
- Receipt schema: recursive; at most one violation per file, Verdict first.
- Relative links (M8): two levels deep; needs Python.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DEPLOY_SH = ROOT / ".agentcortex" / "bin" / "deploy.sh"

# bash discovery (mirror test_validator_false_positives.py -- avoid the WindowsApps stub).
_git_path = shutil.which("git")
_git_root = Path(_git_path).parent.parent if _git_path else None
_bash_candidates = [
    str(_git_root / "bin" / "bash.exe") if _git_root else None,
    str(_git_root / "usr" / "bin" / "bash.exe") if _git_root else None,
    r"C:\Program Files\Git\bin\bash.exe",
    r"C:\Program Files\Git\usr\bin\bash.exe",
    shutil.which("bash"),
]
bash = next(
    (c for c in _bash_candidates if c and "WindowsApps" not in c and Path(c).exists()),
    None,
)

pytestmark = [
    pytest.mark.slow,
    pytest.mark.skipif(bash is None, reason="bash not available"),
]

SUMMARY = ["## Phase Summary", "", "- did the work", ""]
ALL_GATES = [
    "- Gate: plan | Verdict: PASS | Classification: feature",
    "- Gate: implement | Verdict: PASS | Classification: feature",
    "- Gate: ship | Verdict: PASS | Classification: feature",
]
SHIP_ONLY = ["- Gate: ship | Verdict: PASS | Classification: feature"]


def _log(classification: str | None, summary: list[str], gates: list[str]) -> list[str]:
    head = ["# Work Log", ""]
    if classification is not None:
        head += [classification, ""]
    return head + summary + ["## Gate Evidence", ""] + gates


FEATURE = "- Classification: `feature`"

# name (relative to archive/) -> lines
PLANTED: dict[str, list[str]] = {
    "clean.md": _log(FEATURE, SUMMARY, ALL_GATES),
    # Phase Summary violations
    "no-summary.md": _log(FEATURE, [], ALL_GATES),
    "none-summary.md": _log(FEATURE, ["## Phase Summary", "", "none", ""], ALL_GATES),
    "name with space.md": _log(FEATURE, [], ALL_GATES),
    # A second heading is skipped: it neither ends the body nor counts as body.
    "two-headings.md": _log(FEATURE, ["## Phase Summary", "", "## Phase Summary", "- real", ""], ALL_GATES),
    "two-headings-empty.md": _log(FEATURE, ["## Phase Summary", "## Phase Summary", ""], ALL_GATES),
    # Blank and indented lines are not content.
    "blank-summary.md": _log(FEATURE, ["## Phase Summary", "   ", "\t", "  none  ", ""], ALL_GATES),
    # tiny-fix is skipped by both classification readers
    "tiny.md": _log("- Classification: `tiny-fix`", [], SHIP_ONLY),
    "tiny-bold.md": _log("- **Classification**: tiny-fix", [], SHIP_ONLY),
    # ... but only the gate audit reads the key case-insensitively
    "tiny-lowercase.md": _log("- classification: tiny-fix", [], SHIP_ONLY),
    # Gate completeness
    "no-plan.md": _log(FEATURE, SUMMARY, [ALL_GATES[1], ALL_GATES[2]]),
    "no-implement-any-case.md": _log(
        FEATURE, SUMMARY,
        ["- gate: PLAN | verdict: pass | classification: x", "- GATE: SHIP | VERDICT: pass | CLASSIFICATION: x"],
    ),
    "not-shipped.md": _log(FEATURE, SUMMARY, ["- Gate: ship | Verdict: FAIL | Classification: feature"]),
    # Receipt schema: one violation per file, the first bad line decides
    "no-verdict.md": _log(
        FEATURE, SUMMARY,
        ["- Gate: plan | Classification: feature", "- Gate: implement | Verdict: PASS"],
    ),
    "no-class.md": _log(FEATURE, SUMMARY, ["- Gate : plan | Verdict: PASS"]),
    "neither.md": _log(FEATURE, SUMMARY, ["- Gate: plan | Timestamp: x"]),
    # Name filters of the Phase Summary audit
    "ship-history-x.md": ["# Ship History", ""],
    "global-lessons-archive-x.md": ["# Lessons", ""],
    # Depth: fragments are not Work Logs, but the recursive audits read them
    "work/fragment.md": _log(
        FEATURE, [], SHIP_ONLY + ["- Gate: review | Verdict: PASS"],
    ) + ["", "[gone](missing-in-work.md)"],
    "a/b/deep.md": ["[gone](missing-deep.md)"],
    "links.md": _log(FEATURE, SUMMARY, ALL_GATES) + [
        "",
        "[one](missing-one.md) [two](../missing-two.md#part)",
        "[web](https://example.com/x.md) [anchor](#here) [ok](clean.md) [part](clean.md#here)",
    ],
}
CRLF_PLANTED: dict[str, list[str]] = {
    "crlf.md": _log(FEATURE, ["## Phase Summary", "", "none", ""], SHIP_ONLY),
    "crlf-tiny.md": _log("- Classification: `tiny-fix`", [], SHIP_ONLY),
}


@pytest.fixture(scope="module")
def output() -> str:
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        deploy = subprocess.run(
            [bash, str(DEPLOY_SH), str(target)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(ROOT),
        )
        assert deploy.returncode == 0, f"deploy failed:\n{deploy.stderr}"
        archive = target / ".agentcortex" / "context" / "archive"
        for planted, eol in ((PLANTED, "\n"), (CRLF_PLANTED, "\r\n")):
            for name, lines in planted.items():
                path = archive / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((eol.join(lines) + eol).encode("utf-8"))
        (archive / "empty.md").write_bytes(b"")
        proc = subprocess.run(
            [bash, str(target / ".agentcortex" / "bin" / "validate.sh")],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(target),
        )
        out = proc.stdout + proc.stderr
        assert re.search(r"Summary:\s*pass=\d+", out), f"validate.sh did not finish:\n{out[-2000:]}"
        return out


def _listed(output: str, prefix: str) -> list[str]:
    return sorted(
        line[len(prefix):] for line in output.splitlines() if line.startswith(prefix)
    )


def _count(output: str, message: str) -> int:
    match = re.search(rf"\[WARN\] {re.escape(message)}[^\n]*?: (\d+)", output)
    assert match, f"no WARN {message!r} in:\n{output[-3000:]}"
    return int(match.group(1))


def test_phase_summary_audit(output: str) -> None:
    expected = sorted(
        f".agentcortex/context/archive/{name}"
        for name in (
            "blank-summary.md", "crlf.md", "empty.md", "name with space.md", "no-summary.md",
            "none-summary.md", "tiny-lowercase.md", "two-headings-empty.md",
        )
    )
    assert _listed(output, "  empty Phase Summary: ") == expected
    assert _count(output, "archived Work Logs with empty Phase Summary") == len(expected)


def test_gate_completeness_audit(output: str) -> None:
    expected = sorted(
        f".agentcortex/context/archive/{name}"
        for name in ("crlf.md", "no-implement-any-case.md", "no-plan.md", "work/fragment.md")
    )
    assert _listed(output, "  archived gate bypass: ") == expected
    assert _count(output, "archived Work Logs with ship receipt but missing") == len(expected)


def test_receipt_schema_audit(output: str) -> None:
    assert _listed(output, "  malformed gate receipt (missing Verdict:) in ") == [
        "neither.md", "no-verdict.md",
    ]
    assert _listed(output, "  malformed gate receipt (missing Classification:) in ") == [
        "fragment.md", "no-class.md",
    ]
    assert _count(output, "archived Work Log gate receipts missing required fields") == 4


def test_relative_link_audit(output: str) -> None:
    # links.md has two broken links, work/fragment.md one; a/b/deep.md is too deep.
    assert _count(output, "archived markdown files contain broken relative links") == 3
    listed = _listed(output, "  broken relative link in ")
    assert listed, "no broken link was listed"
    # On Windows the list is cut short: `printf %b` reads the `\c` of
    # `...\context\...` as "stop printing". Only the count is reliable there.
    if sys.platform != "win32":
        targets = sorted(line.rsplit(": ", 1)[1] for line in listed)
        assert targets == ["../missing-two.md#part", "missing-in-work.md", "missing-one.md"]
