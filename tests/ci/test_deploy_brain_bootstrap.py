"""deploy_brain.sh bootstrap cache-trust tests.

Downstream incident (agent-virtual-office, 2026-06-11): the .agentcortex-src
cache had been cloned from a pre-migration repo; the bootstrap path did
`if cache exists -> git pull` without checking the cache's origin URL against
the manifest's source_repo, and nearly deployed 457 commits of the wrong repo.

These tests shell out to the real installers/deploy_brain.sh (fidelity by
design, matching test_deploy_tiering.py) against tiny local git repos:
  - a cache whose origin does NOT match the resolved source is re-cloned
  - a matching cache takes the normal pull path (no spurious re-clone)
  - trailing-slash / .git URL variants are normalized, not treated as mismatch
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

ROOT = Path(__file__).resolve().parents[2]
DEPLOY_BRAIN_SH = ROOT / "installers" / "deploy_brain.sh"

git_path = shutil.which("git")
git_root = Path(git_path).parent.parent if git_path else None
bash_candidates = [
    str(git_root / "bin" / "bash.exe") if git_root else None,
    str(git_root / "usr" / "bin" / "bash.exe") if git_root else None,
    r"C:\Program Files\Git\bin\bash.exe",
    r"C:\Program Files\Git\usr\bin\bash.exe",
    r"C:\Program Files (x86)\Git\bin\bash.exe",
    shutil.which("bash"),
]
bash = next(
    (
        candidate for candidate in bash_candidates
        if candidate and "WindowsApps" not in candidate and Path(candidate).exists()
    ),
    None,
)
requires_bash = pytest.mark.skipif(bash is None, reason="bash not available")
requires_git = pytest.mark.skipif(git_path is None, reason="git not available")

STUB_MARKER = "STUB DEPLOY OK"


def _git(*args: str, cwd: Path) -> None:
    subprocess.run(
        ["git", "-c", "user.email=test@test", "-c", "user.name=test", *args],
        cwd=str(cwd), check=True, capture_output=True,
    )


def _make_source_repo(path: Path, marker: str) -> str:
    """Create a minimal Agentic OS 'source repo' whose canonical deploy.sh is a stub.

    Returns the URL form (posix path) used for both cloning and the manifest.
    """
    canonical = path / ".agentcortex" / "bin"
    canonical.mkdir(parents=True)
    (canonical / "deploy.sh").write_bytes(f'#!/usr/bin/env bash\necho "{marker}"\n'.encode("utf-8"))
    _git("init", "-b", "main", cwd=path)
    _git("add", "-A", cwd=path)
    _git("commit", "-m", "stub source", cwd=path)
    return path.as_posix()


def _make_project(path: Path, source_url: str) -> Path:
    """Create an 'installed downstream project': installers/ + manifest."""
    installers = path / "installers"
    installers.mkdir(parents=True)
    shutil.copy2(DEPLOY_BRAIN_SH, installers / "deploy_brain.sh")
    (path / ".agentcortex-manifest").write_bytes(f"source_repo: {source_url}\n".encode("utf-8"))
    return path


def _run_deploy_brain(project: Path, **extra_env: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "ACX_SOURCE"}
    env.update(extra_env)
    return subprocess.run(
        [bash, str(project / "installers" / "deploy_brain.sh"), "."],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(project), env=env,
    )


def _cache_origin(project: Path) -> str:
    out = subprocess.run(
        ["git", "-C", str(project / ".agentcortex-src"), "remote", "get-url", "origin"],
        capture_output=True, text=True, check=True,
        encoding="utf-8",
        errors="replace",
    )
    return out.stdout.strip()


@requires_bash
@requires_git
def test_mismatched_cache_origin_is_recloned(tmp_path: Path) -> None:
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    wrong = _make_source_repo(tmp_path / "wrong-repo", "WRONG REPO DEPLOY")
    project = _make_project(tmp_path / "proj", right)
    # Pre-seed a stale cache cloned from the WRONG repo (the incident shape).
    _git("clone", wrong, str(project / ".agentcortex-src"), cwd=tmp_path)

    result = _run_deploy_brain(project)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "does not match" in combined
    assert STUB_MARKER in combined, "must deploy from the configured source after re-clone"
    assert "WRONG REPO DEPLOY" not in combined, "must never deploy from the mismatched cache"
    assert _cache_origin(project) == right


@requires_bash
@requires_git
def test_matching_cache_origin_takes_pull_path(tmp_path: Path) -> None:
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    project = _make_project(tmp_path / "proj", right)
    _git("clone", right, str(project / ".agentcortex-src"), cwd=tmp_path)

    result = _run_deploy_brain(project)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "Updating cached Agentic OS source" in combined
    assert "does not match" not in combined
    assert STUB_MARKER in combined


@requires_bash
@requires_git
def test_source_flag_overrides_manifest_for_origin_check(tmp_path: Path) -> None:
    """deploy_brain.ps1 -Source forwards --source; the origin check must honor it.

    Manifest and cache both point at the OLD repo; the user overrides with
    --source <new>. The origin check must compare against the override and
    re-clone — not happily pull the manifest-matching stale cache.
    """
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    wrong = _make_source_repo(tmp_path / "wrong-repo", "WRONG REPO DEPLOY")
    project = _make_project(tmp_path / "proj", wrong)  # manifest says WRONG
    _git("clone", wrong, str(project / ".agentcortex-src"), cwd=tmp_path)

    env = {k: v for k, v in os.environ.items() if k != "ACX_SOURCE"}
    result = subprocess.run(
        [bash, str(project / "installers" / "deploy_brain.sh"), "--source", right, "."],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(project), env=env,
    )

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "does not match" in combined
    assert STUB_MARKER in combined, "--source override must drive both check and deploy"
    assert "WRONG REPO DEPLOY" not in combined
    assert _cache_origin(project) == right


@requires_bash
@requires_git
def test_source_equals_flag_overrides_manifest_for_origin_check(tmp_path: Path) -> None:
    """The bash wrapper must honor deploy.sh's equivalent --source=<url> form.

    Otherwise direct bash users can still deploy from a stale cache while the
    canonical deploy.sh implementation would have used the override correctly.
    """
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    wrong = _make_source_repo(tmp_path / "wrong-repo", "WRONG REPO DEPLOY")
    project = _make_project(tmp_path / "proj", wrong)
    _git("clone", wrong, str(project / ".agentcortex-src"), cwd=tmp_path)

    env = {k: v for k, v in os.environ.items() if k != "ACX_SOURCE"}
    result = subprocess.run(
        [bash, str(project / "installers" / "deploy_brain.sh"), f"--source={right}", "."],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(project), env=env,
    )

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "does not match" in combined
    assert STUB_MARKER in combined, "--source=<url> must drive both check and deploy"
    assert "WRONG REPO DEPLOY" not in combined
    assert _cache_origin(project) == right


@requires_bash
@requires_git
def test_manifest_source_repo_preserves_spaces(tmp_path: Path) -> None:
    """source_repo can be a local path; spaces must not be truncated."""
    source = _make_source_repo(tmp_path / "source repo with spaces", STUB_MARKER)
    project = _make_project(tmp_path / "proj", source)

    result = _run_deploy_brain(project)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert STUB_MARKER in combined
    assert _cache_origin(project) == source


@requires_bash
@requires_git
def test_origin_url_normalization_is_not_a_mismatch(tmp_path: Path) -> None:
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    project = _make_project(tmp_path / "proj", right)
    _git("clone", right, str(project / ".agentcortex-src"), cwd=tmp_path)
    # Same repo, trailing-slash URL variant: must compare equal, not re-clone.
    _git("remote", "set-url", "origin", right + "/", cwd=project / ".agentcortex-src")

    result = _run_deploy_brain(project)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "does not match" not in combined
    assert STUB_MARKER in combined


@requires_bash
@requires_git
def test_partial_checkout_cache_is_recloned_not_deployed(tmp_path: Path) -> None:
    """#206 (downstream sim 2026-09-26): a checkout that failed (e.g. MAX_PATH) leaves
    an empty index; `git pull` then reports "Already up to date" and the old installer
    deployed from the partial tree with exit 0. It must re-clone instead."""
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    project = _make_project(tmp_path / "proj", right)
    cache = project / ".agentcortex-src"
    _git("clone", right, str(cache), cwd=tmp_path)
    # Hermetic: a developer's global pull.rebase=true aborts the pull on the staged
    # deletions and reaches the re-clone by another path.
    _git("config", "pull.rebase", "false", cwd=cache)
    _git("rm", "-r", "-q", "--cached", ".", cwd=cache)  # the failed-checkout shape

    result = _run_deploy_brain(project)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "failed its integrity check" in combined, "the partial cache must be detected"
    assert STUB_MARKER in combined, "must deploy from a fresh, complete clone"
    listed = subprocess.run(
        ["git", "-C", str(cache), "ls-files"], capture_output=True, text=True, check=True,
        encoding="utf-8", errors="replace",
    ).stdout
    assert ".agentcortex/bin/deploy.sh" in listed, "the re-cloned cache must have a populated index"


@requires_bash
@requires_git
def test_crlf_manifest_source_repo_is_not_a_mismatch(tmp_path: Path) -> None:
    """#202 companion: a manifest checked out CRLF must not leave a CR in source_repo,
    or every update would look like an origin mismatch (and a non-MSYS sed keeps it)."""
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    project = _make_project(tmp_path / "proj", right)
    (project / ".agentcortex-manifest").write_bytes(f"source_repo: {right}\r\n".encode("utf-8"))
    _git("clone", right, str(project / ".agentcortex-src"), cwd=tmp_path)

    result = _run_deploy_brain(project)

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "does not match" not in combined
    assert "Updating cached Agentic OS source" in combined


@requires_bash
@requires_git
def test_cache_whose_status_fails_is_not_read_as_clean(tmp_path: Path) -> None:
    """#206 review F1: a `git status` that errors prints nothing, and the first version
    of the gate read that empty output as a clean cache and deployed a modified one."""
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    project = _make_project(tmp_path / "proj", right)
    cache = project / ".agentcortex-src"
    _git("clone", right, str(cache), cwd=tmp_path)
    _git("config", "pull.rebase", "false", cwd=cache)
    (cache / ".agentcortex" / "bin" / "deploy.sh").write_bytes(
        b'#!/usr/bin/env bash\necho "MODIFIED CACHE DEPLOYED"\n'
    )
    _git("config", "status.showUntrackedFiles", "bogus", cwd=cache)  # status exits 128

    result = _run_deploy_brain(project)

    combined = result.stdout + result.stderr
    assert "MODIFIED CACHE DEPLOYED" not in combined, combined
    assert result.returncode == 0, combined
    assert STUB_MARKER in combined, "must deploy from a fresh clone"


@requires_bash
@requires_git
def test_source_without_deploy_sh_points_at_source_repo(tmp_path: Path) -> None:
    """#206 review F2: when a fresh clone still fails the gate, the cause is the source
    (or a cache git refuses), not the path length -- a failed checkout stops at the clone."""
    wrong = tmp_path / "not-agentic-os"
    wrong.mkdir()
    (wrong / "README.md").write_bytes(b"not the framework\n")
    _git("init", "-b", "main", cwd=wrong)
    _git("add", "-A", cwd=wrong)
    _git("commit", "-m", "unrelated", cwd=wrong)
    project = _make_project(tmp_path / "proj", wrong.as_posix())

    result = _run_deploy_brain(project, LC_ALL="C", LANGUAGE="C")  # git's messages in English

    assert result.returncode == 1, result.stdout + result.stderr
    assert "check source_repo in .agentcortex-manifest" in result.stderr
    assert "shorter path" not in result.stderr
    assert "did not match any file" in result.stderr, "git's own diagnostic must be shown"


@requires_bash
@requires_git
def test_abort_path_still_explains_when_git_refuses_the_cache(tmp_path: Path) -> None:
    """#206 review round 2: the abort diagnostics must not themselves abort. A `git status`
    that fails there would end the run under `set -e` with git's code and no hint."""
    right = _make_source_repo(tmp_path / "right-repo", STUB_MARKER)
    project = _make_project(tmp_path / "proj", right)
    bad_config = tmp_path / "global.gitconfig"
    bad_config.write_bytes(b"[status]\n\tshowUntrackedFiles = bogus\n")  # status exits 128

    result = _run_deploy_brain(project, GIT_CONFIG_GLOBAL=str(bad_config), LC_ALL="C", LANGUAGE="C")

    assert result.returncode == 1, result.stdout + result.stderr
    assert "bad config" in result.stderr, "git's own diagnostic must be shown"
    assert "check source_repo in .agentcortex-manifest" in result.stderr
    assert STUB_MARKER not in result.stdout


