#!/usr/bin/env python3
"""Append a hash-chained entry to a JSONL audit log.

Each appended JSON object carries a `prev_sha` field naming the
sha256[:8] of the canonical-form previous entry (with its own `prev_sha`
stripped before hashing for stability). The first (genesis) entry uses
`prev_sha: "GENESIS"`. Retroactive edits to history break the chain and
are caught by check_audit_chain.py at validate time.

Where an entry goes (ADR-003, amended 2027-01-02):
  * one with a `log` (a ship): a file of its own, `index/<log without .md>.json` next to
    the given INDEX.jsonl. Two branches that both ship write two files and do not conflict.
    Its `prev_sha` names every entry that no other entry names yet, joined by commas, so the
    chain closes again over branches that ran side by side.
  * any other (a lesson archive record): the last line of INDEX.jsonl, as before.
Lines that are in INDEX.jsonl stay there. `--path` is INDEX.jsonl in both cases, also when
the file does not exist.

Usage:
  # Append a new entry
  python .agentcortex/tools/append_chain_entry.py append \\
    --path .agentcortex/context/archive/INDEX.jsonl \\
    --entry '{"key": "value", "shipped": "2026-04-25"}'

  # One-time migration: add prev_sha to existing entries that lack it
  python .agentcortex/tools/append_chain_entry.py migrate \\
    --path .agentcortex/context/archive/INDEX.jsonl

Exit codes:
  0  success (an identical entry already recorded is a no-op: "already-recorded")
  1  usage / parse / IO error, or the entry's `log` is recorded for a different entry
  2  chain integrity failure during migration
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterator

PREV_SHA_FIELD = "prev_sha"
GENESIS = "GENESIS"
SHA_LEN = 8
LOG_FIELD = "log"
ENTRY_DIR = "index"
# /ship §3 final-archive name: `<worklog-key>-<YYYYMMDD>.md`, or `<worklog-key>--N-<YYYYMMDD>.md`
# for a same-day collision (a normalized key never contains `--`).
ARCHIVE_NAME_RE = re.compile(r"^(?P<key>.+?)(?:--(?P<n>\d+))?-(?P<date>\d{8})\.md$")


def canonical(entry: dict) -> str:
    """Deterministic JSON serialization for hashing.

    Excludes prev_sha so that re-computation never depends on the very field
    whose value is being computed.
    """
    body = {k: v for k, v in entry.items() if k != PREV_SHA_FIELD}
    return json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def chain_sha(entry: dict) -> str:
    return hashlib.sha256(canonical(entry).encode("utf-8")).hexdigest()[:SHA_LEN]


def iter_entries(path: Path) -> Iterator[tuple[int, dict]]:
    """Yield (line_no, parsed-entry) pairs."""
    if not path.is_file():
        return
    with path.open(encoding="utf-8") as f:
        for i, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {i}: invalid JSON ({exc})") from exc
            if not isinstance(obj, dict):
                raise ValueError(f"line {i}: not a JSON object")
            yield i, obj


def entry_dir(path: Path) -> Path:
    """Folder of the one-file-per-ship entries that belong to INDEX.jsonl `path`."""
    return path.parent / ENTRY_DIR


def entry_file(path: Path, log: str) -> Path:
    if not log.endswith(".md") or Path(log).name != log or "\\" in log or log.startswith("."):
        raise ValueError(f"'log' must be the bare name of the archived log, `<name>.md`: {log!r}")
    return entry_dir(path) / (log[: -len(".md")] + ".json")


def iter_entry_files(path: Path) -> Iterator[tuple[Path, dict]]:
    """Yield (file, parsed-entry) of the one-file-per-ship entries, by name."""
    folder = entry_dir(path)
    for file in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            obj = json.loads(file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError(f"{file.name}: invalid JSON ({exc})") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"{file.name}: not a JSON object")
        yield file, obj


def all_entries(path: Path) -> Iterator[tuple[str, dict]]:
    """Yield (where, entry): the lines of INDEX.jsonl, then the files next to it."""
    for line_no, obj in iter_entries(path):
        yield f"INDEX line {line_no}", obj
    for file, obj in iter_entry_files(path):
        yield f"{ENTRY_DIR}/{file.name}", obj


def parents(entry: dict) -> list[str]:
    """The hashes an entry names: one, or several where branches came together."""
    declared = entry.get(PREV_SHA_FIELD)
    return declared.split(",") if isinstance(declared, str) else []


def file_sha(entry: dict) -> str:
    """Hash of an entry that is a file of its own. Unlike `chain_sha` it covers `prev_sha` too:
    a line stands behind the one it names, a file could silently name another."""
    return hashlib.sha256(json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:SHA_LEN]


def known_hashes(path: Path) -> set[str]:
    return {chain_sha(obj) for _, obj in iter_entries(path)} | {file_sha(obj) for _, obj in iter_entry_files(path)}


def open_ends(path: Path) -> list[str]:
    """Hashes of the entries that no entry names yet."""
    return sorted(known_hashes(path) - {sha for _, obj in all_entries(path) for sha in parents(obj)})


def last_entry(path: Path) -> dict | None:
    last = None
    for _, obj in iter_entries(path):
        last = obj
    return last


def _duplicate_log_message(log: str, where: str) -> str:
    """One INDEX entry per archived log: a second ship that reuses a key on the same
    day must archive under a new name, or INDEX would point at the first ship's log."""
    m = ARCHIVE_NAME_RE.match(log)
    if m:
        name = f"{m.group('key')}--{int(m.group('n') or 1) + 1}-{m.group('date')}.md"
    else:
        name = "<worklog-key>--2-<YYYYMMDD>.md"
    return (
        f"log '{log}' is already recorded ({where}) for a different entry; "
        f"nothing was written. Archive this Work Log under an unused name, e.g. '{name}' "
        f"(then the next free N), without overwriting the existing archive, and record that name. "
        f"(Re-running the identical entry, e.g. a ship retry, is accepted as already recorded.)"
    )


