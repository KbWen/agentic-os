#!/usr/bin/env python3
"""Advisory size check of `.agentcortex/context/current_state.md`, which every task reads first.

Prints a WARN above 20 KB. The lists of specs, ADRs and ships are not in that file
(ADR-015); `project_lists.py check` says so when an older file still holds them.

Exit codes: 0 always. A missing file is silent.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SIZE_WARN_BYTES = 20 * 1024


def main() -> int:
    parser = argparse.ArgumentParser(description="Advisory size check of current_state.md; always exits 0.")
    parser.add_argument("--root", default=".", help="Repo root (default: cwd)")
    parser.add_argument("--path", help="File to inspect (default: <root>/.agentcortex/context/current_state.md)")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    path = Path(args.path) if args.path else Path(args.root) / ".agentcortex/context/current_state.md"
    if not path.is_file():
        return 0
    size = path.stat().st_size
    if size > SIZE_WARN_BYTES:
        print(
            f"WARN: current_state.md is {size} bytes (advisory limit {SIZE_WARN_BYTES}) and is read at the start of "
            "tasks. Keep what is true for the whole project; a lesson that a check now enforces can go (`/retro`)."
        )
    else:
        print(f"state file size OK: {size} of {SIZE_WARN_BYTES} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