def test_every_clone_and_pull_enables_long_paths() -> None:
    """#206: static check. The functional failure needs a path beyond MAX_PATH on a
    Windows runner with no system-wide core.longpaths; Linux runners cannot show it.
    Every clone/pull must go through acx_git (core.longpaths)."""
    text = DEPLOY_BRAIN_SH.read_text(encoding="utf-8")
    assert 'git -c core.longpaths=true "$@"' in text
    calls = [
        line for line in text.splitlines()
        if re.search(r"\b(clone|pull)\b", line)
        and "git" in line
        and not line.lstrip().startswith(("#", "echo"))
    ]
    assert calls, "expected clone/pull call sites"
    for line in calls:
        assert "acx_git" in line, f"clone/pull without core.longpaths: {line.strip()}"
    # The integrity check reads the cache too; without core.longpaths a checked-out
    # long path reads as "modified" and a healthy cache is rejected (found by re-sim).
    # Check the gate's own body: the abort path repeats both calls for diagnostics, so a
    # whole-file substring would still pass with a plain `git` inside the gate.
    gate = re.search(r"^cache_is_intact\(\) \{\n(.*?)^\}", text, re.S | re.M)
    assert gate, "cache_is_intact() not found"
    assert 'acx_git -C "$ACX_CACHE" ls-files' in gate.group(1)
    assert 'acx_git -C "$ACX_CACHE" status' in gate.group(1)
    plain = re.findall(r'(?<![\w-])git -C "\$ACX_CACHE" (?:ls-files|status)', text)
    assert not plain, f"cache reads without core.longpaths: {plain}"


