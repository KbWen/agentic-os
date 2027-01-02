"""Backlog #142: a project hears that its protection is off or old; nobody is told twice after a "no"."""
from __future__ import annotations

import os
import re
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
    (where / ".githooks/pre-commit").chmod(0o755)
    git(where, "config", "core.hooksPath", prefix + ".githooks")


def test_a_hook_that_is_off_is_named_until_the_user_says_no(project: Path) -> None:
    out = say(project)
    assert out.startswith("WARN: the pre-commit hook is off")
    assert "WARN" not in say(project, CI="true"), "the hook belongs to a clone, not to CI"
    git(project, "config", "acx.hook", "off")
    assert "WARN" not in say(project)


def test_a_hook_that_is_on_is_quiet_and_an_old_copy_is_named(project: Path) -> None:
    turn_on(project)
    assert "hook: on" in say(project)
    hook = project / ".githooks/pre-commit"
    hook.write_bytes(hook.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert "hook: on" in say(project), "line ends are no difference"
    hook.write_text("# pre-commit.guard-ssot.sample\n# an older one\n", encoding="utf-8")
    assert "not the one of this version" in say(project)


@pytest.mark.parametrize("name", [".husky/pre-commit", "lefthook.yml", ".pre-commit-config.yaml"])
def test_our_check_in_a_hook_manager_counts(project: Path, name: str) -> None:
    (project / name).parent.mkdir(exist_ok=True)
    (project / name).write_text("python .agentcortex/tools/scan_credentials.py --staged\n", encoding="utf-8")
    assert "hook: runs our checks through a hook manager" in say(project)


KEY = "k = " + "AKIA" + "IOSFODNN7" + "EXAMPLE" + "\n"
posix = pytest.mark.skipif(sys.platform == "win32", reason="runs the printed command in a POSIX shell")


def paste(where: Path, out: str) -> None:
    command = re.search(r"(cp \".*?)(?: \(replaces|   Did you)", out).group(1)
    subprocess.run(command, shell=True, cwd=where, check=True)


def commit(where: Path) -> subprocess.CompletedProcess:
    (where / "config.env").write_text(KEY, encoding="utf-8")
    git(where, "add", "config.env")
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", "x"], cwd=where, capture_output=True)


@posix
def test_the_line_for_a_hook_of_the_users_own_blocks_a_key(project: Path) -> None:
    hook = project / ".git/hooks/pre-commit"
    hook.parent.mkdir(exist_ok=True)
    (project / ".agentcortex/tools").mkdir()
    shutil.copy(ROOT / ".agentcortex/tools/credential_floor.sh", project / ".agentcortex/tools")
    hook.write_text("#!/bin/sh\necho lint ok\n", encoding="utf-8")
    hook.chmod(0o755)
    out = say(project)
    assert "is not ours and runs none of our checks" in out
    line = re.search(r"Add this line to \S+: (.*?)   ", out).group(1)
    hook.write_text(f"#!/bin/sh\n{line}\necho lint ok\n", encoding="utf-8")
    assert commit(project).returncode != 0, "the line before the last one must stop the commit too"
    assert "hook: on" in say(project)


@posix
@pytest.mark.parametrize("folder", [".", "apps/my app"])
def test_the_printed_command_turns_the_hook_on(tmp_path: Path, folder: str) -> None:
    git(tmp_path, "init", "-q")
    package = tmp_path if folder == "." else install(tmp_path / folder)
    if folder == ".":
        install(tmp_path)
    paste(package, say(package))
    assert "hook: on" in say(package)
    assert commit(package).returncode != 0 and not (tmp_path / ".git/refs/heads/main").exists()


@posix
@pytest.mark.parametrize("hooks", [".git/hooks", "elsewhere"])
def test_an_old_copy_is_renewed_where_it_is(project: Path, hooks: str) -> None:
    (project / hooks).mkdir(exist_ok=True)
    if hooks == "elsewhere":
        git(project, "config", "core.hooksPath", str(project / hooks))
    hook = project / hooks / "pre-commit"
    hook.write_text("# pre-commit.guard-ssot.sample\n# an older one\n", encoding="utf-8")
    hook.chmod(0o755)
    paste(project, say(project))
    assert "hook: on" in say(project)


@posix
def test_a_hook_git_ignores_is_not_called_on(project: Path) -> None:
    turn_on(project)
    (project / ".githooks/pre-commit").chmod(0o644)
    out = say(project)
    assert "git ignores your pre-commit hook" in out
    subprocess.run(re.search(r"Repair it: (.*)", out).group(1), shell=True, cwd=project, check=True)
    assert "hook: on" in say(project)


def test_an_update_that_stopped_halfway_is_named_in_ci_too(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    install(tmp_path, files="1.14.0", manifest="1.9.0")
    out = say(tmp_path, CI="true")
    assert "stopped halfway" in out and "1.14.0" in out and "1.9.0" in out


def test_nothing_to_say_without_an_install_or_without_git(tmp_path: Path) -> None:
    assert say(tmp_path) == ""
    install(tmp_path / "x")
    assert "WARN" not in say(tmp_path / "x")
