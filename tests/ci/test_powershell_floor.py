"""The `.ps1` files an adopter gets run under Windows PowerShell 5.1, which the hook tries first (#184)."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "tests/ci/fixtures/deploy_manifest_golden.txt"
SHIPPED = [line.split()[1] for line in GOLDEN.read_text(encoding="utf-8").splitlines() if line.endswith(".ps1")]
powershell = shutil.which("powershell")


def test_five_scripts_are_shipped() -> None:
    assert len(SHIPPED) == 5, SHIPPED


@pytest.mark.parametrize("rel", SHIPPED)
def test_it_names_the_version_it_needs(rel: str) -> None:
    lines = (ROOT / rel).read_text(encoding="utf-8-sig").splitlines()[:2]
    assert "#requires -Version 5.1" in lines, f"{rel}: an older PowerShell would fail somewhere in the middle"


@pytest.mark.parametrize("rel", SHIPPED)
@pytest.mark.skipif(powershell is None, reason="Windows PowerShell 5.1 exists on Windows only")
def test_windows_powershell_can_parse_it(rel: str) -> None:
    script = ("$e = $null; $t = $null; [void][System.Management.Automation.Language.Parser]::ParseFile("
              f"'{ROOT / rel}', [ref]$t, [ref]$e); $e | ForEach-Object {{ $_.ToString() }}; exit $e.Count")
    done = subprocess.run([powershell, "-NoProfile", "-Command", script], capture_output=True, encoding="utf-8", errors="replace", timeout=60)
    assert done.returncode == 0, done.stdout + done.stderr
