from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import pytest
from pathlib import Path

from test_helpers import sanitize_deployed_ssot

ROOT = Path(__file__).resolve().parents[2]


def run_process(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)


# The utilities the shipped shell scripts need at startup (deploy.sh calls
# `dirname` on line 4 and `mktemp` on line 549). Mirrors the acceptance probe in
# .agentcortex/bin/deploy.ps1 — see has_bash_launcher for why --version is not
# a sufficient test.
BASH_LAUNCHER_PROBE = "command -v dirname >/dev/null 2>&1 && command -v mktemp >/dev/null 2>&1"


def has_bash_launcher(candidates: list[str] | None = None) -> bool:
    """True when a bash that can actually run the shipped shell scripts exists.

    Two candidate classes answer `bash --version` with exit 0 yet cannot run
    deploy.sh: a WindowsApps `bash.exe` (a WSL placeholder when no distro is
    installed) and a bare `<git>/usr/bin/bash.exe` (no /usr/bin on PATH, so
    `dirname` and `mktemp` do not resolve). A broken app-execution alias can also
    fail at process start, raising OSError. This function is evaluated at import
    time by `skipUnless` decorators here and in test_backlog_validation.py, so an
    uncaught raise aborts collection for both modules instead of skipping one
    candidate.
    """
    if candidates is None:
        candidates = []
        which_bash = shutil.which("bash")
        if which_bash:
            candidates.append(which_bash)
        candidates.extend(
            [
                "C:/Program Files/Git/bin/bash.exe",
                "C:/Program Files/Git/usr/bin/bash.exe",
                "C:/Program Files (x86)/Git/bin/bash.exe",
            ]
        )
    for candidate in candidates:
        if not candidate or "WindowsApps" in candidate:
            continue
        if not Path(candidate).is_file():
            continue
        try:
            probe = subprocess.run(
                [candidate, "-c", BASH_LAUNCHER_PROBE],
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
        except OSError:
            continue
        if probe.returncode == 0:
            return True
    return False


def run_deploy(target: Path) -> subprocess.CompletedProcess[str]:
    if os.name == "nt":
        return run_process(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / ".agentcortex/bin/deploy.ps1"), str(target)],
            ROOT,
        )
    return run_process(["bash", str(ROOT / ".agentcortex/bin/deploy.sh"), str(target)], ROOT)


def run_validate(target: Path) -> subprocess.CompletedProcess[str]:
    if os.name == "nt":
        return run_process(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(target / ".agentcortex/bin/validate.ps1")],
            target,
        )
    return run_process(["bash", str(target / ".agentcortex/bin/validate.sh")], target)


def init_git_repo(target: Path) -> None:
    init_git = run_process(["git", "init"], target)
    if init_git.returncode != 0:
        raise AssertionError(init_git.stderr or init_git.stdout)
    add_all = run_process(["git", "add", "-A"], target)
    if add_all.returncode != 0:
        raise AssertionError(add_all.stderr or add_all.stdout)


# Each test spawns a full validate.sh run (~40s each) — fidelity by design.
pytestmark = pytest.mark.slow


