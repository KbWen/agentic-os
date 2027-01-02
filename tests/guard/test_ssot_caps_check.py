"""check_ssot_caps.py: an advisory on the size of the state file, never a failure."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parents[2] / ".agentcortex/tools/check_ssot_caps.py"


def run(path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(TOOL), "--path", str(path)], capture_output=True, text=True, encoding="utf-8")


def test_over_20_kb_warns_and_exits_zero(tmp_path: Path) -> None:
    state = tmp_path / "current_state.md"
    state.write_text("x" * (20 * 1024 + 1), encoding="utf-8")
    done = run(state)
    assert done.returncode == 0 and "WARN: current_state.md is 20481 bytes" in done.stdout


def test_at_the_limit_is_ok(tmp_path: Path) -> None:
    state = tmp_path / "current_state.md"
    state.write_text("x" * (20 * 1024), encoding="utf-8")
    done = run(state)
    assert done.returncode == 0 and "OK" in done.stdout and "WARN" not in done.stdout


def test_a_missing_file_is_silent(tmp_path: Path) -> None:
    done = run(tmp_path / "none.md")
    assert done.returncode == 0 and done.stdout == ""
