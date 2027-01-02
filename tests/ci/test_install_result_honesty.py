"""Install, upgrade and validate output says what really happened.

spec_ref: docs/specs/install-result-honesty.md

"The framework changed the file" is simulated by rewriting the baseline hash in the old
manifest, so the unchanged source differs from what was last offered.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / ".agentcortex" / "bin"
DEPLOY_SH = BIN / "deploy.sh"
SSOT = ".agentcortex/context/current_state.md"
MERGE_BLOCK = "merge each *.acx-incoming into its target"
NOTICE = "NOT ACTIVE YET"
NOTE = "NOTE: governance is not active yet"
FLOOR_HINT = "ACX:SAFETY-FLOOR"

git = shutil.which("git")
git_root = Path(git).parent.parent if git else None
bash = next((c for c in [
    str(git_root / "bin" / "bash.exe") if git_root else None,
    str(git_root / "usr" / "bin" / "bash.exe") if git_root else None,
    r"C:\Program Files\Git\bin\bash.exe",
    shutil.which("bash"),
] if c and "WindowsApps" not in c and Path(c).exists()), None)
powershell = shutil.which("pwsh") or shutil.which("powershell")

requires_bash = pytest.mark.skipif(bash is None or git is None, reason="bash and git are required")


def _run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env={**os.environ, **(env or {})}, timeout=900)


def _deploy(target: Path, **env: str) -> str:
    r = _run([bash, str(DEPLOY_SH), str(target)], ROOT, env)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def _summary(out: str) -> dict[str, int]:
    m = re.search(r"Summary: (\d+) updated .*?/ (\d+) skipped .*?/ (\d+) new / (\d+) removed / "
                  r"(\d+) unchanged / (\d+) kept with your edits", out)
    assert m, out[-1500:]
    return dict(zip(("updated", "skipped", "new", "removed", "unchanged", "kept"), map(int, m.groups())))


def _sidecars(target: Path) -> list[str]:
    return sorted(p.relative_to(target).as_posix() for p in target.rglob("*.acx-incoming") if ".git" not in p.parts)


def _baseline(target: Path, rel: str) -> str:
    for line in (target / ".agentcortex-manifest").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] == rel:
            return parts[2].removeprefix("sha256:")
    raise AssertionError(f"manifest row not found: {rel}")


def _set_baseline(target: Path, rel: str) -> None:
    manifest = target / ".agentcortex-manifest"
    text = manifest.read_text(encoding="utf-8")
    old = _baseline(target, rel)
    row = f"{rel} sha256:{old}"
    assert text.count(row) == 1
    manifest.write_bytes(text.replace(row, f"{rel} sha256:{hashlib.sha256(b'older').hexdigest()}").encode("utf-8"))


def _project(tmp_path: Path, own: dict[str, str] | None = None) -> Path:
    target = tmp_path / "proj"
    target.mkdir()
    _run([git, "init", "-q", "-b", "main"], target)
    for name, text in (own or {}).items():
        (target / name).write_text(text, encoding="utf-8")
    return target


def _validate(target: Path) -> list[subprocess.CompletedProcess]:
    runs = [_run([bash, str(target / ".agentcortex/bin/validate.sh")], target)]
    if powershell and sys.platform == "win32":
        runs.append(_run([powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                          str(target / ".agentcortex/bin/validate.ps1")], target))
    return runs


def _why(out: str) -> str:
    """What a failed run is about; the tail alone can hide the FAIL line."""
    return "\n".join([line for line in out.splitlines() if "[FAIL]" in line] + [out[-1500:]])


def _note(out: str) -> list[str]:
    """The notice and its indented lines, as printed."""
    lines = out.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith(NOTE)), None)
    if start is None:
        return []
    end = start + 1
    while end < len(lines) and lines[end].startswith("  "):
        end += 1
    return [line.rstrip() for line in lines[start:end]]


def _ready(out: str) -> str:
    return out.split("Platform Entry Points Ready:", 1)[1].split("\n\n", 1)[0]


# ---------------------------------------------------------------- entry state (AC-1, AC-13)

CASES = {
    "import line": ("@AGENTS.md\n", "import"),
    "import with crlf": ("# x\r\n@AGENTS.md\r\n", "import"),
    "import after bom": ("\ufeff@AGENTS.md\n", "import"),
    "import inside a sentence": ("Rules are in @AGENTS.md for all tools\n", "import"),
    "blank lines around the import": ("# Mine\n\nText\n\n@AGENTS.md\n", "import"),
    "relative import": ("@./AGENTS.md\n", "import"),
    "import after a closed fence": ("```sh\nls\n```\n@AGENTS.md\n", "import"),
    "import after inline triple backticks": ("```ls``` lists\n@AGENTS.md\n", "import"),
    "full copy": ("See `.agent/workflows/routing.md`.\n", "rules"),
    "import and rules": ("@AGENTS.md\n.agent/workflows/routing.md\n", "rules"),
    "own text": ("# My project\nUse tabs.\n", "none"),
    "own text with blank lines": ("\n# Mine\n\n   \nUse tabs.\n\n", "none"),
    "plain mention": ("Read AGENTS.md first.\n", "none"),
    "windows checkout of a symlink": ("AGENTS.md", "none"),
    "code span": ("Import it with `@AGENTS.md` here\n", "none"),
    "double code span": ("Import it with `` @AGENTS.md `` here\n", "none"),
    "fenced block": ("```\n@AGENTS.md\n```\n", "none"),
    "tilde fence": ("~~~md\n@AGENTS.md\n~~~\n", "none"),
    "fence with a shorter fence inside": ("````\n```\n@AGENTS.md\n```\n````\n", "none"),
    "other file": ("@docs/AGENTS.md\n@AGENTS.md.bak\n", "none"),
    "mail-like text": ("me@AGENTS.md\n", "none"),
    "empty": ("", "none"),
    "utf-16 file": ("@AGENTS.md\n".encode("utf-16"), "none"),
}


def _bash_function(script: Path, name: str = "_acx_entry_state") -> str:
    m = re.search(rf"^{name}\(\) \{{\n.*?^\}}\n", script.read_text(encoding="utf-8"), re.S | re.M)
    assert m, f"{script.name}: {name} not found"
    return m.group(0)


def test_deploy_and_validate_share_one_entry_check() -> None:
    for name in ("_acx_entry_state", "_acx_entry_notice"):
        assert _bash_function(DEPLOY_SH, name) == _bash_function(BIN / "validate.sh", name)


def _write_cases(tmp_path: Path) -> list[Path]:
    files = []
    for i, (text, _) in enumerate(CASES.values()):
        f = tmp_path / f"case{i:02d}.md"
        f.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        files.append(f)
    return files


@requires_bash
def test_entry_state_in_bash(tmp_path: Path) -> None:
    files = _write_cases(tmp_path)
    script = tmp_path / "run.sh"
    script.write_bytes((_bash_function(DEPLOY_SH) + 'for f in case*.md; do _acx_entry_state "$f"; done\n').encode())
    out = _run([bash, "run.sh"], tmp_path).stdout.split()
    assert dict(zip(CASES, out)) == {k: v[1] for k, v in CASES.items()} and len(out) == len(files)


@pytest.mark.parametrize("shell", ["pwsh", "powershell"])  # 7 and Windows' own 5.1
def test_entry_state_in_powershell(tmp_path: Path, shell: str) -> None:
    if shutil.which(shell) is None:
        pytest.skip(f"{shell} is not installed")
    files = _write_cases(tmp_path)
    text = (BIN / "validate.ps1").read_text(encoding="utf-8-sig")
    m = re.search(r"^function Get-EntryState \{\n.*?^\}\n", text.replace("\r\n", "\n"), re.S | re.M)
    assert m, "validate.ps1: Get-EntryState not found"
    script = tmp_path / "run.ps1"
    script.write_bytes(b"\xef\xbb\xbf" + (m.group(0) + "Get-ChildItem $PSScriptRoot -Filter case*.md | Sort-Object Name | "
                       "ForEach-Object { Get-EntryState $_.FullName }\n").encode("utf-8"))
    out = _run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)], tmp_path).stdout.split()
    assert dict(zip(CASES, out)) == {k: v[1] for k, v in CASES.items()} and len(out) == len(files)


# ---------------------------------------------------------------- is it active? (AC-2..AC-5)

@pytest.mark.slow
@requires_bash
def test_unmerged_claude_md_is_named_even_without_a_sidecar(tmp_path: Path) -> None:
    """E1: the silent case. The user deleted the sidecar; nothing ever pointed Claude at the rules."""
    target = _project(tmp_path, {"CLAUDE.md": "# Mine\nUse tabs.\n"})
    out = _deploy(target)
    assert NOTICE in out and "Add this line to it: @AGENTS.md" in out
    assert "CLAUDE.md" not in _ready(out) and "GEMINI.md" in _ready(out)
    (target / "CLAUDE.md.acx-incoming").unlink()
    runs = _validate(target)
    for run in runs:
        assert run.returncode == 0, _why(run.stdout)
        assert any("CLAUDE.md" in line and "@AGENTS.md" in line for line in _note(run.stdout)), _why(run.stdout)
        assert not any("GEMINI.md" in line or "FAILs above" in line for line in _note(run.stdout))
    assert len({tuple(_note(run.stdout)) for run in runs}) == 1

    with (target / "CLAUDE.md").open("a", encoding="utf-8") as fh:
        fh.write("\n@AGENTS.md\n")
    for run in _validate(target):
        assert run.returncode == 0 and _note(run.stdout) == []
    again = _deploy(target)
    assert NOTICE not in again and "CLAUDE.md" in _ready(again)
    assert _sidecars(target) == [], "merged and deleted: nothing left to offer"


@pytest.mark.slow
@requires_bash
def test_own_agents_md_blocks_ready_and_the_hint_leads_to_a_clean_run(tmp_path: Path) -> None:
    """E2, E3, E5."""
    mine = "# My rules\n\nUse tabs.\n"
    target = _project(tmp_path, {"AGENTS.md": mine, "CLAUDE.md": mine, "GEMINI.md": mine})
    out = _deploy(target)
    assert "GEMINI.md (Gemini): Add this line to it: @AGENTS.md" in out
    for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "codex/rules", ".antigravity"):
        assert name not in _ready(out), f"{name} cannot be ready while AGENTS.md holds no rules"
    assert FLOOR_HINT in out
    runs = _validate(target)
    for run in runs:
        assert run.returncode == 1 and FLOOR_HINT in "\n".join(_note(run.stdout))
        assert "FAILs above" in _note(run.stdout)[-1]
    assert len({tuple(_note(run.stdout)) for run in runs}) == 1
    assert len({re.search(r"^Summary: .*$", run.stdout, re.M).group(0) for run in runs}) == 1

    # Follow the hint; leave the sidecars where they are.
    offered = (target / "AGENTS.md.acx-incoming").read_text(encoding="utf-8")
    (target / "AGENTS.md").write_text(mine + "\n" + offered, encoding="utf-8")
    for name in ("CLAUDE.md", "GEMINI.md"):
        (target / name).write_text(mine + "\n@AGENTS.md\n", encoding="utf-8")
    for run in _validate(target):
        assert run.returncode == 0 and _note(run.stdout) == [], _why(run.stdout)
    again = _deploy(target)
    assert NOTICE not in again, "a leftover sidecar does not make merged files inactive"
    assert all(n in _ready(again) for n in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"))


@pytest.mark.slow
@requires_bash
def test_the_rename_hint_works_when_the_sidecar_is_gone(tmp_path: Path) -> None:
    target = _project(tmp_path, {"AGENTS.md": "# My rules\n"})
    _deploy(target)
    (target / "AGENTS.md.acx-incoming").unlink()
    out = _deploy(target)
    assert "rename your file, re-run deploy" in out
    assert "Waiting for AGENTS.md, nothing to change in them: GEMINI.md, CLAUDE.md, " in out
    for run in _validate(target):
        assert any("rename your file, re-run deploy" in line for line in _note(run.stdout))
    (target / "AGENTS.md").rename(target / "mine.md")
    out = _deploy(target)
    assert NOTICE not in out and "AGENTS.md" in _ready(out)
    with (target / "AGENTS.md").open("a", encoding="utf-8", newline="\n") as fh:
        fh.write("\n" + (target / "mine.md").read_text(encoding="utf-8"))
    for run in _validate(target):
        assert run.returncode == 0 and _note(run.stdout) == [], _why(run.stdout)


@pytest.mark.slow
@requires_bash
def test_clean_install_is_ready_without_a_notice(tmp_path: Path) -> None:
    target = _project(tmp_path)
    out = _deploy(target)
    assert NOTICE not in out and MERGE_BLOCK not in out
    for name in (".antigravity/rules.md", "codex/rules/", "CLAUDE.md", "GEMINI.md", "AGENTS.md"):
        assert name in _ready(out)
    for run in _validate(target):
        assert run.returncode == 0 and _note(run.stdout) == []


# ---------------------------------------------------------------- sidecars and counts (AC-6..AC-11)

@pytest.fixture()
def installed(tmp_path: Path) -> Path:
    target = _project(tmp_path)
    _deploy(target)
    with (target / SSOT).open("a", encoding="utf-8") as fh:
        fh.write("\n## Project notes\n\n- my own content\n")
    _run([git, "add", "-A"], target)
    r = _run([git, "-c", "user.email=t@example.invalid", "-c", "user.name=t", "-c", "commit.gpgsign=false",
              "commit", "-qm", "install"], target)
    assert r.returncode == 0, r.stderr
    return target


@pytest.mark.slow
@requires_bash
@pytest.mark.parametrize("perfile", ["", "1"], ids=["batch", "per-file"])
def test_an_edit_the_framework_did_not_touch_is_left_alone(installed: Path, perfile: str) -> None:
    if perfile:  # what a Windows clone checks out
        manifest = installed / ".agentcortex-manifest"
        manifest.write_bytes(manifest.read_bytes().replace(b"\n", b"\r\n"))
    before = {p: (installed / p).read_bytes() for p in (SSOT, ".agentcortex-manifest")}
    status = _run([git, "status", "--porcelain"], installed).stdout
    out = _deploy(installed, ACX_FORCE_PERFILE=perfile)
    counts = _summary(out)
    assert _sidecars(installed) == [] and "[SKIP]" not in out and MERGE_BLOCK not in out
    assert (counts["kept"], counts["skipped"], counts["updated"], counts["new"]) == (1, 0, 0, 0)
    assert counts["unchanged"] > 100
    assert f"Kept with your edits: {SSOT}" in out, "in another clone this is the only trace of the edit"
    assert {p: (installed / p).read_bytes() for p in before} == before
    assert _run([git, "status", "--porcelain"], installed).stdout == status


@pytest.mark.slow
@requires_bash
@pytest.mark.parametrize("perfile", ["", "1"], ids=["batch", "per-file"])
def test_an_offer_repeats_until_deleted(installed: Path, perfile: str) -> None:
    mine = (installed / SSOT).read_bytes()
    _set_baseline(installed, SSOT)
    out = _deploy(installed)
    assert _sidecars(installed) == [SSOT + ".acx-incoming"]
    assert f"[SKIP] {SSOT}" in out and MERGE_BLOCK in out and _summary(out)["skipped"] == 1
    template = (ROOT / ".agentcortex/templates/current_state.md").read_bytes().replace(b"\r\n", b"\n")
    assert _baseline(installed, SSOT) == hashlib.sha256(template).hexdigest(), "the offered version is the new baseline"

    (installed / (SSOT + ".acx-incoming")).write_text("stale\n", encoding="utf-8")
    r = _run([bash, str(DEPLOY_SH), str(installed) + "//"], ROOT, {"CP_FLAG": "-n", "ACX_FORCE_PERFILE": perfile})
    assert r.returncode == 0, r.stderr
    again = r.stdout
    assert _summary(again)["skipped"] == 1
    assert (installed / (SSOT + ".acx-incoming")).read_bytes().replace(b"\r\n", b"\n") == template, "offer is refreshed"

    (installed / (SSOT + ".acx-incoming")).unlink()
    after = _deploy(installed)
    assert _sidecars(installed) == [] and _summary(after)["kept"] == 1 and MERGE_BLOCK not in after
    assert (installed / SSOT).read_bytes() == mine, "the user's file is never written"


@pytest.mark.slow
@requires_bash
def test_a_settled_sidecar_is_removed(installed: Path) -> None:
    """The user took the framework version but left the sidecar behind."""
    _set_baseline(installed, SSOT)
    _deploy(installed)
    shutil.copyfile(installed / (SSOT + ".acx-incoming"), installed / SSOT)
    out = _deploy(installed)
    assert _sidecars(installed) == [] and _summary(out)["skipped"] == 0


@pytest.mark.slow
@requires_bash
def test_an_interrupted_run_does_not_lose_an_offer(installed: Path) -> None:
    _set_baseline(installed, SSOT)
    _deploy(installed)
    # A directory where a file belongs makes the next run stop part-way.
    blocker = installed / "AGENTS.md"
    blocker.unlink()
    blocker.mkdir()
    (blocker / "AGENTS.md").mkdir()
    r = _run([bash, str(DEPLOY_SH), str(installed)], ROOT)
    assert r.returncode != 0, r.stdout[-800:]
    assert SSOT + ".acx-incoming" in _sidecars(installed)
    shutil.rmtree(blocker)
    assert _summary(_deploy(installed))["skipped"] == 1


@pytest.mark.slow
@requires_bash
def test_updated_counts_writes_only(installed: Path) -> None:
    rel = "GEMINI.md"
    (installed / rel).write_text("older framework text\n", encoding="utf-8")
    text = (installed / ".agentcortex-manifest").read_text(encoding="utf-8")
    older = hashlib.sha256(b"older framework text\n").hexdigest()
    (installed / ".agentcortex-manifest").write_bytes(text.replace(_baseline(installed, rel), older).encode())
    core = ".agent/rules/security_guardrails.md"
    (installed / core).write_text("older core text\n", encoding="utf-8")
    counts = _summary(_deploy(installed))
    assert counts["updated"] == 2 and counts["kept"] == 1
    assert (installed / core).read_text(encoding="utf-8") != "older core text\n"
    assert "@AGENTS.md" in (installed / rel).read_text(encoding="utf-8")


@pytest.mark.slow
@requires_bash
def test_no_receipt_yet_is_no_warning(tmp_path: Path) -> None:
    """Receipts are gitignored, so each fresh install and each clone began with a WARN nobody could act on (#172)."""
    target = _project(tmp_path)
    _deploy(target)
    for run in _validate(target):
        assert "[SKIP] guard receipt: no guarded write in this clone yet" in run.stdout, _why(run.stdout)
        assert "[WARN]" not in run.stdout, _why(run.stdout)
    receipts = target / ".agentcortex/context/.guard_receipts"
    receipts.mkdir()
    (receipts / "0123456789abcdef.json").write_text("{}\n", encoding="utf-8")
    for run in _validate(target):
        assert "[PASS] guard receipt present" in run.stdout, _why(run.stdout)
