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
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, encoding="utf-8", errors="replace", timeout=20)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def hook_notes(root: Path) -> list[str]:
    top = git(root, "rev-parse", "--show-toplevel")
    if not top or git(root, "config", "--get", "acx.hook").lower() in ("off", "own", "false", "no"):
        return []
    top_dir = Path(top)
    folder = git(top_dir, "rev-parse", "--git-path", "hooks")  # follows core.hooksPath
    installed = top_dir / folder / "pre-commit"
    here = Path(os.path.relpath(root.resolve(), top_dir.resolve())).as_posix()
    at = "" if here == "." else here + "/"
    copy, then = f"cp {at}{SAMPLE} {at}.githooks/pre-commit", "; "  # in PowerShell (also 5.1, without `&&`) and in Git Bash
    if os.name != "nt":
        copy, then = f"{copy} && chmod +x {at}.githooks/pre-commit", " && "
    quiet = "Not wanted? `git config acx.hook off` ends this message"
    if not OURS.search(text(installed)) and not any(OURS.search(text(top_dir / name)) for name in MANAGERS):
        if installed.is_file():
            return [f"the pre-commit hook of this clone is not ours and runs none of our checks: a credential can be committed. "
                    f"Add `bash {at}.agentcortex/tools/credential_floor.sh` or the lines of {at}{SAMPLE} to it. {quiet}."]
        return [f"the pre-commit hook is off in this clone: nothing stops a credential before it is in the history. "
                f"Turn it on: {copy}{then}git config core.hooksPath {at}.githooks (replaces hooks you have). {quiet}."]
    sample = text(root / SAMPLE)
    if sample and "pre-commit.guard-ssot.sample" in text(installed) and text(installed) != sample:
        return [f"your pre-commit hook is not the one of this version: an update does not change a copy. Copy it again: {copy}. "
                "Did you change it yourself? Take over what is new, then `git config acx.hook own` ends this message."]
    return []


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
    notes = version_notes(root) + ([] if os.environ.get("CI") else hook_notes(root))
    for note in notes:
        print("WARN: " + note)
    if not notes:
        print("protection OK: nothing is off or out of date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
