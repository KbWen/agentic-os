"""Downstream file-preservation tiering tests (ADR-005) + override activation
structural tests (ADR-004).

Spec: docs/specs/downstream-fork-accommodation.md (AC-1..AC-10).

Behavioral tests shell out to the real deploy.sh into a temp target and assert:
  - AC-6: a user-modified framework SKILL is preserved via .acx-incoming sidecar
    (skills are scaffold-tier), and a net-new custom-* skill is never touched.
  - AC-5: a user-modified framework-authoritative core file (a rule) is
    force-updated with NO sidecar (governance must not drift).
Structural tests guard the wiring/parity against silent deletion.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest


def _lf_sha256(path: Path) -> str:
    """Return the hex SHA-256 of ``path`` after normalizing CRLF → LF.

    This mirrors what ``compute_sha256_normalized`` in deploy.sh does
    (``tr -d '\\r'`` before hashing).  Used in EOL-hash mutation guards
    to assert that the manifest stores LF-normalized hashes.
    """
    raw = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"")
    return hashlib.sha256(raw).hexdigest()


def _manifest_hash(manifest: Path, rel: str) -> str | None:
    """Parse the .agentcortex-manifest and return the hash for *rel*, or None."""
    if not manifest.exists():
        return None
    for line in manifest.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        # format: <tier> <rel_path> sha256:<hash>
        if len(parts) >= 3 and parts[1] == rel:
            h = parts[2]
            return h.removeprefix("sha256:") if h.startswith("sha256:") else h
    return None


def _set_manifest_hash(manifest: Path, rel: str, digest: str) -> None:
    lines = manifest.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        parts = line.split()
        if len(parts) >= 3 and parts[1] == rel:
            parts[2] = f"sha256:{digest}"
            lines[index] = " ".join(parts)
            break
    else:
        raise AssertionError(f"manifest row not found: {rel}")
    # Keep the manifest LF-only: this helper rewrites one row, and a CRLF manifest has
    # its own test (test_crlf_manifest_from_a_windows_checkout_updates_cleanly).
    manifest.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

# Every test here shells out to real deploy.sh/validate.sh (fidelity by design).
pytestmark = pytest.mark.slow

ROOT = Path(__file__).resolve().parents[2]
DEPLOY_SH = ROOT / ".agentcortex" / "bin" / "deploy.sh"
BOOTSTRAP = ROOT / ".agent" / "workflows" / "bootstrap.md"
DOC_GOV = ROOT / ".agentcortex" / "docs" / "guides" / "doc-governance.md"
ROUTING = ROOT / ".agent" / "workflows" / "routing.md"
VALIDATE_SH = ROOT / ".agentcortex" / "bin" / "validate.sh"
VALIDATE_PS1 = ROOT / ".agentcortex" / "bin" / "validate.ps1"
README = ROOT / "README.md"
README_ZH = ROOT / "docs" / "README_zh-TW.md"
INSTALL = ROOT / "docs" / "INSTALL.md"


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
powershell = shutil.which("powershell") or shutil.which("pwsh")
requires_powershell = pytest.mark.skipif(powershell is None, reason="PowerShell not available")


def _deploy(target: Path, env: dict | None = None) -> subprocess.CompletedProcess:
    run_env = {**os.environ, **env} if env else None
    return subprocess.run(
        [bash, str(DEPLOY_SH), str(target)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(ROOT), env=run_env,
    )


def _deploy_dry_run(target: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [bash, str(DEPLOY_SH), "--dry-run", str(target)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(ROOT),
    )


def _deploy_ps1(target: Path, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            powershell,
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ROOT / ".agentcortex" / "bin" / "deploy.ps1"),
            str(target),
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(ROOT), env={**os.environ, **env} if env else None,
    )


# ---------------------------------------------------------------------------
# Behavioral (AC-5 / AC-6) — the core of ADR-005
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("rel_path", "setup_mode", "env"),
    [
        (".github/copilot-instructions.md", "update_missing_manifest", None),
        ("installers/deploy_brain.sh", "fresh_preexisting", {"ACX_FORCE_PERFILE": "1"}),
    ],
    ids=["scaffold-update-missing-manifest", "wrapper-fresh-preexisting-perfile"],
)
@requires_bash
def test_preexisting_sidecar_file_stays_preserved_across_repeated_deploys(
    rel_path: str,
    setup_mode: str,
    env: dict[str, str] | None,
) -> None:
    """A missing manifest baseline must never turn user bytes into an overwrite grant."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        deploy_script = source_root / ".agentcortex" / "bin" / "deploy.sh"
        deploy_script.parent.mkdir(parents=True)
        shutil.copy2(DEPLOY_SH, deploy_script)

        # deploy.sh fail-closes unless the downstream current_state template is
        # present in the source repo; seed it so the precheck passes and this
        # test can exercise the sidecar-preservation path it actually targets.
        state_template = source_root / ".agentcortex" / "templates" / "current_state.md"
        state_template.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / ".agentcortex" / "templates" / "current_state.md", state_template)
        # Same for the downstream .gitattributes template (#215).
        shutil.copy2(
            ROOT / ".agentcortex" / "templates" / "downstream.gitattributes",
            state_template.parent / "downstream.gitattributes",
        )

        source = source_root / rel_path
        source.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel_path, source)

        target = Path(td) / "proj"
        target.mkdir()

        deployed = target / rel_path
        sidecar = deployed.with_name(f"{deployed.name}.acx-incoming")
        manifest = target / ".agentcortex-manifest"
        user_bytes = b"# downstream-owned file\nkeep these exact bytes\n"

        def deploy() -> subprocess.CompletedProcess:
            run_env = {**os.environ, **env} if env else None
            return subprocess.run(
                [bash, str(deploy_script), str(target)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(source_root),
                env=run_env,
            )

        if setup_mode == "update_missing_manifest":
            assert deploy().returncode == 0
            manifest_lines = manifest.read_text(encoding="utf-8").splitlines()
            manifest.write_text(
                "\n".join(
                    line
                    for line in manifest_lines
                    if not (
                        len(parts := line.split()) >= 2
                        and parts[1] == rel_path
                    )
                )
                + "\n",
                encoding="utf-8",
            )

        deployed.parent.mkdir(parents=True, exist_ok=True)
        deployed.write_bytes(user_bytes)

        first = deploy()
        assert first.returncode == 0, f"first preserving deploy failed:\n{first.stderr}"
        assert deployed.read_bytes() == user_bytes
        assert sidecar.read_bytes() == source.read_bytes()
        first_manifest_hash = _manifest_hash(manifest, rel_path)

        second = deploy()
        assert second.returncode == 0, f"second preserving deploy failed:\n{second.stderr}"
        assert deployed.read_bytes() == user_bytes, \
            "the second deploy must not overwrite pre-existing user bytes"
        assert sidecar.read_bytes() == source.read_bytes(), \
            "each deploy must refresh the upstream version in .acx-incoming"

        source_hash = _lf_sha256(source)
        assert first_manifest_hash == source_hash, \
            "the first preserving deploy must record the upstream baseline, not the user hash"
        assert _manifest_hash(manifest, rel_path) == source_hash, \
            "the preserved manifest baseline must keep later deploys from overwriting user bytes"


@requires_bash
def test_skill_edit_sidecars_and_core_rule_force_updates() -> None:
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        first = _deploy(target)
        assert first.returncode == 0, f"first deploy failed:\n{first.stderr}"
        assert (target / ".agentcortex-manifest").exists(), "manifest not created"

        skill = target / ".agents" / "skills" / "api-design" / "SKILL.md"
        rule = target / ".agent" / "rules" / "engineering_guardrails.md"
        assert skill.exists(), "framework skill not deployed"
        assert rule.exists(), "framework rule not deployed"
        assert skill.read_text(encoding="utf-8-sig").startswith("---\n"), \
            "clean-deployed canonical skills must start with YAML frontmatter"

        # User customizes a framework skill (the R1 scenario) and a core rule.
        skill.write_text(skill.read_text(encoding="utf-8") + "\n<!-- downstream edit -->\n", encoding="utf-8")
        customized_skill_bytes = skill.read_bytes()
        rule.write_text(rule.read_text(encoding="utf-8") + "\n<!-- downstream edit -->\n", encoding="utf-8")

        # A net-new custom-* skill (reserved namespace, never in framework source).
        custom = target / ".agents" / "skills" / "custom-acme" / "SKILL.md"
        custom.parent.mkdir(parents=True, exist_ok=True)
        custom.write_text("# custom-acme\nproject-only skill\n", encoding="utf-8")

        # ADR-005 amendment 2026-12-22: a sidecar means the framework changed the file since
        # the last offer, simulated by an older recorded hash.
        _set_manifest_hash(target / ".agentcortex-manifest", ".agents/skills/api-design/SKILL.md",
                           hashlib.sha256(b"an older api-design").hexdigest())

        second = _deploy(target)
        assert second.returncode == 0, f"update deploy failed:\n{second.stderr}"

        # AC-6: edited framework skill is PRESERVED via sidecar (not silently lost).
        assert skill.with_name("SKILL.md.acx-incoming").exists(), \
            "edited framework skill should produce a .acx-incoming sidecar"
        assert skill.with_name("SKILL.md.acx-incoming").read_text(encoding="utf-8-sig").startswith("---\n"), \
            "the incoming upstream scaffold must carry standards-compatible frontmatter"
        assert "<!-- downstream edit -->" in skill.read_text(encoding="utf-8"), \
            "user's skill edit must be preserved, not overwritten"
        assert skill.read_bytes() == customized_skill_bytes, \
            "the customized live Skill must remain byte-for-byte unchanged"

        # AC-6: net-new custom-* skill is never touched.
        assert custom.exists() and "project-only skill" in custom.read_text(encoding="utf-8"), \
            "custom-* skill must be preserved untouched"

        # AC-5: edited framework-authoritative core rule is FORCE-UPDATED, no sidecar.
        assert not rule.with_name("engineering_guardrails.md.acx-incoming").exists(), \
            "core rule must NOT produce a sidecar (governance must force-update)"
        assert "<!-- downstream edit -->" not in rule.read_text(encoding="utf-8"), \
            "core rule edit must be overwritten by the framework version"


@requires_bash
def test_unmodified_legacy_scaffold_upgrades_to_frontmatter_without_sidecar() -> None:
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        first = _deploy(target)
        assert first.returncode == 0, first.stderr

        rel = ".agents/skills/api-design/SKILL.md"
        skill = target / rel
        text = skill.read_text(encoding="utf-8")
        if text.startswith("---\n"):
            closing = text.find("\n---\n", 4)
            assert closing != -1, "source frontmatter must be closed"
            legacy_text = text[closing + len("\n---\n"):].lstrip("\n")
        else:
            legacy_text = text
        skill.write_text(legacy_text, encoding="utf-8")
        manifest = target / ".agentcortex-manifest"
        legacy_hash = _lf_sha256(skill)
        _set_manifest_hash(manifest, rel, legacy_hash)
        assert _manifest_hash(manifest, rel) == legacy_hash

        second = _deploy(target)
        assert second.returncode == 0, second.stderr
        assert skill.read_text(encoding="utf-8-sig").startswith("---\n"), second.stdout
        assert not skill.with_name("SKILL.md.acx-incoming").exists(), \
            "a file unchanged from its recorded legacy baseline should update in place"


@requires_bash
def test_customized_legacy_scaffold_is_byte_preserved_with_compatible_sidecar() -> None:
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        first = _deploy(target)
        assert first.returncode == 0, first.stderr

        rel = ".agents/skills/api-design/SKILL.md"
        skill = target / rel
        source_text = skill.read_text(encoding="utf-8")
        closing = source_text.find("\n---\n", 4)
        assert source_text.startswith("---\n") and closing != -1
        legacy_baseline = source_text[closing + len("\n---\n"):].lstrip("\n")

        manifest = target / ".agentcortex-manifest"
        skill.write_text(legacy_baseline, encoding="utf-8")
        _set_manifest_hash(manifest, rel, _lf_sha256(skill))
        skill.write_text(legacy_baseline + "\n<!-- downstream legacy edit -->\n", encoding="utf-8")
        customized_legacy_bytes = skill.read_bytes()

        second = _deploy(target)
        assert second.returncode == 0, second.stderr
        sidecar = skill.with_name("SKILL.md.acx-incoming")
        assert skill.read_bytes() == customized_legacy_bytes, \
            "a customized legacy Skill must never be rewritten to add frontmatter"
        assert sidecar.exists(), "the compatible upstream Skill must arrive as a sidecar"
        assert sidecar.read_text(encoding="utf-8-sig").startswith("---\n"), \
            "the incoming sidecar must be standards-compatible"


@requires_bash
def test_modified_core_rule_backs_up_to_acx_local_and_is_not_silent() -> None:
    """#173: a locally-modified core file is force-updated (ADR-005 invariant),
    but its previous version is backed up to a .acx-local sidecar and the
    overwrite is surfaced in deploy output — never silently lost."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        assert _deploy(target).returncode == 0
        rule = target / ".agent" / "rules" / "engineering_guardrails.md"
        assert rule.exists()

        marker = "<!-- downstream core tweak 173 -->"
        rule.write_text(rule.read_text(encoding="utf-8") + f"\n{marker}\n", encoding="utf-8")

        second = _deploy(target)
        assert second.returncode == 0, f"update failed:\n{second.stderr}"

        backup = rule.with_name("engineering_guardrails.md.acx-local")
        # The user's edit is recoverable from the .acx-local backup ...
        assert backup.exists(), "modified core file must back up to .acx-local"
        assert marker in backup.read_text(encoding="utf-8"), \
            "the .acx-local backup must contain the user's edit"
        # ... while the live file is force-updated (ADR-005 invariant preserved) ...
        assert marker not in rule.read_text(encoding="utf-8"), \
            "core rule must still be force-updated to the framework version"
        # ... using .acx-local, NOT .acx-incoming (parity with the AC-5 contract).
        assert not rule.with_name("engineering_guardrails.md.acx-incoming").exists()
        # ... and the overwrite is NOT silent.
        assert "acx-local" in second.stdout, \
            "deploy must surface the core overwrite (non-silent)"

        # Idempotency: a second update (file now matches framework) must NOT
        # re-flag or create another backup.
        backup.unlink()
        third = _deploy(target)
        assert third.returncode == 0
        assert not backup.exists(), \
            "unmodified core file must not be flagged as locally-modified"
        assert "acx-local" not in third.stdout


@requires_bash
def test_core_backup_not_skipped_under_cp_flag_n() -> None:
    """#173 regression: the .acx-local backup must ALWAYS land, even with
    CP_FLAG=-n. .acx-local is never auto-cleaned, so a stale one + `cp -n`
    would silently skip the backup and lose the newest local edits — exactly
    the data loss this fix closes."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        assert _deploy(target).returncode == 0
        rule = target / ".agent" / "rules" / "engineering_guardrails.md"
        backup = rule.with_name("engineering_guardrails.md.acx-local")
        base = rule.read_text(encoding="utf-8")

        # First local edit, then a no-clobber (CP_FLAG=-n) update creates .acx-local(A).
        rule.write_text(base + "\n<!-- edit A -->\n", encoding="utf-8")
        assert _deploy(target, env={"CP_FLAG": "-n"}).returncode == 0
        assert backup.exists() and "edit A" in backup.read_text(encoding="utf-8")

        # Second local edit, then another -n update. The stale backup must be
        # replaced with edit B — NOT skipped by `cp -n`.
        rule.write_text(base + "\n<!-- edit B -->\n", encoding="utf-8")
        assert _deploy(target, env={"CP_FLAG": "-n"}).returncode == 0
        bk = backup.read_text(encoding="utf-8")
        assert "edit B" in bk, "newest local edits must be backed up, not skipped under CP_FLAG=-n"
        assert "edit A" not in bk, "stale backup must be replaced, not retained"


# ---------------------------------------------------------------------------
# Brownfield first install (#188, docs/specs/brownfield-first-install-preservation.md)
# A first deploy (no manifest) into a project that already has a different file at a
# core-tier path must back the adopter's bytes up to .acx-local before replacing them.
# A minimal source keeps the per-file path fast enough to run on every platform.
# ---------------------------------------------------------------------------

_BROWNFIELD_TRACKED = ".agent/rules/engineering_guardrails.md"
_BROWNFIELD_IGNORED = ".agent/rules/security_guardrails.md"
_BROWNFIELD_UNTRACKED = ".claude/commands/plan.md"
_BROWNFIELD_EOL_ONLY = ".agent/rules/state_machine.md"
_BROWNFIELD_IDENTICAL = ".agent/workflows/review.md"
_BROWNFIELD_ABSENT = ".agent/workflows/test.md"
_BROWNFIELD_CORE = (
    _BROWNFIELD_TRACKED, _BROWNFIELD_IGNORED, _BROWNFIELD_UNTRACKED,
    _BROWNFIELD_EOL_ONLY, _BROWNFIELD_IDENTICAL, _BROWNFIELD_ABSENT,
)


def _brownfield_source(root: Path) -> Path:
    """Minimal deploy source: both entry scripts, the two required templates, a few core files."""
    bin_dir = root / ".agentcortex" / "bin"
    bin_dir.mkdir(parents=True)
    for name in ("deploy.sh", "deploy.ps1"):
        shutil.copy2(DEPLOY_SH.parent / name, bin_dir / name)
    templates = root / ".agentcortex" / "templates"
    templates.mkdir(parents=True)
    for name in ("current_state.md", "downstream.gitattributes"):
        shutil.copy2(ROOT / ".agentcortex" / "templates" / name, templates / name)
    for rel in _BROWNFIELD_CORE:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, root / rel)
    return bin_dir / "deploy.sh"