def find_recorded(path: Path, entry: dict) -> dict | None:
    """Return the existing entry when `entry` is an identical re-append (a retried ship);
    raise ValueError when its `log` is already recorded for a different entry."""
    log = entry.get(LOG_FIELD)
    if not isinstance(log, str) or not log:
        return None
    for where, existing in all_entries(path):
        if existing.get(LOG_FIELD) == log:
            if canonical(existing) == canonical(entry):
                return existing
            raise ValueError(_duplicate_log_message(log, where))
    return None


def append_chained(path: Path, entry: dict) -> dict:
    """Append `entry` with computed prev_sha. Returns the entry as written, or the
    existing entry unchanged when `entry` is an identical re-append (see find_recorded)."""
    if not isinstance(entry, dict):
        raise ValueError("entry must be a JSON object")
    if PREV_SHA_FIELD in entry:
        raise ValueError(f"entry must not contain '{PREV_SHA_FIELD}' (computed by helper)")
    recorded = find_recorded(path, entry)
    if recorded is not None:
        return recorded
    prev = last_entry(path)
    entry_with_chain = dict(entry)
    entry_with_chain[PREV_SHA_FIELD] = chain_sha(prev) if prev is not None else GENESIS
    line = json.dumps(entry_with_chain, sort_keys=True, ensure_ascii=False) + "\n"

    path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_BINARY", 0)  # no CRLF on Windows
    fd = os.open(str(path), flags, 0o644)
    try:
        os.write(fd, line.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    return entry_with_chain


def record_ship(path: Path, entry: dict) -> tuple[dict, Path]:
    """Write the entry of an archived log as a file of its own. Returns (entry, file)."""
    if PREV_SHA_FIELD in entry:
        raise ValueError(f"entry must not contain '{PREV_SHA_FIELD}' (computed by helper)")
    target = entry_file(path, entry[LOG_FIELD])
    recorded = find_recorded(path, entry)
    if recorded is not None:
        return recorded, target
    written = dict(entry)
    written[PREV_SHA_FIELD] = ",".join(open_ends(path)) or GENESIS
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(written, sort_keys=True, ensure_ascii=False, indent=1) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, target)
    return written, target


