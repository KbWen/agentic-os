#!/usr/bin/env python3
"""Verify a hash-chained JSONL audit log.

Walks each line, recomputes the canonical sha256[:8] of the previous
entry (excluding its prev_sha field), and compares to the declared
prev_sha. Any mismatch = chain broken = retroactive tampering detected.
Counterpart to append_chain_entry.py.

The entries of ships are files of their own in `index/` next to the log (ADR-003, amended
2027-01-02). Each names one or more existing entries; an edited or deleted entry leaves a
name that leads nowhere. The newest entries are named by nobody yet: for those the files
are compared with the merge-base of the main branch, where they must still stand unchanged.

Exit codes:
  0  chain intact (or file empty / missing — capability-by-presence)
  1  chain broken at one or more lines
  2  parse / IO error
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

# Reuse the helper to keep canonicalization in one place
sys.path.insert(0, str(Path(__file__).resolve().parent))
from append_chain_entry import (  # noqa: E402
    ENTRY_DIR,
    GENESIS,
    LOG_FIELD,
    PREV_SHA_FIELD,
    chain_sha,
    entry_dir,
    file_sha,
    iter_entries,
    iter_entry_files,
    known_hashes,
    parents,
)


def check_entry_files(path: Path) -> list[str]:
    """Errors of the one-file-per-ship entries that belong to INDEX.jsonl `path`."""
    try:
        files = list(iter_entry_files(path))
        known = known_hashes(path)
    except ValueError as exc:
        return [f"{ENTRY_DIR}/: parse error: {exc}"]
    errors: list[str] = []
    for file, obj in files:
        where = f"{ENTRY_DIR}/{file.name}"
        if obj.get(LOG_FIELD) != file.stem + ".md":
            errors.append(f"{where}: its 'log' is {obj.get(LOG_FIELD)!r}, expected '{file.stem}.md'")
        names = parents(obj)
        if not names:
            errors.append(f"{where}: has no '{PREV_SHA_FIELD}'")
        for name in names:
            # The first ship of a project, or of each of two branches, starts a chain. INDEX.jsonl
            # may come later (an archived lesson), so its presence says nothing. An entry another
            # one names cannot be rewritten to this: its hash covers `prev_sha`.
            if name == GENESIS:
                continue
            if name not in known or name == file_sha(obj):
                errors.append(
                    f"{where}: chain broken -- names prev_sha='{name}', and no entry has it "
                    "(an entry was edited or deleted)"
                )
    return errors


def git_at(folder: Path) -> Callable[..., str | None]:
    """`git` in `folder`: its output, or None when it failed or is not there."""

    def git(*args: str) -> str | None:
        try:
            done = subprocess.run(["git", "-C", str(folder), *args], capture_output=True)
        except OSError:
            return None
        return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None

    return git


def published(git: Callable[..., str | None]) -> tuple[list[str], str | None]:
    """(the commits whose files count as published, why there is none).

    That is the merge-base with the main branch: of the remote, or here when there is no
    remote. On the main branch itself it is the last commit and the one before."""
    if not (git("rev-parse", "--verify", "-q", "HEAD") or "").strip():
        return [], "no git repository, or no commit yet"
    remote = bool((git("remote") or "").strip())
    if remote and git("rev-parse", "--verify", "-q", "origin/main") is None:
        # Best effort, as in validate.sh. `--depth` only where the clone is shallow already: in a
        # whole one it would cut the history off.
        depth = ["--depth=1"] if (git("rev-parse", "--is-shallow-repository") or "").strip() == "true" else []
        git("fetch", "-q", "--no-tags", *depth, "origin", "+refs/heads/main:refs/remotes/origin/main")
    refs = ("origin/main", "origin/HEAD", "origin/master") if remote else ("refs/heads/main", "refs/heads/master")
    # A remote-tracking branch may be there without a remote of its own (a copied checkout).
    for ref in (*refs, "origin/main"):
        base = (git("merge-base", ref, "HEAD") or "").strip()
        if not base:
            continue
        if base != (git("rev-parse", "HEAD") or "").strip():
            return [base], None
        before = (git("rev-parse", "--verify", "-q", "HEAD^") or "").strip()
        if not before and (git("rev-parse", "--is-shallow-repository") or "").strip() == "true":
            break
        return [base, before] if before else [base], None
    if (git("rev-parse", "--is-shallow-repository") or "").strip() == "true":
        return [], "the clone is shallow (in GitHub Actions: `fetch-depth: 0`)"
    return [], "no common commit with a main branch (no remote, offline, or another name)"


def compare_with_main(path: Path) -> tuple[list[str], str | None]:
    """(errors, why it could not run). Published entry files must stand unchanged."""
    folder = entry_dir(path).resolve()
    here = path.resolve().parent
    if not here.is_dir():
        return [], None
    git = git_at(here)
    commits, why = published(git)
    # -z: without it git puts a name that is not ASCII in quotes, and it would not be found.
    there = {base: git("ls-tree", "-z", "--name-only", base, f"./{ENTRY_DIR}/") for base in commits}
    if None in there.values():
        return [], "the published entries could not be read"
    errors: list[str] = []
    if not path.is_file() and any(git("cat-file", "-e", f"{base}:./{path.name}") is not None for base in commits):
        errors.append(f"{path.name}: published on main, and deleted here")
    for base, name in ((base, name) for base, listed in there.items() for name in (listed or "").split("\0")):
        name = name.rsplit("/", 1)[-1]
        if not name.endswith(".json"):
            continue
        before = git("show", f"{base}:./{ENTRY_DIR}/{name}")
        try:
            now = json.loads((folder / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            now = None
        try:
            was = json.loads(before) if before is not None else None
        except ValueError:
            if now is not None:
                continue  # unreadable on main, and repaired here
            was = None
        if was is None or was != now:
            errors.append(f"{ENTRY_DIR}/{name}: published on main, and edited or deleted here")
    return list(dict.fromkeys(errors)), why


def check_chain(path: Path) -> tuple[bool, list[str]]:
    """Return (chain_intact, list-of-error-strings)."""
    errors: list[str] = []
    if not path.is_file():
        return True, []  # capability-by-presence; nothing to check
    try:
        entries = list(iter_entries(path))
    except ValueError as exc:
        return False, [f"parse error: {exc}"]

    prev_obj: dict | None = None
    for line_no, obj in entries:
        declared = obj.get(PREV_SHA_FIELD)
        expected = GENESIS if prev_obj is None else chain_sha(prev_obj)
        if declared is None:
            errors.append(
                f"line {line_no}: missing '{PREV_SHA_FIELD}' field "
                f"(expected '{expected}')"
            )
        elif declared != expected:
            errors.append(
                f"line {line_no}: chain broken — declared prev_sha='{declared}', "
                f"expected '{expected}'"
            )
        prev_obj = obj

    return (len(errors) == 0), errors


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--path", required=True, help="Target JSONL file to verify")
    ap.add_argument(
        "--quiet",
        action="store_true",
        help="Only emit the final summary line; suppress per-line errors",
    )
    return ap.parse_args()


def main() -> int:
    args = parse_args()
    path = Path(args.path)
    not_compared = None
    try:
        intact, errors = check_chain(path)
        changed, not_compared = compare_with_main(path)
        errors = errors + check_entry_files(path) + changed
        intact = not errors
        if not entry_dir(path).is_dir():
            not_compared = None  # no entry files here that could have been compared
    except OSError as exc:
        print(f"IO error: {exc}", file=sys.stderr)
        return 2

    if intact:
        print(f"audit chain intact: {path}")
        if not_compared:
            print(f"WARN: entry files not compared with the main branch -- {not_compared}")
        return 0

    for err in errors:
        if not args.quiet or err.startswith((f"{ENTRY_DIR}/", path.name)):
            print(f"  [FAIL] {err}", file=sys.stderr)
    print(f"audit chain BROKEN: {path} ({len(errors)} error(s))")

    # Say what to do about it. This checker now ships downstream, and validate.sh calls
    # it with --quiet, so without this an adopter sees only "BROKEN" and no next step.
    # The two failure modes need opposite advice and must not be conflated:
    #   * every error is a MISSING prev_sha -> a pre-chain log, recoverable in one command
    #   * any error is a MISMATCH -> a real break; migrate refuses to re-bless it, on purpose
    only_missing = all("missing '" + PREV_SHA_FIELD + "'" in e for e in errors)
    if only_missing:
        print(
            "  -> Every entry is simply missing prev_sha, i.e. this log predates the "
            "hash chain. Fill them in with:\n"
            f"       python .agentcortex/tools/append_chain_entry.py migrate --path {path}\n"
            "     Commit the result: the append-only witness compares the merge-base "
            "copy to the working copy, so it stays red until the migration is committed "
            "and merged. That visibility is deliberate -- a rewrite of an audit log "
            "should be reviewable, not silent."
        )
    else:
        print(
            "  -> At least one entry declares a prev_sha that does not match its "
            "predecessor. `migrate` will REFUSE this on purpose: it only fills in missing "
            "values and never re-blesses a mismatch, because a tamper-evident log that "
            "can be silently repaired is not tamper-evident. Inspect the entries above, "
            "establish what happened, and record the finding -- do not overwrite the "
            "chain to make this green."
        )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