def _run_brownfield(script: Path, target: Path, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [bash, str(script), str(target)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(script.parents[2]), env={**os.environ, **env} if env else None,
    )


def _user_bytes(tag: str) -> bytes:
    """Unique CRLF bytes no framework file contains."""
    return f"# adopter-owned {tag}\r\nkeep these exact bytes ✓\r\n".encode("utf-8")


def _overwrite_line(stdout: str, rel: str) -> str | None:
    return next((line for line in stdout.splitlines() if f"[OVERWRITE] {rel} " in line), None)


@pytest.mark.parametrize("env", [None, {"ACX_FORCE_PERFILE": "1"}], ids=["batch", "per-file"])
@pytest.mark.skipif(git_path is None, reason="git not available")
@requires_bash
def test_brownfield_first_install_backs_up_preexisting_core_files(env: dict | None) -> None:
    """AC-1/2/3/5/7: tracked, untracked and gitignored originals are all recoverable
    from .acx-local without Git; the live file is the framework version; each collision
    is named; equal and EOL-only files are left alone; a repeat deploy keeps the backups."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        script = _brownfield_source(source_root)
        target = Path(td) / "proj"
        target.mkdir()

        git = ["git", "-C", str(target), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run([*git, "init", "-q"], check=True)
        (target / ".gitignore").write_text(_BROWNFIELD_IGNORED + "\n", encoding="utf-8")
        originals = {
            _BROWNFIELD_TRACKED: _user_bytes("tracked"),
            _BROWNFIELD_IGNORED: _user_bytes("ignored"),
            _BROWNFIELD_UNTRACKED: _user_bytes("untracked"),
        }
        for rel, data in originals.items():
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            (target / rel).write_bytes(data)
        upstream_eol = (source_root / _BROWNFIELD_EOL_ONLY).read_bytes()
        lf = upstream_eol.replace(b"\r\n", b"\n")
        eol_variant = lf if lf != upstream_eol else lf.replace(b"\n", b"\r\n")
        (target / _BROWNFIELD_EOL_ONLY).write_bytes(eol_variant)
        (target / _BROWNFIELD_IDENTICAL).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_root / _BROWNFIELD_IDENTICAL, target / _BROWNFIELD_IDENTICAL)
        subprocess.run([*git, "add", ".gitignore", _BROWNFIELD_TRACKED], check=True)
        subprocess.run([*git, "commit", "-qm", "adopter"], check=True)
        # The fixture really covers all three ownership states.
        assert subprocess.run([*git, "ls-files", "--error-unmatch", _BROWNFIELD_TRACKED],
                              capture_output=True).returncode == 0
        assert subprocess.run([*git, "check-ignore", "-q", _BROWNFIELD_IGNORED]).returncode == 0
        assert subprocess.run([*git, "ls-files", "--error-unmatch", _BROWNFIELD_UNTRACKED],
                              capture_output=True).returncode != 0

        first = _run_brownfield(script, target, env)
        assert first.returncode == 0, f"first install failed:\n{first.stdout}\n{first.stderr}"

        manifest = target / ".agentcortex-manifest"
        for rel, data in originals.items():
            live = target / rel
            backup = live.with_name(live.name + ".acx-local")
            assert backup.read_bytes() == data, f"{rel}: original bytes must be in .acx-local"
            assert live.read_bytes() == (source_root / rel).read_bytes(), \
                f"{rel}: core file must become the framework version"
            assert not live.with_name(live.name + ".acx-incoming").exists(), \
                f"{rel}: core tier never writes .acx-incoming"
            assert _manifest_hash(manifest, rel) == _lf_sha256(source_root / rel), \
                f"{rel}: manifest must record the normalized upstream hash"
            line = _overwrite_line(first.stdout, rel)
            assert line is not None and f"{rel}.acx-local" in line, \
                f"{rel}: the collision and its backup must be named:\n{first.stdout}"
        assert re.search(r"\b3 locally-modified core file\(s\) were force-updated", first.stdout), \
            first.stdout

        backups = sorted(p.relative_to(target).as_posix() for p in target.rglob("*.acx-local"))
        assert backups == sorted(f"{rel}.acx-local" for rel in originals), \
            "equal, EOL-only and absent destinations must not get a backup"
        for rel in (_BROWNFIELD_EOL_ONLY, _BROWNFIELD_IDENTICAL, _BROWNFIELD_ABSENT):
            assert _overwrite_line(first.stdout, rel) is None, f"{rel} must not be reported"
        assert (target / _BROWNFIELD_EOL_ONLY).read_bytes() == eol_variant, \
            "an EOL-only difference is not a collision"

        second = _run_brownfield(script, target, env)
        assert second.returncode == 0, f"repeat deploy failed:\n{second.stdout}\n{second.stderr}"
        assert "[OVERWRITE]" not in second.stdout, second.stdout
        for rel, data in originals.items():
            assert (target / f"{rel}.acx-local").read_bytes() == data, \
                f"{rel}: a repeat deploy must leave the backup intact"


# Test shim, sourced through BASH_ENV (Git for Windows' bash launcher puts /usr/bin ahead
# of any PATH entry, so a PATH shim would never be reached): refuse every *.acx-local write.
_FAILING_BACKUP_CP = """cp() {
    local last
    for last in "$@"; do :; done
    case "$last" in *.acx-local) echo "cp shim: refusing $last" >&2; return 1 ;; esac
    command cp "$@"
}
"""


@pytest.mark.parametrize("env", [None, {"ACX_FORCE_PERFILE": "1"}], ids=["batch", "per-file"])
@requires_bash
def test_brownfield_backup_failure_stops_before_overwrite(env: dict | None) -> None:
    """AC-4: if the backup cannot be written, the original stays in place, the deploy
    exits nonzero, and neither a success summary nor a manifest is published."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        script = _brownfield_source(source_root)
        shim = Path(td) / "failing_backup_cp.sh"
        shim.write_bytes(_FAILING_BACKUP_CP.encode("utf-8"))
        target = Path(td) / "proj"
        rule = target / _BROWNFIELD_TRACKED
        rule.parent.mkdir(parents=True)
        original = _user_bytes("backup-failure")
        rule.write_bytes(original)

        run_env = {**(env or {}), "BASH_ENV": shim.as_posix()}
        result = _run_brownfield(script, target, run_env)

        assert "cp shim: refusing" in result.stderr, \
            f"the shim must actually intercept the backup copy:\n{result.stderr}"
        assert result.returncode != 0, "a failed backup must fail the deploy"
        assert rule.read_bytes() == original, "the original must not be replaced"
        error = next((line for line in result.stderr.splitlines()
                      if line.startswith("ERROR: could not back up")), "")
        assert _BROWNFIELD_TRACKED in error, \
            f"deploy's own error must name the affected file:\n{result.stderr}"
        assert "deployed successfully" not in result.stdout
        assert not (target / ".agentcortex-manifest").exists(), \
            "no completed manifest after a failed backup"


