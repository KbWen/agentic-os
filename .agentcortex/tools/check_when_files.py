#!/usr/bin/env python3
"""Condition files: `.agent/when/<condition>.md` (ADR-014).

A phase file keeps one line per condition and names the file to open then. Such a line
is a duty, so a name without its file is a rule nobody can read. This tool reads
the entry files, `.agent/**/*.md` and `.agents/skills/**/*.md` and reports:

- FAIL: a named condition file does not exist;
- FAIL: a condition file does not say when to open it (`**Open when**`);
- WARN: a condition file is named nowhere outside `.agent/when/`, so nobody opens it.
  A project that put its own older phase file back is right to do so: that file holds the
  rules itself. `--strict`, used by the framework's own tests, makes it a failure.

A project from before these files (no `.agent/when/` and no name) passes silently.
Files a project adds to `.agent/when/` itself are checked like ours.

Exit codes: 0 = no FAIL, 1 = at least one FAIL (with --strict: at least one finding).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME = re.compile(r"\.agent/when/([a-z0-9][a-z0-9-]*)\.md")
# The skill table of shared-contracts.md names the folder once and the files by name.
SHORT = re.compile(r"→ `([a-z0-9][a-z0-9-]*)\.md`")
SHORT_SOURCE = ".agent/workflows/shared-contracts.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def sources(root: Path) -> list[Path]:
    found = [root / name for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "AGENTS.override.md")]
    for folder in (root / ".agent", root / ".agents" / "skills"):
        if folder.is_dir():
            found.extend(sorted(folder.rglob("*.md")))
    return [path for path in found if path.is_file()]


def find_problems(root: Path) -> list[str]:
    when = root / ".agent" / "when"
    named: dict[str, list[str]] = {}
    for path in sources(root):
        rel = path.relative_to(root).as_posix()
        text = read(path)
        names = set(NAME.findall(text))
        if rel == SHORT_SOURCE and ".agent/when/" in text:
            names |= set(SHORT.findall(text))
        for name in names:
            named.setdefault(name, []).append(rel)

    problems = [
        f"FAIL: {', '.join(where)} -- names .agent/when/{name}.md, which does not exist"
        for name, where in sorted(named.items())
        if not (when / f"{name}.md").is_file()
    ]
    for path in sorted(when.glob("*.md")) if when.is_dir() else []:
        rel = path.relative_to(root).as_posix()
        if "**Open when**" not in read(path):
            problems.append(f"FAIL: {rel} -- does not say when to open it (`**Open when** ...`)")
        if all(where.startswith(".agent/when/") for where in named.get(path.stem, [])):
            problems.append(f"WARN: {rel} -- no rule or phase file names it, so nobody opens it")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Check that condition files exist and are named.")
    parser.add_argument("--root", default=".", help="Repository root (default: cwd)")
    parser.add_argument("--strict", action="store_true", help="a WARN counts as a failure")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    problems = find_problems(root)
    for problem in problems:
        print(problem)
    return 1 if any(args.strict or problem.startswith("FAIL") for problem in problems) else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