# --- --ref pins an update to a release (2026-10-19) -------------------------------
# Without it an update always takes the source's default-branch HEAD.

ARGS_STUB = '#!/usr/bin/env bash\necho "{marker} ARGS:$*"\n'


def _make_tagged_source(path: Path) -> str:
    """Source repo with tag v1.0.0 (marker RELEASE-ONE) and a newer main (marker MAIN-HEAD)."""
    canonical = path / ".agentcortex" / "bin"
    canonical.mkdir(parents=True)
    stub = canonical / "deploy.sh"
    stub.write_bytes(ARGS_STUB.format(marker="RELEASE-ONE").encode("utf-8"))
    _git("init", "-b", "main", cwd=path)
    _git("add", "-A", cwd=path)
    _git("commit", "-m", "v1", cwd=path)
    _git("tag", "v1.0.0", cwd=path)
    stub.write_bytes(ARGS_STUB.format(marker="MAIN-HEAD").encode("utf-8"))
    _git("commit", "-am", "main moves on", cwd=path)
    return path.as_posix()


def _run_brain(project: Path, *args: str, **extra_env: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("ACX_SOURCE", "ACX_REF")}
    env.update(extra_env)
    return subprocess.run(
        [bash, str(project / "installers" / "deploy_brain.sh"), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(project), env=env,
    )


@requires_bash
@requires_git
@pytest.mark.parametrize("form", ["flag", "equals", "env"])
def test_ref_pins_the_update_to_the_tag(tmp_path: Path, form: str) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)
    _git("clone", source, str(project / ".agentcortex-src"), cwd=tmp_path)  # cache on main

    if form == "flag":
        result = _run_brain(project, "--ref", "v1.0.0", ".")
    elif form == "equals":
        result = _run_brain(project, "--ref=v1.0.0", ".")
    else:
        result = _run_brain(project, ".", ACX_REF="v1.0.0")

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "RELEASE-ONE" in result.stdout, combined
    assert "MAIN-HEAD" not in result.stdout, "a pinned update must not deploy main"
    assert "Deploying v1.0.0 (commit " in result.stdout
    # deploy.sh rejects unknown flags, so --ref must be consumed by the wrapper.
    assert "ARGS:." in result.stdout and "--ref" not in result.stdout.split("ARGS:")[-1]


