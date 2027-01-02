"""Small things that go wrong only on macOS or Windows, held here on Linux too."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agentcortex" / "tools"))

import _yaml_loader as loader  # noqa: E402
import append_chain_entry as chain  # noqa: E402


def test_no_head_with_a_negative_count() -> None:
    """`head -n -1` is GNU only; on macOS it ended validate.sh without a summary (backlog #153)."""
    names = subprocess.run(["git", "ls-files", "*.sh", "*.sample"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout.split()
    bad = [n for n in names for t in (ROOT / n).read_text(encoding="utf-8").splitlines()
           if re.search(r"\bhead\s+(-n\s*-|-c\s*-)", t.split(" # ")[0].split("  # ")[0])]
    assert names and not bad, bad


def test_a_chain_line_ends_the_same_on_windows(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    flags: list[int] = []
    real = os.open
    binary = getattr(os, "O_BINARY", 1 << 30)
    monkeypatch.setattr(os, "O_BINARY", binary, raising=False)

    def spy(path: str, how: int, *more: int) -> int:
        flags.append(how)
        return real(path, how if sys.platform == "win32" else how & ~binary, *more)

    monkeypatch.setattr(chain.os, "open", spy)
    chain.append_chained(tmp_path / "INDEX.jsonl", {"a": 1})
    assert any(f & binary for f in flags)
    assert b"\r" not in (tmp_path / "INDEX.jsonl").read_bytes()


@pytest.mark.parametrize("name, text", [("a.yaml", "a: 1\n"), ("a.json", '{"a": 1}')])
def test_a_file_with_a_bom_is_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, text: str) -> None:
    monkeypatch.setitem(sys.modules, "yaml", None)
    (tmp_path / name).write_bytes(b"\xef\xbb\xbf" + text.encode())
    assert loader.load_data(tmp_path / name) == {"a": 1}