@pytest.mark.parametrize("env", [None, {"ACX_FORCE_PERFILE": "1"}], ids=["batch", "per-file"])
@requires_bash
def test_brownfield_existing_backup_stops_before_overwrite(env: dict | None) -> None:
    """AC-6 (amended 2026-10-05): without a manifest, deploy cannot tell whether an existing
    .acx-local holds the adopter's only original, so it stops before touching that file."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        script = _brownfield_source(source_root)
        target = Path(td) / "proj"
        rule = target / _BROWNFIELD_TRACKED
        backup = rule.with_name(rule.name + ".acx-local")
        rule.parent.mkdir(parents=True)
        current, older = _user_bytes("current"), _user_bytes("older backup")
        rule.write_bytes(current)
        backup.write_bytes(older)

        result = _run_brownfield(script, target, env)
        assert result.returncode != 0, "an existing backup must stop a first install"
        assert rule.read_bytes() == current, "the live file must not be replaced"
        assert backup.read_bytes() == older, "the existing backup must not be overwritten"
        error = next((line for line in result.stderr.splitlines() if line.startswith("ERROR:")), "")
        assert f"{_BROWNFIELD_TRACKED}.acx-local" in error, result.stderr
        assert "deployed successfully" not in result.stdout
        assert not (target / ".agentcortex-manifest").exists()

        backup.unlink()  # the adopter moves the old backup aside and re-runs
        retry = _run_brownfield(script, target, env)
        assert retry.returncode == 0, f"retry failed:\n{retry.stdout}\n{retry.stderr}"
        assert backup.read_bytes() == current


@requires_bash
def test_brownfield_interrupted_install_retried_from_newer_source_keeps_original() -> None:
    """Pre-mortem story: a first install stops partway (no manifest); the retry runs from a
    newer framework version. The adopter's original must still exist afterwards."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        script = _brownfield_source(source_root)
        shim = Path(td) / "failing_backup_cp.sh"
        shim.write_bytes(_FAILING_BACKUP_CP.replace("*.acx-local)", "*plan.md.acx-local)").encode("utf-8"))
        target = Path(td) / "proj"
        originals = {_BROWNFIELD_TRACKED: _user_bytes("rule"), _BROWNFIELD_UNTRACKED: _user_bytes("plan")}
        for rel, data in originals.items():
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            (target / rel).write_bytes(data)

        first = _run_brownfield(script, target, {"BASH_ENV": shim.as_posix()})
        assert first.returncode != 0 and "cp shim: refusing" in first.stderr, first.stderr
        assert not (target / ".agentcortex-manifest").exists()

        newer = source_root / _BROWNFIELD_TRACKED
        newer.write_bytes(newer.read_bytes() + b"\n<!-- newer framework release -->\n")
        _run_brownfield(script, target)
        _run_brownfield(script, target)  # an adopter may simply re-run again

        found = [p for p in target.rglob("*") if p.is_file() and p.read_bytes() == originals[_BROWNFIELD_TRACKED]]
        assert found, "the adopter's original rule bytes must survive the retries"