@requires_bash
@requires_git
def test_unpinned_run_after_a_pinned_one_returns_to_the_default_branch(tmp_path: Path) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)
    pinned = _run_brain(project, "--ref", "v1.0.0", ".")
    assert pinned.returncode == 0 and "RELEASE-ONE" in pinned.stdout, pinned.stdout + pinned.stderr

    result = _run_brain(project, ".")

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "pinned to a release; re-cloning the default branch" in combined
    assert "MAIN-HEAD" in result.stdout, combined


@requires_bash
@requires_git
@pytest.mark.parametrize("bad", ["-u", "v1;rm", "$(id)", "a b"])
def test_invalid_ref_is_rejected_before_any_fetch(tmp_path: Path, bad: str) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)

    result = _run_brain(project, "--ref", bad, ".")

    assert result.returncode == 2, result.stdout + result.stderr
    assert "--ref must be a tag or branch name" in result.stderr
    assert not (project / ".agentcortex-src").exists(), "nothing may be fetched for a bad ref"


@requires_bash
@requires_git
def test_ref_without_a_value_is_rejected(tmp_path: Path) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)
    result = _run_brain(project, "--ref")
    assert result.returncode == 2
    assert "--ref requires a tag or branch name" in result.stderr


@requires_bash
@requires_git
def test_ref_on_a_source_checkout_asks_for_a_checkout_instead(tmp_path: Path) -> None:
    """First run from a cloned source (no manifest, canonical present) deploys that checkout."""
    checkout = tmp_path / "checkout"
    (checkout / "installers").mkdir(parents=True)
    shutil.copy2(DEPLOY_BRAIN_SH, checkout / "installers" / "deploy_brain.sh")
    (checkout / ".agentcortex" / "bin").mkdir(parents=True)
    (checkout / ".agentcortex" / "bin" / "deploy.sh").write_bytes(
        ARGS_STUB.format(marker="CHECKOUT").encode("utf-8"))

    result = _run_brain(checkout, "--ref", "v1.0.0", str(tmp_path / "target"))

    assert result.returncode == 2, result.stdout + result.stderr
    assert "git checkout v1.0.0" in result.stderr
    assert "CHECKOUT" not in result.stdout


