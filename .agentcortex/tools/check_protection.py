#!/usr/bin/env python3
"""Is the protection that comes with Agentic OS turned on, and is it up to date? (backlog #142)

Three things an installed project can get wrong without noticing:
  - no pre-commit hook of this clone runs the credential check or the validator;
  - the hook was copied by hand from an older sample, and an update does not touch a copy;
  - an update stopped halfway: the manifest, written last, names another version than deploy.sh.

Advisory: every line starts with `WARN:`, and the exit code is always 0. Silent in CI for the
hook, which belongs to a clone, and in the Agentic OS repository itself (no manifest).
`git config acx.hook off` is the user's "no, thank you" for the hook: nothing more is said.
Standard library only.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SAMPLE = ".githooks/pre-commit.guard-ssot.sample"
# Any of these in a hook, or in the configuration of a hook manager, means that ours runs.
OURS = re.compile(r"guard-ssot|scan_credentials|credential_floor|\.agentcortex/bin/validate")
MANAGERS = (".husky/pre-commit", ".pre-commit-config.yaml", ".pre-commit-config.yml", "lefthook.yml", "lefthook.yaml",
            ".lefthook.yml", "lefthook-local.yml", ".overcommit.yml", "package.json")


def git(root: Path, *args: str) -> str:
    if not shutil.which("git"):
        return ""
    # A hook runs with these set, and they would answer for another folder.
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8", errors="replace", timeout=20, env=env)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def hook_notes(root: Path) -> tuple[str, list[str]]:
    """(what is known about the hook, advice). The commands hold for the folder of the project, quoted, in every shell of the system."""
    if os.environ.get("CI"):
        return "not looked at in CI", []
    top = git(root, "rev-parse", "--show-toplevel")
    if not top:
        return "no git repository", []
    if git(root, "config", "--get", "acx.hook").lower() in ("off", "own", "false", "no"):
        return "not looked at (git config acx.hook)", []
    top_dir, here = Path(top), root.resolve()
    installed = top_dir / git(top_dir, "rev-parse", "--git-path", "hooks") / "pre-commit"  # follows core.hooksPath
    folder = Path(os.path.relpath(here / ".githooks", top_dir.resolve())).as_posix()
    target = Path(os.path.relpath(installed, here)).as_posix() if installed.is_relative_to(top_dir) else installed.as_posix()
    quiet = "Not wanted? `git config acx.hook off` ends this message"
    if any(OURS.search(text(top_dir / name)) for name in MANAGERS):
        return "runs our checks through a hook manager", []
    if not OURS.search(text(installed)):
        if installed.is_file():
            return "not ours", [f"the pre-commit hook of this clone is not ours and runs none of our checks: a credential can be committed. "
                                f"Add this line to {target}: bash \"{folder[:-len('.githooks')]}.agentcortex/tools/credential_floor.sh\" || exit 1   {quiet}."]
        copy, then = f'cp "{SAMPLE}" .githooks/pre-commit', "; "  # in PowerShell (also 5.1, without `&&`) and in Git Bash
        if os.name != "nt":
            copy, then = copy + " && chmod +x .githooks/pre-commit", " && "
        return "off", [f"the pre-commit hook is off in this clone: nothing stops a credential before it is in the history. Turn it on, in the "
                       f'folder {here.as_posix()}: {copy}{then}git config core.hooksPath "{folder}" (replaces hooks you have). {quiet}.']
    if os.name != "nt" and not os.access(installed, os.X_OK):
        return "ignored by git", [f'git ignores your pre-commit hook, because it may not be run. Repair it: chmod +x "{target}"']
    sample = text(root / SAMPLE)
    if sample and "pre-commit.guard-ssot.sample" in text(installed) and text(installed) != sample:
        return "an old copy", [f"your pre-commit hook is not the one of this version: an update does not change a copy. Copy it again, in the "
                               f'folder {here.as_posix()}: cp "{SAMPLE}" "{target}"   Did you change it yourself? Take over what is new, '
                               "then `git config acx.hook own` ends this message."]
    return "on", []


def version_notes(root: Path) -> list[str]:
    names = {}
    for what, path, rx in (("manifest", ".agentcortex-manifest", r"(?m)^version:\s*(\S+)"),
                           ("files", ".agentcortex/bin/deploy.sh", r'(?m)^ACX_VERSION="([^"]+)"')):
        m = re.search(rx, text(root / path))
        names[what] = m.group(1) if m else ""
    if names["manifest"] and names["files"] and names["manifest"] != names["files"]:
        return [f"an update of Agentic OS stopped halfway: the files are of {names['files']}, the manifest says {names['manifest']}. "
                "Run the installer again."]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description="Advisory: is the hook on and up to date, is the version whole? Always exits 0.")
    parser.add_argument("--root", default=".")
    root = Path(parser.parse_args().root)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not (root / ".agentcortex-manifest").is_file():
        return 0
    hook, notes = hook_notes(root)
    notes = version_notes(root) + notes
    for note in notes:
        print("WARN: " + note)
    if not notes:
        print(f"nothing to do; hook: {hook}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
