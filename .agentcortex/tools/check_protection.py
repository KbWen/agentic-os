#!/usr/bin/env python3
"""Is the protection that comes with Agentic OS turned on, and is it up to date? (backlog #142)

Three things an installed project can get wrong without noticing:
  - no pre-commit hook of this clone runs the credential check;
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
# Our credential check. `validate.sh` is not one of them: it looks for no secrets.
OURS = re.compile(r"guard-ssot|scan_credentials|credential_floor")
# What the hook that a manager generates says of itself: (name, its configuration, how it is installed in a clone).
MANAGERS = (("pre-commit.com", (".pre-commit-config.yaml", ".pre-commit-config.yml"), "pre-commit install"),
            ("lefthook", ("lefthook.yml", "lefthook.yaml", ".lefthook.yml", "lefthook-local.yml", ".config/lefthook.yml"), "lefthook install"),
            ("overcommit", (".overcommit.yml",), "overcommit --install"),
            ("husky", (".husky/pre-commit", "package.json"), "npm install"))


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


def has_ours(path: Path) -> bool:
    """Our check stands in it, not in a comment, not after the end of a script, and in package.json in a hook only."""
    for line in text(path).split("\n"):
        if OURS.search(line) and not line.lstrip().startswith("#") and (path.name != "package.json" or re.search(r'"pre-commit"\s*:', line)):
            return True
        if re.match(r"(?:exit|exec)\b", line):
            return False
    return False


def hook_notes(root: Path) -> tuple[str, list[str]]:
    """(what is known about the hook, advice). The commands hold for the folder of the project, quoted, in every shell of the system."""
    top = git(root, "rev-parse", "--show-toplevel")
    if not top:
        return "no git repository", []
    if git(root, "config", "--get", "acx.hook").lower() in ("off", "own", "false", "no"):
        return "not looked at (git config acx.hook)", []
    top_dir, here = Path(top), root.resolve()
    installed = top_dir / git(top_dir, "rev-parse", "--git-path", "hooks") / "pre-commit"  # follows core.hooksPath
    # husky 9 writes the installed one itself, into a folder `_`; the user's own stands beside that folder.
    file = installed.parent.parent / "pre-commit" if installed.parent.name == "_" else installed
    folder = Path(os.path.relpath(here / ".githooks", top_dir.resolve())).as_posix()
    target = Path(os.path.relpath(file, here)).as_posix() if file.is_relative_to(top_dir) else file.as_posix()
    floor = folder[:-len(".githooks")] + ".agentcortex/tools/credential_floor.sh"
    quiet = "Not wanted? `git config acx.hook off` ends this message"
    danger = "a credential can be committed"
    if not installed.is_file():
        for _, configs, command in MANAGERS:
            if any(has_ours(top_dir / name) for name in configs):
                return "not installed", [f"our check stands in the configuration of your hook manager, but its hooks are not installed in this "
                                         f"clone: {danger}. Run: {command}   {quiet}."]
        copy, then = f'cp "{SAMPLE}" .githooks/pre-commit', "; "  # in PowerShell (also 5.1, without `&&`) and in Git Bash
        if os.name != "nt":
            copy, then = copy + " && chmod +x .githooks/pre-commit", " && "
        return "off", [f"the pre-commit hook is off in this clone: nothing stops a credential before it is in the history. Turn it on, in the "
                       f'folder {here.as_posix()}: {copy}{then}git config core.hooksPath "{folder}" (replaces hooks you have). {quiet}.']
    written = text(file)
    copied = "pre-commit.guard-ssot.sample" in written
    configs = next((c for name, c, _ in MANAGERS if name in written), ())
    if "package.json" in configs and (installed.parent.name != "hooks" or not any((top_dir / c).is_file() for c in configs)):
        configs = ()  # from husky 5 on the file is the user's own; only husky 4 wrote one into .git/hooks
    # A line added to a hook that a manager wrote stands after its `exec`, or is gone with the next install.
    if not copied and not (any(has_ours(top_dir / c) for c in configs) if configs else has_ours(file)):
        if configs:
            there = [c for c in configs if (top_dir / c).is_file()] or configs[:1]
            return "not ours", [f"your pre-commit hook is written by a hook manager and does not run our credential check: {danger}. "
                                f'Add this command to its configuration ({there[0]}): bash "{floor}"   {quiet}.']
        first = written.split("\n")[0]
        if first.startswith("#!") and not re.search(r"sh\b", first):
            return "not ours", [f"the pre-commit hook of this clone does not run our credential check: {danger}. "
                                f'Let {target} run this command first, and stop the commit when it fails: bash "{floor}"   {quiet}.']
        return "not ours", [f"the pre-commit hook of this clone does not run our credential check: {danger}. "
                            f'Add this line to {target}, right after the line with `#!`: [ ! -f "{floor}" ] || bash "{floor}" || exit 1   {quiet}.']
    if os.name != "nt" and not os.access(installed, os.X_OK):
        return "ignored by git", [f'git ignores your pre-commit hook, because it may not be run. Repair it: chmod +x "{target}"']
    sample = text(root / SAMPLE)
    if copied and sample and written != sample:
        return "an old copy", [f"your pre-commit hook is not the one of this version: an update does not change a copy. Copy it again, in the "
                               f'folder {here.as_posix()}: cp "{SAMPLE}" "{target}"   Did you change it yourself? Take over what is new, '
                               "then `git config acx.hook own` ends this message."]
    return "on" if copied else "names our credential check; whether it stops a commit was not tried", []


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
    parser.add_argument("--hook", action="store_true", help="the state of the hook on the first line, then the advice; for deploy.sh")
    args = parser.parse_args()
    root = Path(args.root)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.hook:
        print("\n".join([(state := hook_notes(root))[0], *state[1]]))
        return 0
    if not (root / ".agentcortex-manifest").is_file():
        return 0
    hook, notes = ("not looked at in CI", []) if os.environ.get("CI") else hook_notes(root)
    notes = version_notes(root) + notes
    for note in notes:
        print("WARN: " + note)
    if not notes:
        print(f"nothing to do; hook: {hook}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