powershell = shutil.which("powershell") or shutil.which("pwsh")


@requires_bash
@requires_git
@pytest.mark.skipif(powershell is None, reason="PowerShell not available")
def test_ps1_wrapper_passes_ref_through(tmp_path: Path) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)
    shutil.copy2(ROOT / "installers" / "deploy_brain.ps1", project / "installers" / "deploy_brain.ps1")
    env = {k: v for k, v in os.environ.items() if k not in ("ACX_SOURCE", "ACX_REF")}

    result = subprocess.run(
        [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
         str(project / "installers" / "deploy_brain.ps1"), "-Target", ".", "-Ref", "v1.0.0"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(project), env=env,
    )

    combined = result.stdout + result.stderr
    assert result.returncode == 0, combined
    assert "RELEASE-ONE" in result.stdout and "MAIN-HEAD" not in result.stdout, combined


@requires_bash
@requires_git
def test_ref_branch_pin_does_not_stick_to_later_unpinned_updates(tmp_path: Path) -> None:
    """A branch ref clones onto a symbolic branch; without a detach the next unpinned
    update would `git pull` the pinned branch forever (review finding, 2026-10-19)."""
    source = _make_tagged_source(tmp_path / "src")
    src = Path(source)
    _git("checkout", "-b", "release/1.x", "v1.0.0", cwd=src)
    _git("checkout", "main", cwd=src)
    project = _make_project(tmp_path / "proj", source)

    pinned = _run_brain(project, "--ref", "release/1.x", ".")
    assert pinned.returncode == 0 and "RELEASE-ONE" in pinned.stdout, pinned.stdout + pinned.stderr

    result = _run_brain(project, ".")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "MAIN-HEAD" in result.stdout, "an unpinned update must return to the default branch"


@requires_bash
@requires_git
def test_ref_missing_on_the_source_keeps_the_existing_cache(tmp_path: Path) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)
    _git("clone", source, str(project / ".agentcortex-src"), cwd=tmp_path)
    head_before = (project / ".agentcortex-src" / ".git" / "HEAD").read_text(encoding="utf-8")

    result = _run_brain(project, "--ref", "v9.9.9", ".")

    assert result.returncode == 2, result.stdout + result.stderr
    assert "no tag or branch named 'v9.9.9' found" in result.stderr
    assert (project / ".agentcortex-src" / ".git" / "HEAD").read_text(encoding="utf-8") == head_before