@pytest.mark.parametrize("cp_flag", ["", "-n"], ids=["default", "cp-n"])
@requires_bash
def test_brownfield_cp_flag_backs_up_and_reports_truthfully(cp_flag: str) -> None:
    """AC-3/AC-6: the backup is written whatever CP_FLAG says, and CP_FLAG=-n is not
    reported as an overwrite it did not perform."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        script = _brownfield_source(source_root)
        target = Path(td) / "proj"
        rule = target / _BROWNFIELD_TRACKED
        backup = rule.with_name(rule.name + ".acx-local")
        rule.parent.mkdir(parents=True)
        original = _user_bytes("current")
        rule.write_bytes(original)

        result = _run_brownfield(script, target, {"CP_FLAG": cp_flag})
        assert result.returncode == 0, f"deploy failed:\n{result.stdout}\n{result.stderr}"
        assert backup.read_bytes() == original, "the backup must hold the pre-deploy bytes"
        if cp_flag == "-n":
            assert rule.read_bytes() == original, "-n keeps the live file"
            assert _overwrite_line(result.stdout, _BROWNFIELD_TRACKED) is None, \
                f"an overwrite that did not happen must not be reported:\n{result.stdout}"
            assert f"{_BROWNFIELD_TRACKED}.acx-local" in result.stdout, \
                "the backup that was written must still be named"
        else:
            assert rule.read_bytes() == (source_root / _BROWNFIELD_TRACKED).read_bytes()
            assert _overwrite_line(result.stdout, _BROWNFIELD_TRACKED) is not None, result.stdout


# ---------------------------------------------------------------------------
# CP_FLAG on an update (#221): `cp -i` must take its answer from the caller's stdin,
# never from the list deploy.sh is iterating, and a copy that -n or a "no" skipped
# must not be reported, counted or recorded as delivered.
# ---------------------------------------------------------------------------

_CP_FLAG_SKILL = (".agents/skills/cp-flag-probe/SKILL.md", ".agents/skills/cp-flag-probe/notes.md")


def _manifest_rows(target: Path) -> set[str]:
    text = (target / ".agentcortex-manifest").read_text(encoding="utf-8")
    return {parts[1] for parts in map(str.split, text.splitlines())
            if len(parts) >= 3 and parts[0] in ("core", "scaffold", "wrapper")}


def _cp_flag_update_fixture(td: str, changed: tuple[str, ...]) -> tuple[Path, Path, Path, dict[str, bytes]]:
    """Installed project whose next deploy replaces each file in *changed*.

    The core rule, when changed, also carries a local edit (the #173 backup path)."""
    source_root = Path(td) / "source"
    script = _brownfield_source(source_root)
    for rel in _CP_FLAG_SKILL:
        (source_root / rel).parent.mkdir(parents=True, exist_ok=True)
        (source_root / rel).write_bytes(f"# {rel}\n".encode("utf-8"))
    target = Path(td) / "proj"
    target.mkdir()
    first = _run_brownfield(script, target)
    assert first.returncode == 0, f"install failed:\n{first.stdout}\n{first.stderr}"
    if _BROWNFIELD_TRACKED in changed:
        (target / _BROWNFIELD_TRACKED).write_bytes(_user_bytes("edit"))
    before = {rel: (target / rel).read_bytes() for rel in changed}
    for rel in changed:
        (source_root / rel).write_bytes((source_root / rel).read_bytes() + b"\n<!-- newer -->\n")
    return source_root, script, target, before


# One prompt per run: GNU `cp -i` reads a whole buffer from a piped stdin, so a second
# prompt would see EOF however many answers are queued (a terminal does not do this).
# The skill file is copied inside a `find` loop on the per-file path, the core rule is not.
@pytest.mark.parametrize("prompted", [_BROWNFIELD_TRACKED, _CP_FLAG_SKILL[0]], ids=["core", "skill"])
@pytest.mark.parametrize("answer", ["y", "n"])
@pytest.mark.parametrize("env", [{}, {"ACX_FORCE_PERFILE": "1"}], ids=["batch", "per-file"])
@requires_bash
def test_cp_flag_i_reads_answers_from_stdin_not_the_deploy_list(env: dict, answer: str, prompted: str) -> None:
    with tempfile.TemporaryDirectory() as td:
        source_root, script, target, before = _cp_flag_update_fixture(td, (prompted,))
        rows = _manifest_rows(target)

        result = subprocess.run(
            [bash, str(script), str(target)], input=f"{answer}\n",
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(source_root), env={**os.environ, **env, "CP_FLAG": "-i"}, timeout=180,
        )
        assert result.returncode == 0, f"deploy failed:\n{result.stdout}\n{result.stderr}"
        assert result.stderr.count("overwrite") == 1, f"expected exactly one prompt:\n{result.stderr}"
        assert _manifest_rows(target) == rows, "every file must still be deployed and recorded"
        live = (target / prompted).read_bytes()
        if answer == "y":
            assert live == (source_root / prompted).read_bytes(), f"'y' must replace {prompted}"
            assert "[KEPT]" not in result.stdout, result.stdout
        else:
            assert live == before[prompted], f"'n' must keep {prompted}"
            assert f"[KEPT] {prompted} " in result.stdout, result.stdout
        if prompted == _BROWNFIELD_TRACKED:
            overwrite = _overwrite_line(result.stdout, _BROWNFIELD_TRACKED)
            assert (overwrite is not None) == (answer == "y"), result.stdout


@pytest.mark.parametrize("env", [{}, {"ACX_FORCE_PERFILE": "1"}], ids=["batch", "per-file"])
@requires_bash
def test_cp_flag_n_update_reports_and_records_only_what_was_delivered(env: dict) -> None:
    with tempfile.TemporaryDirectory() as td:
        source_root, script, target, before = _cp_flag_update_fixture(td, (_BROWNFIELD_TRACKED, *_CP_FLAG_SKILL))
        manifest = target / ".agentcortex-manifest"
        old_hash = _manifest_hash(manifest, _BROWNFIELD_TRACKED)

        result = _run_brownfield(script, target, {**env, "CP_FLAG": "-n"})
        assert result.returncode == 0, f"deploy failed:\n{result.stdout}\n{result.stderr}"
        assert (target / _BROWNFIELD_TRACKED).read_bytes() == before[_BROWNFIELD_TRACKED]
        assert _overwrite_line(result.stdout, _BROWNFIELD_TRACKED) is None, \
            f"an overwrite that did not happen must not be reported:\n{result.stdout}"
        assert f"[KEPT] {_BROWNFIELD_TRACKED} " in result.stdout, result.stdout
        assert "/ 3 kept by CP_FLAG /" in result.stdout, result.stdout
        assert "force-updated" not in result.stdout, result.stdout
        assert _manifest_hash(manifest, _BROWNFIELD_TRACKED) == old_hash, \
            "a kept file must keep its previous manifest hash"

        # The difference is still detected, so a default deploy force-updates it with a backup.
        again = _run_brownfield(script, target, env or None)
        assert again.returncode == 0, f"deploy failed:\n{again.stdout}\n{again.stderr}"
        assert (target / _BROWNFIELD_TRACKED).read_bytes() == (source_root / _BROWNFIELD_TRACKED).read_bytes()
        backup = target / (_BROWNFIELD_TRACKED + ".acx-local")
        assert backup.read_bytes() == before[_BROWNFIELD_TRACKED]
        for rel in _CP_FLAG_SKILL:  # kept scaffold files update too, with no sidecar
            assert (target / rel).read_bytes() == (source_root / rel).read_bytes(), rel
            assert not (target / (rel + ".acx-incoming")).exists(), rel


@pytest.mark.parametrize("env", [{}, {"ACX_FORCE_PERFILE": "1"}], ids=["batch", "per-file"])
@requires_bash
def test_cp_flag_i_failed_copy_stops_the_deploy(env: dict) -> None:
    """A copy that fails (read-only target answered "y") is an error, never [KEPT]."""
    import stat
    with tempfile.TemporaryDirectory() as td:
        source_root, script, target, _ = _cp_flag_update_fixture(td, (_CP_FLAG_SKILL[0],))
        locked = target / _CP_FLAG_SKILL[0]
        locked.chmod(stat.S_IREAD)
        try:
            if os.access(locked, os.W_OK):
                pytest.skip("cannot make the target read-only here (running as root?)")
            result = subprocess.run(
                [bash, str(script), str(target)], input="y\n",
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                cwd=str(source_root), env={**os.environ, **env, "CP_FLAG": "-i"}, timeout=180,
            )
        finally:
            locked.chmod(stat.S_IREAD | stat.S_IWRITE)
        assert result.returncode != 0, f"a failed copy must stop the deploy:\n{result.stdout}"
        assert f"[KEPT] {_CP_FLAG_SKILL[0]}" not in result.stdout, result.stdout


@requires_powershell
@requires_bash
def test_brownfield_first_install_via_deploy_ps1() -> None:
    """AC-7: the Windows wrapper inherits the same first-install backup."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        script = _brownfield_source(source_root)
        target = Path(td) / "proj"
        rule = target / _BROWNFIELD_TRACKED
        rule.parent.mkdir(parents=True)
        original = _user_bytes("ps1")
        rule.write_bytes(original)

        result = subprocess.run(
            [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(script.with_name("deploy.ps1")), str(target)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(source_root),
        )
        assert result.returncode == 0, f"deploy.ps1 failed:\n{result.stdout}\n{result.stderr}"
        assert rule.with_name(rule.name + ".acx-local").read_bytes() == original
        assert rule.read_bytes() == (source_root / _BROWNFIELD_TRACKED).read_bytes()
        assert _overwrite_line(result.stdout, _BROWNFIELD_TRACKED) is not None, result.stdout


def test_deploy_gitignores_acx_local_sidecar() -> None:
    """#173: the .acx-local backup is deploy-generated; it must be in the
    managed downstream .gitignore block (parity with *.acx-incoming) so it
    does not pollute the downstream working tree."""
    s = DEPLOY_SH.read_text(encoding="utf-8")
    assert "*.acx-local" in s, "deploy.sh must add *.acx-local to the managed .gitignore block"


def _deploy_ignore_block_and_managed_table() -> tuple[list[str], set[str]]:
    """Parse the two halves of deploy.sh's .gitignore handling separately:
    the entries write_downstream_ignore_block() emits, and the managed[]
    table strip_managed_ignore_blocks() removes on the next deploy."""
    s = DEPLOY_SH.read_text(encoding="utf-8")
    heredoc = re.search(r"write_downstream_ignore_block\(\) \{\n\s*cat <<'EOT'\n(.*?)\nEOT\n", s, re.S)
    assert heredoc, "could not locate the heredoc in write_downstream_ignore_block()"
    entries = [
        line for line in heredoc.group(1).splitlines()
        if line.strip() and not line.startswith("#")
    ]
    managed = set(re.findall(r'managed\["([^"]+)"\] = 1', s))
    assert entries and managed, "parsed an empty ignore block or managed[] table"
    return entries, managed


def test_deploy_ignore_block_entries_are_all_strippable() -> None:
    """PR #435 review: every entry deploy.sh writes into the managed .gitignore
    block must also be in the managed[] strip table. A missing entry ends the
    strip at that line on the next deploy, so the rest of the old block
    survives outside the markers and the adopter's .gitignore grows every time."""
    entries, managed = _deploy_ignore_block_and_managed_table()
    missing = [e for e in entries if e not in managed]
    assert not missing, f"add these to managed[] in strip_managed_ignore_blocks(): {missing}"


def test_deploy_ignores_framework_bytecode_in_framework_namespace_only() -> None:
    """#430: validate.sh runs the framework's Python tools, which write
    __pycache__/ into the adopter's tree and get staged by the banner's own
    `git add .agentcortex/`. The block ignores that bytecode inside the
    framework namespace only, so it must cover every .py deploy ships."""
    entries, _ = _deploy_ignore_block_and_managed_table()
    assert ".agentcortex/**/__pycache__/" in entries
    for repo_wide in ("__pycache__/", "*.pyc"):
        assert repo_wide not in entries, (
            f"{repo_wide} would also ignore the adopter's own files; keep the pattern framework-scoped"
        )
    deployed_py = [
        parts[1] for parts in (line.split() for line in DEPLOY_MANIFEST_GOLDEN.read_text(encoding="utf-8").splitlines())
        if len(parts) >= 2 and parts[1].endswith(".py")
    ]
    assert deployed_py, "golden lists no deployed .py files; the coverage check would pass vacuously"
    uncovered = [p for p in deployed_py if not p.startswith(".agentcortex/")]
    assert not uncovered, f"deployed .py outside .agentcortex/ is not covered by the bytecode ignore: {uncovered}"


@requires_bash
@pytest.mark.skipif(git_path is None, reason="git not available")
def test_redeploy_leaves_gitignore_unchanged_and_adopter_policy_alone() -> None:
    """#430 / PR #435: a second deploy must write a byte-identical .gitignore,
    keep the adopter's own rules, ignore framework bytecode, and leave the
    adopter's own bytecode to the adopter's own rules."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        subprocess.run([git_path, "init", "-q", str(target)], check=True)
        adopter_rules = "node_modules/\ndist/\n"
        gitignore = target / ".gitignore"
        gitignore.write_bytes(adopter_rules.encode("utf-8"))

        assert _deploy(target).returncode == 0, "first deploy failed"
        first = gitignore.read_bytes()
        assert _deploy(target).returncode == 0, "second deploy failed"
        assert gitignore.read_bytes() == first, "re-deploy changed .gitignore"
        assert first.decode("utf-8").replace("\r\n", "\n").startswith(adopter_rules), \
            "adopter's own ignore rules must stay first and verbatim"

        framework_pyc = target / ".agentcortex" / "tools" / "__pycache__" / "guard_context_write.cpython-314.pyc"
        adopter_pyc = target / "app" / "__pycache__" / "main.cpython-314.pyc"
        for pyc in (framework_pyc, adopter_pyc):
            pyc.parent.mkdir(parents=True, exist_ok=True)
            pyc.write_bytes(b"")

        # Judge only the target's .gitignore: a developer's global excludes file
        # (commonly listing __pycache__/) would otherwise decide the result.
        no_global_excludes = Path(td) / "empty-excludes"
        no_global_excludes.write_text("", encoding="utf-8")

        def ignored(path: Path) -> bool:
            rel = path.relative_to(target).as_posix()
            return subprocess.run([
                git_path, "-c", f"core.excludesFile={no_global_excludes.as_posix()}",
                "-C", str(target), "check-ignore", "-q", rel,
            ]).returncode == 0

        assert ignored(framework_pyc), "framework bytecode must be ignored"
        assert not ignored(adopter_pyc), "the adopter's own bytecode must be left to the adopter's rules"


@requires_powershell
def test_deploy_ps1_entrypoint_resolves_real_bash() -> None:
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        result = _deploy_ps1(target)
        assert result.returncode == 0, (
            f"deploy.ps1 failed:\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
        assert (target / ".agentcortex-manifest").exists(), "deploy.ps1 should create manifest"
        skill_files = sorted((target / ".agents" / "skills").glob("*/SKILL.md"))
        canonical_ids = {path.parent.name for path in skill_files}
        stub_ids = {
            path.name
            for path in (target / ".agent" / "skills").iterdir()
            if path.is_file() and not path.name.startswith(".")
        }
        metadata_ids = {
            path.parents[1].name
            for path in (target / ".agents" / "skills").glob("*/agents/openai.yaml")
        }
        assert len(canonical_ids) == 13
        assert stub_ids == canonical_ids
        assert metadata_ids == canonical_ids
        assert all(path.read_bytes().startswith(b"---\n") for path in skill_files)


@requires_powershell
def test_deploy_ps1_rejects_a_bash_that_cannot_run_deploy_sh() -> None:
    """`bash --version` does not prove a candidate can run deploy.sh.

    A bare `<git>/usr/bin/bash.exe` answers --version with exit 0 but resolves no
    coreutils, so deploy.sh dies at `dirname` (line 4) with exit 127 and writes no
    manifest. Resolve-BashLauncher lists that path second, so any Git layout
    without `bin/bash.exe` selects it. Build a Git-shaped root whose ONLY bash is
    the bare one, put its `cmd` directory first on PATH so the resolver derives it
    ahead of the static fallbacks, and assert the wrapper still deploys — i.e. it
    rejected the unusable candidate and fell through instead of selecting it.

    Red before the fix: exit 127, no manifest.
    """
    bare = Path(r"C:\Program Files\Git\usr\bin\bash.exe")
    good = Path(r"C:\Program Files\Git\bin\bash.exe")
    if not bare.is_file() or not good.is_file():
        pytest.skip("standard Git for Windows layout required")

    # Premise: the bare launcher really is unusable for the shipped scripts.
    premise = subprocess.run(
        [str(bare), "-c", "command -v dirname"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if premise.returncode == 0:
        pytest.skip("this Git build resolves coreutils from usr/bin/bash — hazard absent")

    with tempfile.TemporaryDirectory() as td:
        fake_root = Path(td) / "FakeGit"
        (fake_root / "cmd").mkdir(parents=True)
        (fake_root / "usr").mkdir()
        # A junction, not a copy: the bare bash needs its sibling msys DLLs to run
        # at all, and `<fake>/bin/bash.exe` must stay absent so the resolver falls
        # to the usr/bin candidate.
        junction = fake_root / "usr" / "bin"
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(junction), str(bare.parent)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        try:
            if not (junction / "bash.exe").is_file():
                pytest.skip("could not create a directory junction to build the fake Git root")
            # Get-Command git must resolve INTO the fake root so $gitRoot derives from it.
            (fake_root / "cmd" / "git.cmd").write_bytes(
                b'@echo off\r\n"%ProgramFiles%\\Git\\cmd\\git.exe" %*\r\n'
            )

            target = Path(td) / "proj"
            target.mkdir()
            result = _deploy_ps1(target, env={"PATH": f"{fake_root / 'cmd'}{os.pathsep}{os.environ['PATH']}"})

            assert result.returncode == 0, (
                "deploy.ps1 selected a bash that cannot run deploy.sh\n"
                f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
            )
            assert (target / ".agentcortex-manifest").exists(), "no manifest — the unusable candidate was used"
        finally:
            # Drop the reparse point BEFORE TemporaryDirectory cleanup. A recursive
            # delete that follows the junction would wipe the real Git usr/bin;
            # os.path.islink() reports False for junctions, and only Python >=3.12
            # shutil.rmtree recognises them, so this cannot be left to the runtime.
            # os.rmdir removes the junction itself and never touches its target.
            if junction.is_dir():
                os.rmdir(junction)


def test_both_powershell_entrypoints_share_the_launcher_acceptance_probe() -> None:
    """`installers/deploy_brain.ps1` carries its own copy of Resolve-BashLauncher.
    The e2e test above can only exercise `.agentcortex/bin/deploy.ps1`, so fixing
    one copy and leaving the other is a silent regression. Pin both to the same
    acceptance probe."""
    probe = "command -v dirname >/dev/null 2>&1 && command -v mktemp >/dev/null 2>&1"
    for entrypoint in (
        ROOT / ".agentcortex" / "bin" / "deploy.ps1",
        ROOT / "installers" / "deploy_brain.ps1",
    ):
        text = entrypoint.read_text(encoding="utf-8")
        assert probe in text, f"{entrypoint.name}: launcher acceptance probe missing"
        assert "& $candidate --version" not in text, (
            f"{entrypoint.name}: `bash --version` accepts a launcher that cannot run deploy.sh"
        )


@requires_bash
def test_deployed_governance_referenced_tools_are_deployed() -> None:
    """Regression: every `.agentcortex/tools/<name>.py` that a DEPLOYED governance
    doc instructs a downstream agent to run MUST itself be deployed. The runtime-
    tools whitelist in deploy.sh is hand-maintained, so a new feature that adds a
    workflow tool but forgets the whitelist ships a dangling `python ...` command
    that fails with 'No such file' in every downstream bootstrap/review.
    Found via downstream simulation (recover_worklog_lock.py + lint_spec_drift.py
    were referenced by bootstrap.md / review.md but absent from the deployed tree).
    """
    import re

    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        assert _deploy(target).returncode == 0, "deploy failed"

        # GEMINI.md ships alongside AGENTS.md/CLAUDE.md (deploy.sh tiers all three as
        # scaffold and copies them at the same site) but was missing from this scan
        # set, so a dangling tool path cited from the Gemini adapter shipped green.
        gov_files: list[Path] = [
            target / "AGENTS.md",
            target / "CLAUDE.md",
            target / "GEMINI.md",
        ]
        for sub in (".agent/workflows", ".agent/rules"):
            d = target / sub
            if d.exists():
                gov_files.extend(sorted(d.glob("*.md")))

        pat = re.compile(r"\.agentcortex/tools/([A-Za-z0-9_]+\.py)")
        referenced: set[str] = set()
        for f in gov_files:
            if f.exists():
                referenced.update(pat.findall(f.read_text(encoding="utf-8")))

        tools_dir = target / ".agentcortex" / "tools"
        missing = sorted(name for name in referenced if not (tools_dir / name).exists())
        assert not missing, (
            "deployed governance docs reference tools that deploy.sh did not ship "
            f"(add them to the runtime_tools whitelist in deploy.sh): {missing}"
        )
        # Sanity: the two tools this regression was opened for are now shipped.
        assert (tools_dir / "recover_worklog_lock.py").exists()
        assert (tools_dir / "lint_spec_drift.py").exists()


@requires_bash
def test_downstream_current_state_comes_from_template_only() -> None:
    """AC-1: downstream runtime SSoT must be seeded from the template, never from
    the source repo's live `.agentcortex/context/current_state.md`."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        first = _deploy(target)
        assert first.returncode == 0, f"deploy failed:\n{first.stderr}"

        deployed = target / ".agentcortex" / "context" / "current_state.md"
        template = ROOT / ".agentcortex" / "templates" / "current_state.md"
        source_live = ROOT / ".agentcortex" / "context" / "current_state.md"
        assert deployed.read_text(encoding="utf-8") == template.read_text(encoding="utf-8")
        assert deployed.read_text(encoding="utf-8") != source_live.read_text(encoding="utf-8")
        assert "Self-managed Agent OS for AI coding agents" not in deployed.read_text(encoding="utf-8")


@requires_bash
def test_deploy_fails_closed_when_current_state_template_missing() -> None:
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        deploy_script = source_root / ".agentcortex" / "bin" / "deploy.sh"
        live_state = source_root / ".agentcortex" / "context" / "current_state.md"
        deploy_script.parent.mkdir(parents=True)
        live_state.parent.mkdir(parents=True)
        shutil.copy2(DEPLOY_SH, deploy_script)
        live_state.write_text("source live state must never deploy\n", encoding="utf-8")

        target = Path(td) / "proj"
        target.mkdir()
        result = subprocess.run(
            [bash, str(deploy_script), str(target)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(source_root),
        )

        assert result.returncode != 0
        assert "Missing downstream current_state template" in result.stderr
        assert not (target / ".agentcortex" / "context" / "current_state.md").exists()


@requires_bash
def test_deploy_fails_closed_when_gitattributes_template_missing() -> None:
    """#215: without the downstream template, deploy must refuse rather than install the
    source repository's own repo-wide .gitattributes."""
    with tempfile.TemporaryDirectory() as td:
        source_root = Path(td) / "source"
        deploy_script = source_root / ".agentcortex" / "bin" / "deploy.sh"
        templates = source_root / ".agentcortex" / "templates"
        deploy_script.parent.mkdir(parents=True)
        templates.mkdir(parents=True)
        shutil.copy2(DEPLOY_SH, deploy_script)
        shutil.copy2(ROOT / ".agentcortex" / "templates" / "current_state.md", templates / "current_state.md")
        (source_root / ".gitattributes").write_text("*.md text eol=lf\n", encoding="utf-8")

        target = Path(td) / "proj"
        target.mkdir()
        result = subprocess.run(
            [bash, str(deploy_script), str(target)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(source_root),
        )

        assert result.returncode != 0
        assert "Missing downstream .gitattributes template" in result.stderr
        assert not (target / ".gitattributes").exists()


@requires_bash
def test_dry_run_leaves_a_missing_target_missing(tmp_path: Path) -> None:
    """The guides say the preview changes nothing; it used to create the target folder."""
    target = tmp_path / "a" / "b"
    result = _deploy_dry_run(target)
    assert result.returncode == 0, result.stderr
    assert "[DRY RUN]" in result.stdout
    assert list(tmp_path.iterdir()) == []


@requires_bash
def test_dry_run_discloses_generated_current_state_artifact() -> None:
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        result = _deploy_dry_run(target)
        assert result.returncode == 0, f"dry-run failed:\n{result.stderr}"
        assert ".agentcortex/context/current_state.md" in result.stdout
        assert ".agentcortex/templates/current_state.md" in result.stdout


def test_source_and_downstream_ignore_guard_receipt_directory() -> None:
    source_ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    deploy_sh = DEPLOY_SH.read_text(encoding="utf-8")
    assert ".agentcortex/context/.guard_receipts/" in source_ignore
    assert ".agentcortex/context/.guard_receipts/" in deploy_sh


@pytest.mark.docs_pin
def test_text_only_install_does_not_copy_runtime_context() -> None:
    install = INSTALL.read_text(encoding="utf-8")
    text_only = install.split("<summary><b>Text-only usage", 1)[1].split("</details>", 1)[0]
    assert "Copy the `.agent/`, `.agents/`, and `AGENTS.md` files" in text_only
    assert "copy `.agentcortex/context/`" not in text_only
    assert "templates/current_state.md" in text_only


@requires_bash
def test_downstream_adaptability_files_deploy_at_correct_tier() -> None:
    """PR #238 (ADR-007/008): the new safety-floor + credential tools ship core
    (force-update, reach all downstream); the committed AGENTS.safety.md nucleus
    ships core; the present-only downstream-capabilities.yaml is NEVER shipped."""
    deploy_sh = (ROOT / ".agentcortex" / "bin" / "deploy.sh").read_text(encoding="utf-8")
    # AC-S5: scan_credentials.py in BOTH whitelist spots (the L725 string + the array)
    assert deploy_sh.count("scan_credentials.py") >= 2, "scan_credentials.py must be in both deploy.sh whitelist spots"
    for tool in ("credential_floor.sh", "credential_floor.ps1",
                 "generate_safety_nucleus.py", "validate_downstream_capabilities.py"):
        assert tool in deploy_sh, f"{tool} missing from deploy.sh runtime whitelist"

    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        assert _deploy(target).returncode == 0, "deploy failed"
        tools = target / ".agentcortex" / "tools"
        # AC-S5: scanner + floors + generators are deployed
        for tool in ("scan_credentials.py", "credential_floor.sh", "credential_floor.ps1",
                     "generate_safety_nucleus.py", "validate_downstream_capabilities.py"):
            assert (tools / tool).exists(), f"{tool} not deployed (AC-S5)"
        # AC-S2: the committed safety nucleus ships as a core file
        assert (target / ".agentcortex" / "AGENTS.safety.md").exists(), "AGENTS.safety.md not deployed (AC-S2)"
        # AC-D12: the present-only capabilities file is NEVER shipped
        assert not (target / ".agentcortex" / "context" / "private" / "downstream-capabilities.yaml").exists(), \
            "downstream-capabilities.yaml must never be shipped (AC-D12)"


def test_downstream_capabilities_yaml_is_gitignored() -> None:
    """AC-D12 (inherent): downstream-capabilities.yaml lives under the gitignored
    .agentcortex/context/private/ tree, so deploy/commit never touch it."""
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".agentcortex/context/private/" in gitignore, \
        "context/private/ must be gitignored so downstream-capabilities.yaml is never committed/shipped"


@requires_bash
def test_deploy_does_not_scaffold_docs_architecture() -> None:
    """`docs/architecture/` is intentionally capability-by-presence, NOT a fixed
    anchor like docs/adr/ + docs/specs/. It is created on demand by /app-init;
    bootstrap.md keys the "skip all Domain Doc steps, zero extra reads"
    optimization on its ABSENCE. Scaffolding it empty on deploy would silently
    flip that optimization off for every downstream project. This guard locks in
    the no-scaffold design so a well-meaning "fix" cannot regress it.
    (engineering_guardrails.md §4.2 / bootstrap.md capability-by-presence.)
    """
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        assert _deploy(target).returncode == 0, "deploy failed"

        # The two fixed anchors ARE scaffolded ...
        assert (target / "docs" / "adr").is_dir(), "docs/adr/ is a fixed anchor"
        assert (target / "docs" / "specs").is_dir(), "docs/specs/ is a fixed anchor"
        # ... but docs/architecture/ must NOT be (capability-by-presence).
        assert not (target / "docs" / "architecture").exists(), (
            "deploy must NOT scaffold docs/architecture/ — it is created on demand "
            "by /app-init; its absence drives bootstrap's zero-read optimization"
        )


# ---------------------------------------------------------------------------
# Structural — guard the wiring + cross-platform parity against silent drift
# ---------------------------------------------------------------------------

def test_deploy_classifies_skills_as_scaffold() -> None:
    s = DEPLOY_SH.read_text(encoding="utf-8")
    assert ".agent/skills/*|.agents/skills/*) echo \"scaffold\"" in s, \
        "deploy.sh must classify skills as scaffold (ADR-005)"


def test_bootstrap_ships_override_load_step() -> None:
    assert "Load Override Layer" in BOOTSTRAP.read_text(encoding="utf-8")


def test_doc_governance_override_is_active() -> None:
    txt = DOC_GOV.read_text(encoding="utf-8")
    assert "soft-launch" not in txt.split("## Override Layer", 1)[-1].split("##", 1)[0], \
        "override section must no longer be labeled soft-launch"
    assert "MUST read override files at session start" in txt


def test_routing_reserves_custom_namespace() -> None:
    txt = ROUTING.read_text(encoding="utf-8")
    assert "ship a skill whose name begins with" in txt and "custom-" in txt


def test_validators_check_override_step_parity() -> None:
    assert "Load Override Layer" in VALIDATE_SH.read_text(encoding="utf-8")
    assert "Load Override Layer" in VALIDATE_PS1.read_text(encoding="utf-8")


@pytest.mark.docs_pin
def test_readme_fork_guidance_parity() -> None:
    """Fork/clone customization guidance (ADR-004/ADR-005) must stay reachable
    from both language entry points. Both READMEs are landing pages; the
    guidance lives in the install guide of their language, which they link."""
    readme = README.read_text(encoding="utf-8")
    install = (ROOT / "docs" / "INSTALL.md").read_text(encoding="utf-8")
    assert "Customizing without conflicts" in install
    assert "(docs/INSTALL.md)" in readme
    assert "(INSTALL_zh-TW.md)" in README_ZH.read_text(encoding="utf-8")


def test_the_chinese_install_guide_keeps_step_with_the_english_one() -> None:
    """Its commands are the English ones, byte for byte, and no section is missing (#244)."""
    en, zh = ((ROOT / "docs" / name).read_text(encoding="utf-8") for name in ("INSTALL.md", "INSTALL_zh-TW.md"))
    fences = [re.findall(r"(?ms)^```.*?^```", text) for text in (en, zh)]
    assert fences[0] == fences[1]
    prose = [re.sub(r"(?ms)^```.*?^```", "", text) for text in (en, zh)]
    levels = [re.findall(r"(?m)^#+(?= )", text) for text in prose]
    assert levels[0] == levels[1]
    names = [sorted(re.findall(r"`[^`\n]+`", text)) for text in prose]  # commands, files, settings, versions
    assert names[0] == names[1]


def test_framework_ships_no_custom_namespace_skill() -> None:
    """ADR-005 contract: the framework MUST NEVER ship a skill under the reserved
    custom-* downstream namespace. Regression guard (G-005) so a future framework
    PR adding such a skill fails CI instead of silently breaking the guarantee."""
    for base in (ROOT / ".agents" / "skills", ROOT / ".agent" / "skills"):
        if not base.exists():
            continue
        offenders = [p.name for p in base.iterdir() if p.name.startswith("custom-")]
        assert not offenders, f"framework must not ship custom-* skills (ADR-005): {offenders}"


# ---------------------------------------------------------------------------
# EOL-hash correctness (fix for CRLF hash mismatch on Windows autocrlf)
# ---------------------------------------------------------------------------

@requires_bash
def test_crlf_deployed_md_does_not_spuriously_sidecar() -> None:
    """EOL-hash fix: a deployed .md file CRLF-ified by git autocrlf must NOT be
    classified as 'locally modified' on the next deploy. The normalized hash
    (tr -d '\\r') must match the manifest entry so the update lands in-place
    rather than being sidecarred to .acx-incoming (the original regression
    that caused silent framework updates to fail on Windows)."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        assert _deploy(target).returncode == 0

        # Pick a scaffold-tier .md (AGENTS.md) — the exact file that was
        # misclassified on CRLF checkouts.
        agents_md = target / "AGENTS.md"
        assert agents_md.exists(), "AGENTS.md not deployed"

        # --- Mutation guard: manifest must store the LF-normalized hash -------
        # compute_sha256_normalized (the fix) strips \r before hashing, so the
        # manifest entry for AGENTS.md MUST equal the LF-normalized hash of the
        # *source* file.  If someone reverts to compute_sha256 (raw), the
        # manifest will store the CRLF hash on Windows CI and this assertion
        # fails — exactly the regression we are guarding against.
        src_agents_md = ROOT / "AGENTS.md"
        expected_lf_hash = _lf_sha256(src_agents_md)
        manifest = target / ".agentcortex-manifest"
        stored_hash = _manifest_hash(manifest, "AGENTS.md")
        assert stored_hash == expected_lf_hash, (
            f"manifest must store the LF-normalized hash of AGENTS.md "
            f"(got {stored_hash!r}, expected {expected_lf_hash!r}); "
            "revert to compute_sha256 (raw) = regression"
        )
        # --- End mutation guard -----------------------------------------------

        # Simulate git autocrlf converting the deployed file to CRLF.
        # Normalize to LF first (in case CI checkout already CRLF-ified the
        # source tree), then CRLF-ify — guarantees exactly one \r\n per line
        # regardless of the host git autocrlf setting.
        raw = agents_md.read_bytes()
        lf_content = raw.replace(b"\r\n", b"\n")   # strip any existing CRs
        crlf_content = lf_content.replace(b"\n", b"\r\n")
        agents_md.write_bytes(crlf_content)

        # Re-deploy: the CRLF-ified (but otherwise unmodified) file must update
        # in-place — NOT sidecar to .acx-incoming and NOT warn about local edits.
        second = _deploy(target)
        assert second.returncode == 0, f"re-deploy failed:\n{second.stderr}"

        # No sidecar must exist (the EOL-only difference is not a user edit).
        sidecar = agents_md.with_name("AGENTS.md.acx-incoming")
        assert not sidecar.exists(), (
            "CRLF-only difference must NOT produce a .acx-incoming sidecar "
            "(normalized hash must match manifest)"
        )
        # The update must have landed (framework content is in place).
        assert agents_md.exists(), "AGENTS.md must still exist after re-deploy"


@requires_bash
def test_genuine_content_edit_still_sidecars_after_eol_fix() -> None:
    """Preservation invariant: a scaffold-tier file with a genuine content edit
    (not just EOL) must still be sidecarred on re-deploy — normalized hashing
    must not mask real user modifications."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        assert _deploy(target).returncode == 0

        # Pick a framework skill (scaffold tier) and add a real content edit.
        skill = target / ".agents" / "skills" / "api-design" / "SKILL.md"
        assert skill.exists(), "api-design skill not deployed"

        # --- Mutation guard: manifest must store the LF-normalized hash -------
        # Same principle as test_crlf_deployed_md_does_not_spuriously_sidecar:
        # if deploy.sh reverts to raw compute_sha256, the manifest hash on a
        # CRLF checkout will be a CRLF hash — verify it is the LF-normalized one.
        src_skill = ROOT / ".agents" / "skills" / "api-design" / "SKILL.md"
        expected_lf_hash = _lf_sha256(src_skill)
        manifest = target / ".agentcortex-manifest"
        stored_hash = _manifest_hash(manifest, ".agents/skills/api-design/SKILL.md")
        assert stored_hash == expected_lf_hash, (
            f"manifest must store the LF-normalized hash of api-design/SKILL.md "
            f"(got {stored_hash!r}, expected {expected_lf_hash!r}); "
            "revert to compute_sha256 (raw) = regression"
        )
        # --- End mutation guard -----------------------------------------------

        # Write bytes directly to avoid text-mode CRLF conversion on Windows:
        # append LF-terminated marker so the normalized hash differs from the
        # manifest entry regardless of the CI checkout EOL setting.
        skill.write_bytes(
            skill.read_bytes().replace(b"\r\n", b"\n")  # normalize to LF baseline
            + b"\n<!-- genuine user edit -->\n"
        )
        # ADR-005 amendment 2026-12-22: the framework must have changed the file too.
        _set_manifest_hash(manifest, ".agents/skills/api-design/SKILL.md",
                           hashlib.sha256(b"an older api-design").hexdigest())

        second = _deploy(target)
        assert second.returncode == 0, f"re-deploy failed:\n{second.stderr}"

        # Genuine content edit → sidecar must be written (preservation intact).
        sidecar = skill.with_name("SKILL.md.acx-incoming")
        assert sidecar.exists(), (
            "A skill with a genuine content edit must still produce a .acx-incoming sidecar "
            "— normalized hashing must not suppress real user modifications"
        )
        # User's edit must be preserved in the live file.
        assert "<!-- genuine user edit -->" in skill.read_text(encoding="utf-8"), \
            "user's genuine edit must be preserved in the skill file"


@requires_bash
def test_stale_skill_warning_for_retired_framework_skill() -> None:
    """Stale-skill detection: an orphan skill present in target, absent from the
    current framework skill set, AND present in the OLD manifest (simulating a
    framework-retired skill) must produce a [STALE SKILL] warning on deploy."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        assert _deploy(target).returncode == 0

        # Plant an orphan directory-based skill not in the framework.
        orphan = target / ".agents" / "skills" / "executing-plans"
        orphan.mkdir(parents=True, exist_ok=True)
        skill_file = orphan / "SKILL.md"
        skill_file.write_text(
            "# executing-plans\nRetired skill — simulating stale upstream.\n",
            encoding="utf-8",
        )

        # Simulate this skill having been framework-managed: append a matching
        # OLD-manifest line so _skill_in_old_manifest returns true.
        # The hash must be the LF-normalized hash of the planted SKILL.md.
        manifest = target / ".agentcortex-manifest"
        lf_hash = _lf_sha256(skill_file)
        with manifest.open("a", encoding="utf-8") as mf:
            mf.write(f"scaffold .agents/skills/executing-plans/SKILL.md sha256:{lf_hash}\n")

        second = _deploy(target)
        assert second.returncode == 0, f"re-deploy failed:\n{second.stderr}"

        # The warning must name the stale skill and say "retired upstream".
        assert "[STALE SKILL]" in second.stdout, \
            "deploy must emit [STALE SKILL] for a framework-retired skill"
        assert "executing-plans" in second.stdout, \
            "the stale skill warning must name the specific skill directory"
        assert "retired upstream" in second.stdout, \
            "the warning must say 'retired upstream' for a manifest-present skill"


@requires_bash
def test_user_created_skill_is_not_accused_as_stale() -> None:
    """Item B: a non-custom-* skill planted by the user AFTER deploy (absent from
    the old manifest) must NOT receive a per-skill [STALE SKILL] warning and must
    NOT say 'retired upstream' or 'delete it'.  It must instead be named in the
    aggregated 'local skill(s) not framework-managed' note."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        assert _deploy(target).returncode == 0

        # Plant a non-custom-* skill that was never in the manifest.
        user_skill = target / ".agents" / "skills" / "my-project-helper"
        user_skill.mkdir(parents=True, exist_ok=True)
        (user_skill / "SKILL.md").write_text(
            "# my-project-helper\nProject-specific skill not from framework.\n",
            encoding="utf-8",
        )
        # Do NOT add it to the manifest — it was never deployed by the framework.

        second = _deploy(target)
        assert second.returncode == 0, f"re-deploy failed:\n{second.stderr}"

        out = second.stdout
        # Must NOT produce a per-skill [STALE SKILL] line naming this skill.
        stale_lines = [ln for ln in out.splitlines() if "[STALE SKILL]" in ln and "my-project-helper" in ln]
        assert not stale_lines, \
            "user-created skill (absent from manifest) must not get a [STALE SKILL] warning"
        # Must not contain 'retired upstream' adjacent to the skill name.
        retired_lines = [ln for ln in out.splitlines() if "retired upstream" in ln and "my-project-helper" in ln]
        assert not retired_lines, \
            "user-created skill must not be labelled 'retired upstream'"
        # Must appear in the aggregated 'local skill' note.
        assert "local skill" in out, \
            "user-created skills must produce the aggregated 'local skill(s) not framework-managed' note"
        assert "my-project-helper" in out, \
            "the aggregated note must name the user-created skill"


@requires_bash
def test_custom_namespace_skill_is_silent_in_stale_detection() -> None:
    """Custom-* namespace exemption: a project-owned skill prefixed with 'custom-'
    must NEVER produce a [STALE SKILL] warning, even if absent from the framework."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()

        assert _deploy(target).returncode == 0

        # Plant a custom-* project skill — should be silently ignored.
        custom = target / ".agents" / "skills" / "custom-my-project-skill"
        custom.mkdir(parents=True, exist_ok=True)
        (custom / "SKILL.md").write_text(
            "# custom-my-project-skill\nProject-owned skill.\n",
            encoding="utf-8",
        )

        second = _deploy(target)
        assert second.returncode == 0, f"re-deploy failed:\n{second.stderr}"

        # No stale warning for custom-* skills.
        assert "custom-my-project-skill" not in second.stdout, \
            "custom-* skills must never produce a [STALE SKILL] warning"


@requires_bash
def test_gemini_md_is_deployed() -> None:
    """GEMINI.md is a first-class agent entry point (it @imports AGENTS.md per
    multi-agent-review-guidelines AC-2) but was absent from deploy.sh's root-file
    list — downstream Gemini/Antigravity users got no entry point. (sim A1, 2026-06-11)"""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        assert _deploy(target).returncode == 0, "deploy failed"
        for entry in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
            assert (target / entry).is_file(), f"{entry} must be deployed to downstream root"
        # GEMINI.md is scaffold tier (user-editable, like AGENTS/CLAUDE).
        manifest = (target / ".agentcortex-manifest").read_text(encoding="utf-8")
        assert "GEMINI.md" in manifest, "GEMINI.md must be recorded in the manifest"


@requires_bash
def test_copilot_instructions_is_deployed() -> None:
    """`.github/copilot-instructions.md` is GitHub Copilot's repo-wide entry point
    (it points at AGENTS.md). AGENTS.md alone only covers Copilot's coding-agent
    surface; the IDE custom-instructions surface reads copilot-instructions.md. It
    was absent from deploy.sh's .github list — downstream Copilot users got no
    governance entry point. Scaffold tier (user-customizable, preserved as
    .acx-incoming). (cross-platform entry-point diagnosis, 2026-06-20)"""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        assert _deploy(target).returncode == 0, "deploy failed"
        instr = target / ".github" / "copilot-instructions.md"
        assert instr.is_file(), ".github/copilot-instructions.md must be deployed downstream"
        manifest = (target / ".agentcortex-manifest").read_text(encoding="utf-8")
        assert ".github/copilot-instructions.md" in manifest, "copilot-instructions.md must be in the manifest"


@requires_bash
def test_no_migration_banner_on_clean_update() -> None:
    """A bare .agentcortex-manifest is the normal installed state; announcing
    'Migrating from legacy paths' on every routine re-deploy was pure noise.
    (sim A1, 2026-06-11) — banner must only appear when real legacy artifacts exist."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        first = _deploy(target)
        assert first.returncode == 0
        assert "Migrating from legacy paths" not in first.stdout, \
            "fresh deploy into an empty dir must not print the migration banner"
        second = _deploy(target)
        assert second.returncode == 0
        assert "Migrating from legacy paths" not in second.stdout, \
            "routine re-deploy (manifest present, no legacy dirs) must not print the migration banner"


_TOOLS_VALIDATE = ("validate.sh", "validate.ps1", "validate.cmd")


@requires_bash
def test_first_install_keeps_projects_own_tools_validate() -> None:
    """#220: with no prior Agentic OS install, tools/validate.* belong to the project.
    A first install used to delete them (no backup, exit 0) and remove tools/."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        originals = {name: _user_bytes(f"tools/{name}") for name in _TOOLS_VALIDATE}
        (target / "tools").mkdir(parents=True)
        for name, data in originals.items():
            (target / "tools" / name).write_bytes(data)
        result = _deploy(target)
        assert result.returncode == 0, result.stderr[-2000:]
        for name, data in originals.items():
            path = target / "tools" / name
            assert path.is_file() and path.read_bytes() == data, \
                f"tools/{name}: the project's own file must survive a first install byte-for-byte"
        assert "[MIGRATE]" not in result.stdout, result.stdout[-1500:]
        assert "Migrating from legacy paths" not in result.stdout, result.stdout[-1500:]


@pytest.mark.parametrize("state", ["after-install", "failed-install-residue", "legacy-agentcortex-dir"])
@requires_bash
def test_later_deploys_keep_projects_own_tools_validate(state: str) -> None:
    """#220: install evidence does not prove file ownership. Our own first install writes
    the manifest, and a failed one leaves .agentcortex/ behind; neither may turn the
    project's tools/validate.* into deletable "legacy wrappers" on the next run."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        if state == "after-install":
            assert _deploy(target).returncode == 0
        elif state == "failed-install-residue":
            (target / ".agentcortex").mkdir()
        else:
            (target / "agentcortex").mkdir()
        originals = {name: _user_bytes(f"tools/{name}") for name in _TOOLS_VALIDATE}
        (target / "tools").mkdir()
        for name, data in originals.items():
            (target / "tools" / name).write_bytes(data)
        result = _deploy(target)
        assert result.returncode == 0, result.stderr[-2000:]
        for name, data in originals.items():
            path = target / "tools" / name
            assert path.is_file() and path.read_bytes() == data, \
                f"tools/{name} ({state}): the project's own file must survive"
        assert "removed legacy tools/" not in result.stdout, result.stdout[-1500:]


# ---------------------------------------------------------------------------
# AC-13: anchored deploy-manifest snapshot (demonstration over green gates)
# ---------------------------------------------------------------------------

FIXTURES_DIR = ROOT / "tests" / "ci" / "fixtures"
DEPLOY_MANIFEST_GOLDEN = FIXTURES_DIR / "deploy_manifest_golden.txt"


def _normalize_manifest(manifest_path: Path) -> list[str]:
    """Return sorted 'tier rel_path' lines from the manifest.

    Normalizes away: sha256 hashes, version strings, timestamps, and temp
    paths — so the golden is stable across redeploys and version bumps.
    Only the tier classification and relative path are asserted.

    To regenerate the golden after a legitimate deploy-set change:
        python -m pytest tests/ci/test_deploy_tiering.py \
            -k test_deploy_manifest_snapshot --regen-golden
    Or manually:
        grep -E '^(core|scaffold|wrapper) ' <manifest> | awk '{print $1,$2}' | sort \
            > tests/ci/fixtures/deploy_manifest_golden.txt
    """
    lines = []
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] in ("core", "scaffold", "wrapper"):
            lines.append(f"{parts[0]} {parts[1]}")
    return sorted(lines)


@requires_bash
def test_deploy_manifest_snapshot(request: pytest.FixtureRequest) -> None:
    """AC-13: the normalized deploy-manifest (tier + rel-path) must match the
    committed golden snapshot.

    This is the CI-enforced anchor for demonstration over green gates: a hand-
    faked golden diverges from what deploy.sh actually produces and stays red.
    When deploy intentionally changes (new file added, tier reclassified, file
    removed), regenerate the golden via the instructions in _normalize_manifest.

    Regen flag: pass --regen-golden on the pytest command line to write the
    golden in-place instead of asserting (requires --co not to be set).
    """
    regen = request.config.getoption("--regen-golden", default=False)
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        result = _deploy(target)
        assert result.returncode == 0, (
            f"deploy failed (cannot snapshot a broken deploy):\n{result.stderr}"
        )
        manifest = target / ".agentcortex-manifest"
        assert manifest.exists(), "manifest not written by deploy"

        actual = _normalize_manifest(manifest)

        if regen:
            FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
            DEPLOY_MANIFEST_GOLDEN.write_text(
                "\n".join(actual) + "\n", encoding="utf-8"
            )
            pytest.skip(f"golden regenerated at {DEPLOY_MANIFEST_GOLDEN} ({len(actual)} entries)")
            return

        assert DEPLOY_MANIFEST_GOLDEN.exists(), (
            f"Golden fixture missing: {DEPLOY_MANIFEST_GOLDEN}\n"
            "Run with --regen-golden to create it from a real deploy."
        )
        expected = sorted(
            line
            for line in DEPLOY_MANIFEST_GOLDEN.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )

        added = sorted(set(actual) - set(expected))
        removed = sorted(set(expected) - set(actual))
        if added or removed:
            diff_lines = []
            for entry in added:
                diff_lines.append(f"  + {entry}")
            for entry in removed:
                diff_lines.append(f"  - {entry}")
            pytest.fail(
                "Deploy manifest diverged from golden "
                f"(tests/ci/fixtures/deploy_manifest_golden.txt).\n"
                "If this change is intentional, regenerate with --regen-golden.\n"
                "Diff:\n" + "\n".join(diff_lines)
            )


# ---------------------------------------------------------------------------
# Deploy-end enforcement onboarding (backlog #120,
# docs/specs/deploy-enforcement-onboarding.md) — surfacing-only.
# The deploy-end block MUST name the 3 already-shipped on-ramps, show BOTH shell
# forms for hook activation, carry the hooksPath-clobber caveat, and scope the CI
# floor honestly. Pinned so the block cannot silently drift from docs/INSTALL.md
# (README-canary discipline: user-facing text is pinned in a test).
# ---------------------------------------------------------------------------

_ENFORCE_BLOCK_PINS = (
    "TURN ON ENFORCEMENT",                               # AC-1 visually-distinct header
    ".agentcortex/bin/validate.sh",                      # AC-1 run-now self-check
    "cp .githooks/pre-commit.guard-ssot.sample",         # AC-2 bash activation form
    "Copy-Item .githooks/pre-commit.guard-ssot.sample",  # AC-2 PowerShell activation form
    "core.hooksPath replaces any existing hooks",        # AC-3 clobber caveat
    "REQUIRED status check",                             # AC-1 CI-floor recipe
    "work logs are gitignored",                          # AC-4 honest CI scope
)


def test_deploy_source_surfaces_enforcement_onramps() -> None:
    """AC-1..AC-5/AC-7: deploy.sh source pins the enforcement block and drops the
    old 'optional validation' framing. Fast drift canary (no bash required)."""
    src = DEPLOY_SH.read_text(encoding="utf-8")
    for pin in _ENFORCE_BLOCK_PINS:
        assert pin in src, f"deploy-end enforcement block missing pin: {pin!r}"
    assert "Validate the installation (optional" not in src, (
        "deploy-end still frames validate.sh as optional (AC-5 reframe regressed)"
    )
    # AC-4 honesty: validate.sh does NOT scan secrets (that is the pre-commit
    # hook's job) and security.yml is not deployed downstream — the block must
    # not attribute secret scanning to validate.sh / CI.
    assert "secret scanning in CI" not in src, (
        "CI-floor over-promises secret scanning from validate.sh (AC-4)"
    )
    assert "credential checks work on this repo" not in src, (
        "self-check step mis-attributes credential scanning to validate.sh (AC-4)"
    )
    assert "secret scanning stays in the hook" in src, (
        "block must attribute secret scanning to the pre-commit hook (AC-4 honesty)"
    )


def test_enforcement_clobber_caveat_is_consistent_across_surfaces() -> None:
    """AC-8: the hooksPath-clobber caveat is present on every activation surface
    (deploy block asserted above + INSTALL.md + hook sample header), so none
    prints the bare command while another warns."""
    install = INSTALL.read_text(encoding="utf-8")
    sample = (ROOT / ".githooks" / "pre-commit.guard-ssot.sample").read_text(
        encoding="utf-8"
    )
    assert "core.hooksPath" in install and "replaces it" in install, (
        "INSTALL.md missing the hooksPath-clobber caveat (AC-8)"
    )
    assert "core.hooksPath makes Git use ONLY" in sample, (
        "hook sample header missing the hooksPath-clobber caveat (AC-8)"
    )


@requires_bash
def test_deploy_stdout_renders_enforcement_block() -> None:
    """AC-1: a real deploy actually prints the enforcement block (proves the
    source pins reach stdout, not just the file)."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        result = _deploy(target)
        assert result.returncode == 0, f"deploy failed:\n{result.stderr}"
        assert "TURN ON ENFORCEMENT" in result.stdout
        assert "Copy-Item .githooks/pre-commit.guard-ssot.sample" in result.stdout
        assert "work logs are gitignored" in result.stdout
        # #202: the literal "Finish setup" line must stage the EOL rules and the ignore block,
        # or teammates check the manifest out CRLF and lose the managed ignores.
        assert "git add .agentcortex-manifest .gitignore .gitattributes .githooks/" in result.stdout
        assert "Validate the installation (optional" not in result.stdout


@requires_bash
@pytest.mark.parametrize(
    "env",
    [
        None,
        # The per-file path (macOS bash 3.2) parses the manifest with awk. MSYS awk drops
        # CR in text mode, so on Windows this case cannot fail (and costs over ten minutes
        # of per-file spawns); GNU/BSD awk keep the CR, so it runs (and discriminates) elsewhere.
        pytest.param(
            {"ACX_FORCE_PERFILE": "1"},
            marks=pytest.mark.skipif(os.name == "nt", reason="MSYS awk strips CR; slow and non-discriminating on Windows"),
        ),
    ],
    ids=["batch", "per-file"],
)
def test_crlf_manifest_from_a_windows_checkout_updates_cleanly(env: dict | None) -> None:
    """#202 (downstream sim 2026-09-26): a teammate whose git checked the manifest out
    with CRLF (autocrlf=true, no committed .gitattributes) must get the same clean
    update as the committer: no false "[OVERWRITE] ... your local edits backed up",
    no scaffold sidecar for files never touched, and no CR re-recorded."""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "proj"
        target.mkdir()
        first = _deploy(target, env)
        assert first.returncode == 0, f"first deploy failed:\n{first.stderr}"
        manifest = target / ".agentcortex-manifest"
        core = target / ".agent" / "rules" / "engineering_guardrails.md"
        scaffold = target / "CLAUDE.md"
        # An older framework install the adopter never edited: the file holds the
        # previous upstream bytes AND the manifest records exactly those bytes.
        for path, rel in ((core, ".agent/rules/engineering_guardrails.md"), (scaffold, "CLAUDE.md")):
            path.write_bytes(path.read_bytes() + b"\n<!-- previous upstream version -->\n")
            _set_manifest_hash(manifest, rel, _lf_sha256(path))
        # The teammate's checkout of the same commit: CRLF line endings.
        manifest.write_bytes(manifest.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))

        second = _deploy(target, env)
        assert second.returncode == 0, f"update deploy failed:\n{second.stderr}"
        output = second.stdout + second.stderr
        assert "[OVERWRITE]" not in output, output
        assert not core.with_name(core.name + ".acx-local").exists(), "no backup for an unedited file"
        assert not scaffold.with_name(scaffold.name + ".acx-incoming").exists(), "no sidecar for an unedited file"
        assert b"previous upstream version" not in core.read_bytes(), "core file must be updated"
        assert b"previous upstream version" not in scaffold.read_bytes(), "scaffold file must be updated"
        assert b"\r" not in manifest.read_bytes(), "the rewritten manifest must not carry CRs forward"
