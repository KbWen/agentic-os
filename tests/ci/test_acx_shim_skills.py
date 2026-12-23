"""acx-* subagent shims must not declare a skill preload Claude Code cannot resolve (#249).

Claude Code resolves a subagent's `skills:` names from `.claude/skills/<name>/SKILL.md`
(plus the user's own and plugin skills), never from `.agents/skills/`, where agentic-os
keeps its skill bodies. A 2026-12-22 runtime probe (canary line in the SKILL.md body,
checked in the subagent transcript) saw nothing injected without the `.claude/skills/`
copy and the body injected with it. The shims therefore declare no `skills:`, and the
validators' shim check now looks where Claude Code looks, so a no-op preload FAILs
instead of passing on the `.agents/skills/` body.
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

git_path = shutil.which("git")
git_root = Path(git_path).parent.parent if git_path else None
bash_candidates = [
    str(git_root / "bin" / "bash.exe") if git_root else None,
    str(git_root / "usr" / "bin" / "bash.exe") if git_root else None,
    r"C:\Program Files\Git\bin\bash.exe",
    shutil.which("bash"),
]
bash = next(
    (c for c in bash_candidates if c and "WindowsApps" not in c and Path(c).exists()),
    None,
)
powershell = shutil.which("pwsh") or shutil.which("powershell")
requires_bash = pytest.mark.skipif(bash is None, reason="bash not available")
requires_windows_ps = pytest.mark.skipif(
    sys.platform != "win32" or powershell is None,
    reason="validate.ps1 is the native Windows validator (see test_validator_false_positives.py)",
)

FAIL_MSG = "acx phase shim skill references are broken"
NOT_RESOLVABLE = "shim skill not resolvable by Claude Code: test-driven-development"
PASS_MSG = "acx phase shim skill references are all valid"
SKILL = "test-driven-development"


def _frontmatter_skills(text: str) -> list[str]:
    """Return the `skills:` list of a shim's YAML frontmatter (block-list form)."""
    match = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    assert match, "shim has no frontmatter"
    skills: list[str] = []
    in_skills = False
    for line in match.group(1).splitlines():
        if line.startswith("skills:"):
            assert line.strip() == "skills:", f"inline skills: list is not checked by the validators: {line!r}"
            in_skills = True
            continue
        if in_skills:
            item = re.match(r"^\s+-\s+(.+)$", line)
            if item:
                skills.append(item.group(1).strip())
            elif not line.startswith((" ", "\t")):
                in_skills = False
    return skills


def test_shipped_shims_declare_only_resolvable_skills() -> None:
    shims = sorted((ROOT / ".claude" / "agents").glob("acx-*.md"))
    assert len(shims) == 5
    for shim in shims:
        for name in _frontmatter_skills(shim.read_text(encoding="utf-8")):
            if (ROOT / ".agent" / "skills" / name).is_file():
                assert (ROOT / ".claude" / "skills" / name / "SKILL.md").is_file(), (
                    f"{shim.name} preloads {name!r}, which Claude Code cannot resolve "
                    "(no .claude/skills/<name>/SKILL.md); the preload would inject nothing"
                )


def test_no_shim_claims_skill_injection() -> None:
    # The 2026-05-04 entry in docs/architecture/skill-ecosystem.log.md keeps the old
    # claim on purpose: that log is append-only and a later entry supersedes it.
    claim = re.compile(r"skill[^.\n]{0,40}inject|inject[^.\n]{0,40}skill|skill[^。\n]{0,20}注入", re.I)
    surfaces = [
        *sorted((ROOT / ".claude" / "agents").glob("acx-*.md")),
        *sorted((ROOT / ".codex" / "agents").glob("acx-*.toml")),
        ROOT / ".agent" / "workflows" / "review.md",
        ROOT / ".agentcortex" / "bin" / "deploy.sh",
        ROOT / ".agentcortex" / "docs" / "CLAUDE_PLATFORM_GUIDE.md",
        ROOT / ".agentcortex" / "docs" / "CLAUDE_PLATFORM_GUIDE_zh-TW.md",
    ]
    for path in surfaces:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "not an injection" in line or "不是自動注入" in line:
                continue  # the guides' explicit denial
            assert not claim.search(line), f"{path.relative_to(ROOT)}:{number}: {line.strip()}"


def _deploy(td: Path) -> Path:
    target = td / "proj"
    target.mkdir()
    result = subprocess.run(
        [bash, str(DEPLOY_SH), str(target)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(ROOT),
    )
    assert result.returncode == 0, f"deploy failed:\n{result.stderr[-800:]}"
    return target


def _add_preload(target: Path, with_claude_skill: bool) -> None:
    shim = target / ".claude" / "agents" / "acx-tester.md"
    text = shim.read_text(encoding="utf-8")
    assert "skills:" not in text
    shim.write_text(text.replace("model: inherit", f"skills:\n  - {SKILL}\nmodel: inherit", 1), encoding="utf-8")
    # The framework body exists where agentic-os keeps it; the old check passed on this alone.
    assert (target / ".agents" / "skills" / SKILL / "SKILL.md").is_file()
    if with_claude_skill:
        dest = target / ".claude" / "skills" / SKILL
        dest.mkdir(parents=True)
        shutil.copyfile(target / ".agents" / "skills" / SKILL / "SKILL.md", dest / "SKILL.md")


def _run(cmd: list[str], cwd: Path) -> str:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(cwd))
    return proc.stdout + proc.stderr


def _validate_sh(target: Path) -> str:
    return _run([bash, str(target / ".agentcortex" / "bin" / "validate.sh")], target)


def _validate_ps1(target: Path) -> str:
    return _run(
        [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
         str(target / ".agentcortex" / "bin" / "validate.ps1")],
        target,
    )


@pytest.mark.slow
@requires_bash
@pytest.mark.parametrize("with_claude_skill", [False, True], ids=["agents-only", "claude-skills-copy"])
def test_validate_sh_fails_unresolvable_preload(with_claude_skill: bool) -> None:
    with tempfile.TemporaryDirectory() as td:
        target = _deploy(Path(td))
        assert PASS_MSG in _validate_sh(target)
        _add_preload(target, with_claude_skill)
        out = _validate_sh(target)
        if with_claude_skill:
            assert PASS_MSG in out and FAIL_MSG not in out, out[-1500:]
        else:
            assert FAIL_MSG in out and NOT_RESOLVABLE in out, out[-1500:]


@pytest.mark.slow
@requires_bash
@requires_windows_ps
@pytest.mark.parametrize("with_claude_skill", [False, True], ids=["agents-only", "claude-skills-copy"])
def test_validate_ps1_fails_unresolvable_preload(with_claude_skill: bool) -> None:
    with tempfile.TemporaryDirectory() as td:
        target = _deploy(Path(td))
        assert PASS_MSG in _validate_ps1(target)
        _add_preload(target, with_claude_skill)
        out = _validate_ps1(target)
        if with_claude_skill:
            assert PASS_MSG in out and FAIL_MSG not in out, out[-1500:]
        else:
            assert FAIL_MSG in out and NOT_RESOLVABLE in out, out[-1500:]