@requires_bash
@requires_git
def test_ref_empty_equals_form_is_rejected_not_a_silent_unpin(tmp_path: Path) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)
    result = _run_brain(project, "--ref=", ".", ACX_REF="v1.0.0")
    assert result.returncode == 2, result.stdout + result.stderr
    assert "MAIN-HEAD" not in result.stdout


@requires_bash
@requires_git
def test_ref_from_env_on_a_source_checkout_names_the_variable(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    (checkout / "installers").mkdir(parents=True)
    shutil.copy2(DEPLOY_BRAIN_SH, checkout / "installers" / "deploy_brain.sh")
    (checkout / ".agentcortex" / "bin").mkdir(parents=True)
    (checkout / ".agentcortex" / "bin" / "deploy.sh").write_bytes(
        ARGS_STUB.format(marker="CHECKOUT").encode("utf-8"))
    result = _run_brain(checkout, str(tmp_path / "target"), ACX_REF="v1.0.0")
    assert result.returncode == 2
    assert "ACX_REF" in result.stderr


cmd_exe = shutil.which("cmd")


@requires_bash
@requires_git
@pytest.mark.skipif(cmd_exe is None or powershell is None, reason="cmd.exe + PowerShell (Windows) only")
def test_cmd_wrapper_ref_with_shell_metacharacters_is_not_executed(tmp_path: Path) -> None:
    source = _make_tagged_source(tmp_path / "src")
    project = _make_project(tmp_path / "proj", source)
    for name in ("deploy_brain.ps1", "deploy_brain.cmd"):
        shutil.copy2(ROOT / "installers" / name, project / "installers" / name)
    env = {k: v for k, v in os.environ.items() if k not in ("ACX_SOURCE", "ACX_REF")}

    hostile = subprocess.run(
        [cmd_exe, "/c", r"installers\deploy_brain.cmd", "--ref", "x&echo CMD-INJECTED", "."],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(project), env=env,
    )
    assert "CMD-INJECTED" not in hostile.stdout.replace("x&echo CMD-INJECTED", ""), hostile.stdout
    assert hostile.returncode == 2, hostile.stdout + hostile.stderr

    ok = subprocess.run(
        [cmd_exe, "/c", r"installers\deploy_brain.cmd", "--ref", "v1.0.0", "."],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(project), env=env,
    )
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert "RELEASE-ONE" in ok.stdout


def test_installer_can_be_run_the_way_the_docs_say() -> None:
    """`./installers/deploy_brain.sh` answered "Permission denied" to everyone who copied it."""
    mode = subprocess.run(
        ["git", "ls-files", "-s", "installers/deploy_brain.sh"], capture_output=True, text=True, encoding="utf-8", cwd=str(ROOT), check=True
    ).stdout.split()[0]
    assert mode == "100755"
