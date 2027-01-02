"""Backlog #142: a project hears that its protection is off or old; nobody is told twice after a "no"."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / ".agentcortex/tools/check_protection.py"
SAMPLE = ".githooks/pre-commit.guard-ssot.sample"


def git(where: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=where, check=True, capture_output=True)


def install(where: Path, files: str = "1.14.0", manifest: str = "1.14.0") -> Path:
    (where / ".githooks").mkdir(parents=True)
    shutil.copy(ROOT / SAMPLE, where / SAMPLE)
    (where / ".agentcortex/bin").mkdir(parents=True)
    (where / ".agentcortex/bin/deploy.sh").write_text(f'ACX_VERSION="{files}"\n', encoding="utf-8")
    (where / ".agentcortex-manifest").write_text(f"# x\nversion: {manifest}\n---\n", encoding="utf-8")
    return where


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    return install(tmp_path)


def say(where: Path, **env: str) -> str:
    clean = {k: v for k, v in os.environ.items() if k != "CI"}
    done = subprocess.run([sys.executable, str(TOOL), "--root", str(where)], capture_output=True, encoding="utf-8", env={**clean, **env})
    assert done.returncode == 0 and not done.stderr, done.stderr
    return done.stdout


def turn_on(where: Path, prefix: str = "") -> None:
    shutil.copy(where / SAMPLE, where / ".githooks/pre-commit")
    git(where, "config", "core.hooksPath", prefix + ".githooks")


def test_a_hook_that_is_off_is_named_until_the_user_says_no(project: Path) -> None:
    out = say(project)
    assert out.startswith("WARN: the pre-commit hook is off") and "core.hooksPath .githooks" in out
    assert "WARN" not in say(project, CI="true"), "the hook belongs to a clone, not to CI"
    git(project, "config", "acx.hook", "off")
    assert "WARN" not in say(project)


def test_a_hook_that_is_on_is_quiet_and_an_old_copy_is_named(project: Path) -> None:
    turn_on(project)
    assert "protection OK" in say(project)
    hook = project / ".githooks/pre-commit"
    hook.write_bytes(hook.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert "protection OK" in say(project), "line ends are no difference"
    hook.write_text("# pre-commit.guard-ssot.sample\n# an older one\n", encoding="utf-8")
    assert "not the one of this version" in say(project)


@pytest.mark.parametrize("name", [".husky/pre-commit", "lefthook.yml", ".pre-commit-config.yaml"])
def test_our_check_in_a_hook_manager_counts(project: Path, name: str) -> None:
    (project / name).parent.mkdir(exist_ok=True)
    (project / name).write_text("python .agentcortex/tools/scan_credentials.py --staged\n", encoding="utf-8")
    assert "protection OK" in say(project)


def test_a_hook_of_the_users_own_is_not_called_off(project: Path) -> None:
    (project / ".git/hooks").mkdir(exist_ok=True)
    (project / ".git/hooks/pre-commit").write_text("#!/bin/sh\nnpm test\n", encoding="utf-8")
    assert "is not ours and runs none of our checks" in say(project)


def test_a_package_in_a_bigger_repository(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    package = install(tmp_path / "apps/web")
    assert "core.hooksPath apps/web/.githooks" in say(package)
    turn_on(package, "apps/web/")
    assert "protection OK" in say(package)


def test_an_update_that_stopped_halfway_is_named_in_ci_too(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    install(tmp_path, files="1.14.0", manifest="1.9.0")
    out = say(tmp_path, CI="true")
    assert "stopped halfway" in out and "1.14.0" in out and "1.9.0" in out


def test_nothing_to_say_without_an_install_or_without_git(tmp_path: Path) -> None:
    assert say(tmp_path) == ""
    install(tmp_path / "x")
    assert "WARN" not in say(tmp_path / "x")