@unittest.skipUnless(has_bash_launcher(), "bash launcher unavailable for deploy smoke")
class SSOTCompletenessTests(unittest.TestCase):
    def test_specs_and_adrs_are_guarded_without_a_list(self) -> None:
        """ADR-015: nobody lists them by hand, an old list stays valid, a deleted one fails."""
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            deploy = run_deploy(target)
            self.assertEqual(deploy.returncode, 0, deploy.stderr or deploy.stdout)
            sanitize_deployed_ssot(target)
            (target / "docs/specs").mkdir(parents=True, exist_ok=True)
            (target / "docs/adr").mkdir(parents=True, exist_ok=True)
            head = "---\nstatus: {}\ntitle: {}\n---\n\n# {}\n"
            (target / "docs/specs/orders.md").write_text(head.format("shipped", "Orders", "Orders"), encoding="utf-8")
            (target / "docs/adr/ADR-001-store.md").write_text(head.format("accepted", "Store", "Store"), encoding="utf-8")
            init_git_repo(target)
            commit = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "start"]
            self.assertEqual(run_process(commit, target).returncode, 0)

            validate = run_validate(target)
            self.assertEqual(validate.returncode, 0, validate.stdout)
            self.assertIn("[PASS] specs and ADRs are there and can be found", validate.stdout)

            ssot = target / ".agentcortex/context/current_state.md"
            old = ssot.read_text(encoding="utf-8") + "\n## Ship History\n\n### Ship-a-2026-01-01\n- Shipped: orders\n"
            ssot.write_text(old, encoding="utf-8")
            (target / "docs/specs/orders.md").unlink()
            validate = run_validate(target)
            self.assertNotEqual(validate.returncode, 0, validate.stdout)
            self.assertIn("FAIL: docs/specs/orders.md", validate.stdout)
            self.assertIn("still holds lists that now come from the files", validate.stdout)

    def test_backlog_exists_but_ssot_says_none_fails(self) -> None:
        """Backlog file exists on disk but SSoT Active Backlog is 'none' → validator must fail."""
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            deploy = run_deploy(target)
            self.assertEqual(deploy.returncode, 0, deploy.stderr or deploy.stdout)
            sanitize_deployed_ssot(target)
            init_git_repo(target)

            (target / "docs/specs").mkdir(parents=True, exist_ok=True)
            (target / "docs/specs/_product-backlog.md").write_text(
                "# Product Backlog\n",
                encoding="utf-8",
            )

            validate = run_validate(target)
            self.assertNotEqual(validate.returncode, 0, validate.stdout)
            self.assertIn("Active Backlog consistency", validate.stdout)

    def test_phantom_backlog_ref_fails(self) -> None:
        """SSoT Active Backlog references a file that does not exist on disk → validator must fail."""
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            deploy = run_deploy(target)
            self.assertEqual(deploy.returncode, 0, deploy.stderr or deploy.stdout)
            sanitize_deployed_ssot(target)
            init_git_repo(target)

            ssot = target / ".agentcortex" / "context" / "current_state.md"
            content = ssot.read_text(encoding="utf-8")
            content = re.sub(
                r'(\*\*Active Backlog\*\*:)\s*none',
                r'\1 `docs/specs/_product-backlog.md`',
                content,
            )
            ssot.write_text(content, encoding="utf-8")

            validate = run_validate(target)
            self.assertNotEqual(validate.returncode, 0, validate.stdout)
            self.assertIn("does not exist", validate.stdout)

    def test_backlog_path_value_mismatch_fails(self) -> None:
        """Backlog file exists but SSoT Active Backlog references a different path → validator must fail."""
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            deploy = run_deploy(target)
            self.assertEqual(deploy.returncode, 0, deploy.stderr or deploy.stdout)
            sanitize_deployed_ssot(target)
            init_git_repo(target)

            # Create the actual backlog file at the canonical path
            (target / "docs/specs").mkdir(parents=True, exist_ok=True)
            (target / "docs/specs/_product-backlog.md").write_text(
                "# Product Backlog\n",
                encoding="utf-8",
            )
            # Also create the wrong-path file so the phantom check doesn't fire
            (target / "docs/specs/wrong-backlog.md").write_text(
                "# Wrong Backlog\n",
                encoding="utf-8",
            )

            # Point SSoT to the wrong path
            ssot = target / ".agentcortex" / "context" / "current_state.md"
            content = ssot.read_text(encoding="utf-8")
            content = re.sub(
                r'(\*\*Active Backlog\*\*:)\s*none',
                r'\1 `docs/specs/wrong-backlog.md`',
                content,
            )
            ssot.write_text(content, encoding="utf-8")

            validate = run_validate(target)
            self.assertNotEqual(validate.returncode, 0, validate.stdout)
            self.assertIn("actual backlog", validate.stdout)

    def test_clean_state_passes(self) -> None:
        """Clean deploy with sanitized SSoT → validator must pass (baseline)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            target = Path(tmpdir)
            deploy = run_deploy(target)
            self.assertEqual(deploy.returncode, 0, deploy.stderr or deploy.stdout)
            sanitize_deployed_ssot(target)
            init_git_repo(target)

            validate = run_validate(target)
            self.assertEqual(validate.returncode, 0, validate.stderr or validate.stdout)


class BashLauncherProbeTests(unittest.TestCase):
    """has_bash_launcher is evaluated at import time by skipUnless decorators in
    this module and in test_backlog_validation.py. A candidate that cannot be
    started, or that starts but cannot run the shipped scripts, must be skipped
    — never propagated as a collection error, never accepted."""

    @staticmethod
    def _touch(directory: str, name: str) -> str:
        path = Path(directory) / name
        path.write_bytes(b"")
        return str(path)

    def test_process_start_failure_falls_through_to_next_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            broken = self._touch(tmpdir, "broken-alias.exe")
            usable = self._touch(tmpdir, "real-bash.exe")
            probed: list[str] = []

            def fake_run(args, **kwargs):  # noqa: ANN001, ANN003 - test double
                probed.append(args[0])
                if args[0] == broken:
                    # The WindowsApps alias signature: OSError at process start.
                    raise OSError(1312, "A specified logon session does not exist")
                return subprocess.CompletedProcess(args, 0, "", "")

            with mock.patch.object(subprocess, "run", side_effect=fake_run):
                self.assertTrue(has_bash_launcher([broken, usable]))
            self.assertEqual(probed, [broken, usable], "search must continue past the raising candidate")

    def test_windowsapps_alias_is_never_started(self) -> None:
        alias = "C:/Users/x/AppData/Local/Microsoft/WindowsApps/bash.exe"
        with mock.patch.object(subprocess, "run") as runner:
            self.assertFalse(has_bash_launcher([alias]))
        runner.assert_not_called()

    def test_launcher_without_coreutils_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bare = self._touch(tmpdir, "bare-bash.exe")
            probes: list[list[str]] = []

            def fake_run(args, **kwargs):  # noqa: ANN001, ANN003 - test double
                probes.append(list(args))
                # A bare <git>/usr/bin/bash.exe: bash runs, coreutils do not.
                return subprocess.CompletedProcess(args, 127, "", "dirname: command not found")

            with mock.patch.object(subprocess, "run", side_effect=fake_run):
                self.assertFalse(has_bash_launcher([bare]))
            self.assertEqual(probes, [[bare, "-c", BASH_LAUNCHER_PROBE]])

    def test_all_candidates_failing_returns_false(self) -> None:
        self.assertFalse(has_bash_launcher([]))
        self.assertFalse(has_bash_launcher(["", "C:/nonexistent/bash.exe"]))


if __name__ == "__main__":
    unittest.main()