def migrate(path: Path) -> int:
    """Fill prev_sha for existing entries that LACK it. Never re-bless tampering.

    Migration is scoped (per ADR-003 §Migration) to entries that have no
    prev_sha at all — i.e. pre-ADR data. An entry that already carries a
    prev_sha whose value does NOT match the recomputed value is tampering,
    not un-migrated data: migrate raises ValueError and writes nothing, so it
    cannot be used to launder a forged chain (audit C2 / Work Log D-2).

    Returns the number of entries updated (prev_sha added). Pre-migration
    tampering of an entry that lacks prev_sha is still undetectable; the
    guarantee here is only that migrate will not overwrite a present-but-wrong
    prev_sha.

    Raises:
        ValueError: an entry has a prev_sha that mismatches the recomputed
            value (possible tampering). No write occurs.
    """
    if not path.is_file():
        return 0
    entries = [obj for _, obj in iter_entries(path)]
    updated_count = 0
    for i, obj in enumerate(entries):
        expected_prev = GENESIS if i == 0 else chain_sha(entries[i - 1])
        current = obj.get(PREV_SHA_FIELD)
        if current is None:
            # genuinely un-migrated entry → fill it
            obj[PREV_SHA_FIELD] = expected_prev
            updated_count += 1
        elif current != expected_prev:
            # present but wrong → tampering. Refuse before any write.
            raise ValueError(
                f"line {i + 1}: existing {PREV_SHA_FIELD}={current!r} != expected "
                f"{expected_prev!r}; refusing to re-bless (possible tampering). "
                f"Use check_audit_chain.py to inspect; migrate only fills missing prev_sha."
            )
        # else: present and correct → leave unchanged
    if updated_count == 0:
        return 0
    # Atomic-replace whole file with migrated entries
    tmp = path.with_suffix(path.suffix + ".migrate.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for obj in entries:
            f.write(json.dumps(obj, sort_keys=True, ensure_ascii=False) + "\n")
    os.replace(tmp, path)
    return updated_count


def cmd_append(args: argparse.Namespace) -> int:
    try:
        entry = json.loads(args.entry)
    except json.JSONDecodeError as exc:
        print(f"--entry must be valid JSON: {exc}", file=sys.stderr)
        return 1
    try:
        path = Path(args.path)
        recorded = None
        if isinstance(entry, dict) and PREV_SHA_FIELD not in entry:
            recorded = find_recorded(path, entry)
        if recorded is not None:
            print(json.dumps({"status": "already-recorded", "prev_sha": recorded.get(PREV_SHA_FIELD)}))
            return 0
        if isinstance(entry, dict) and isinstance(entry.get(LOG_FIELD), str) and entry[LOG_FIELD]:
            written, file = record_ship(path, entry)
        else:
            written, file = append_chained(path, entry), path
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps({"status": "ok", "prev_sha": written[PREV_SHA_FIELD], "file": file.as_posix()}))
    return 0


def cmd_migrate(args: argparse.Namespace) -> int:
    try:
        n = migrate(Path(args.path))
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps({"status": "ok", "migrated": n}))
    return 0


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)

    a = sub.add_parser("append", help="Append a new chained entry")
    a.add_argument("--path", required=True)
    a.add_argument("--entry", required=True, help="JSON object (must NOT contain prev_sha)")

    m = sub.add_parser("migrate", help="Forward-compute prev_sha for existing entries lacking it")
    m.add_argument("--path", required=True)

    return ap.parse_args()


def main() -> int:
    args = parse_args()
    if args.command == "append":
        return cmd_append(args)
    if args.command == "migrate":
        return cmd_migrate(args)
    print(f"unknown command: {args.command}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
