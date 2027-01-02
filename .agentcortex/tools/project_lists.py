#!/usr/bin/env python3
"""The lists of a project: its specs, its decisions (ADRs) and what was shipped (ADR-015).

`current_state.md` does not keep these lists. They come from the files themselves: the head
of each spec and ADR (`status`, `title`), and the archive index that `/ship` writes. So
nobody maintains them by hand, and two branches that each add something do not conflict.

Usage:
  python .agentcortex/tools/project_lists.py                 # all three, the last 5 ships
  python .agentcortex/tools/project_lists.py specs | adrs
  python .agentcortex/tools/project_lists.py ships [--last N] [--about WORD]
  python .agentcortex/tools/project_lists.py check           # used by validate
  python .agentcortex/tools/project_lists.py move            # once, for an older state file

`--about` keeps the ships that name a file, a spec, a module or a word.
`move` takes the lists out of an older `current_state.md` and puts them, word for word, into
`.agentcortex/context/archive/state/`. Interrupted or called again, it finishes or does nothing.

`check` FAILs when a spec or an ADR that the main branch has is gone here and nothing says what became of
it: keep the file (`status: cancelled` or `superseded`), or name it in the document that takes
its place (`Replaces <file name>`). The rest of its findings are WARNs.

Exit codes: 0 = done (also with a WARN), 1 = a FAIL of `check`, `move` refused and wrote
nothing, or a file could not be read.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import hashlib
import io
import re
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from append_chain_entry import all_entries  # noqa: E402
from check_audit_chain import git_at, published  # noqa: E402

STATE = ".agentcortex/context/current_state.md"
ARCHIVE = ".agentcortex/context/archive"
INDEX = f"{ARCHIVE}/INDEX.jsonl"
SPEC_DIRS = ("docs/specs", ".agentcortex/specs")
ADR_DIRS = ("docs/adr", ".agentcortex/adr")
NO_STATUS = "no status"

LIST_LINE = re.compile(r"^- \*\*(ADR Index|Spec Index|Canonical Commands)\*\*")
LIST_SECTIONS = ("## Ship History", "## Spec Index Archive")
COMMAND = re.compile(r"^\s+- `/?([a-z0-9-]+)`")
POINTER = (
    "- **Specs, decisions, ships**: not listed here. `python .agentcortex/tools/project_lists.py` "
    "prints them from the files; without Python: `ls docs/adr docs/specs .agentcortex/context/archive`.\n"
)


# --------------------------------------------------------------------------- #
# Reading
# --------------------------------------------------------------------------- #


def head(path: Path) -> dict[str, str]:
    """`status`, `title` and `applies_to` of a document; the first heading where there is no title."""
    text = path.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
    found: dict[str, str] = {}
    body = text
    if text.startswith("---\n") and "\n---" in text[3:]:
        end = text.index("\n---", 3)
        body = text[end + 4 :]
        for key, value in re.findall(r"(?m)^(status|title):[ \t]*(.*)$", text[:end]):
            found.setdefault(key, re.sub(r"\s+#.*$", "", value).strip().strip("\"'"))
        covers = re.search(r"(?m)^applies_to:[ \t]*(.*(?:\n[ \t]+-.*)*)", text[:end])
        if covers:
            found["applies_to"] = ", ".join(re.findall(r"[^\s\"'\[\],]{2,}|\*", re.sub(r"(?m)#.*$", "", covers.group(1))))
    if not found.get("title"):
        heading = re.search(r"(?m)^# (.+)$", body)
        found["title"] = heading.group(1).strip() if heading else path.stem
    return found


def documents(root: Path, folders: tuple[str, ...], pattern: str) -> list[tuple[str, dict[str, str]]]:
    return [
        (path.relative_to(root).as_posix(), head(path))
        for folder in folders
        for path in sorted((root / folder).glob(pattern))
        if is_document(path.relative_to(root).as_posix())
    ]


def spec_lines(root: Path) -> list[str]:
    """A cancelled spec is kept as a file and is in no list."""
    return [
        f"- {name} - {info['title']} [{info.get('status') or NO_STATUS}]"
        for name, info in documents(root, SPEC_DIRS, "*.md")
        if info.get("status") != "cancelled"
    ]


def adr_lines(root: Path) -> list[str]:
    return [
        f"- {name} - {info['title']} [{info.get('status') or NO_STATUS}]"
        + (f" · applies_to: {info['applies_to']}" if info.get("applies_to") else "")
        for name, info in documents(root, ADR_DIRS, "ADR-*.md")
    ]


def ship_lines(root: Path, last: int | None, about: str | None) -> list[str]:
    """Newest first. Ships of one day stand in the order of the index."""
    ships = [entry for _, entry in all_entries(root / INDEX) if entry.get("log")]
    ships = sorted(ships, key=lambda entry: str(entry.get("shipped", "")))[::-1]
    lines = []
    for entry in ships:
        if about and about.lower() not in str(entry).lower():
            continue
        what = entry.get("what") or "; ".join(map(str, entry.get("decisions") or []))
        ref = f" ({entry['ref']})" if entry.get("ref") else ""
        lines.append(f"- {entry.get('shipped', '?')} {what or entry.get('branch', '')}{ref} - {ARCHIVE}/{entry['log']}")
    lines = lines[:last] if last else lines
    older = [path.relative_to(root).as_posix() for name in ("INDEX.md", "ship-history*.md", "state/*.md")
             for path in sorted((root / ARCHIVE).glob(name))]  # fmt: skip
    if older:
        lines.append(f"- older ones may stand only in: {', '.join(older)}")
    return lines


# --------------------------------------------------------------------------- #
# Check
# --------------------------------------------------------------------------- #


def deleted_documents(root: Path) -> tuple[list[str], str | None]:
    """(specs and ADRs the main branch has and that are gone here, why it could not be compared)."""
    git = git_at(root)
    commits, why = published(git)
    folders = [f"./{folder}/" for folder in SPEC_DIRS + ADR_DIRS]
    had = {name: base for base in commits or ["HEAD"] for name in (git("ls-tree", "-z", "--name-only", base, *folders) or "").split("\0")}
    gone = [
        name
        for name, base in had.items()
        if is_document(name) and not (root / name).is_file()
        # A draft is nobody's promise yet.
        and not re.search(r"(?m)^status:[ \t]*(draft|raw)\b", git("show", f"{base}:./{name}") or "")
    ]
    said = "\n".join(
        line
        for folder in SPEC_DIRS + ADR_DIRS
        for path in (root / folder).glob("*.md")
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines()
        if re.search(r"\b(replaces|supersedes)\b", line, re.I)
    )
    return [name for name in gone if not re.search(rf"(?<![\w.-]){re.escape(Path(name).name)}(?![\w-])", said)], why


def is_document(name: str) -> bool:
    """A spec or an ADR, not a README or a working file next to them."""
    path = Path(name)
    if path.parent.as_posix().endswith("adr"):
        return path.match("ADR-*.md")
    return path.suffix == ".md" and path.name[0] not in "._" and path.stem.lower() != "readme"


def listed_but_gone(root: Path, text: str) -> list[str]:
    """Specs and ADRs that the two indexes of an older state file name and that are not on disk.

    Not the ship history: it tells what was, and may name a file that somebody removed since."""
    indexes = "".join(line for kind, block in blocks(text, root) if "Index" in kind for line in block)
    named = re.findall(r"(?:docs|\.agentcortex)/(?:specs|adr)/[^\s()\[\]`*<>|]+\.md", indexes)
    return [name for name in dict.fromkeys(named) if not (root / name).is_file()]


def find_problems(root: Path) -> list[str]:
    deleted, not_compared = deleted_documents(root)
    problems = [
        f"FAIL: {name} -- main has it and it is gone here. Keep the file (`status: cancelled` or `superseded`), or write "
        f"`Replaces {Path(name).name}` in the document that takes its place"
        for name in deleted
    ]
    if not_compared and any(documents(root, folders, "*.md") for folders in (SPEC_DIRS, ADR_DIRS)):
        problems.append(f"WARN: deleted specs and ADRs not compared with the main branch -- {not_compared}")
    for name, info in documents(root, SPEC_DIRS, "*.md") + documents(root, ADR_DIRS, "ADR-*.md"):
        if not info.get("status"):
            problems.append(f"WARN: {name} -- no `status` in its head, so a search by status does not find it")
    numbers: dict[str, list[str]] = {}
    for name, _ in documents(root, ADR_DIRS, "ADR-*.md"):
        number = re.match(r"ADR-(\d+)", Path(name).name)
        if number:
            numbers.setdefault(number.group(1), []).append(name)
    for number, names in sorted(numbers.items()):
        if len(names) > 1:
            problems.append(f"WARN: ADR-{number} is there {len(names)} times ({', '.join(names)}); give the newer one the next free number")
    state = root / STATE
    text = state.read_text(encoding="utf-8-sig") if state.is_file() else ""
    problems += [f"FAIL: {STATE} lists {name}, and that file is gone" for name in listed_but_gone(root, text)]
    if split_lists(text, root)[1]:
        problems.append(
            f"WARN: {STATE} still holds lists that now come from the files. They move at the next `/ship`, or now: "
            "python .agentcortex/tools/project_lists.py move"
        )
    return problems


# --------------------------------------------------------------------------- #
# Move
# --------------------------------------------------------------------------- #


def in_code(lines: list[str]) -> set[int]:
    """Numbers of the lines in a fenced code block. A fence that nobody closes is none."""
    found: set[int] = set()
    i = 0
    while i < len(lines):
        opens = re.match(r" {0,3}(`{3,}(?!.*`)|~{3,})", lines[i])
        if opens:
            mark = opens.group(1)
            ends = re.compile(rf" {{0,3}}{re.escape(mark[0])}{{{len(mark)},}}\s*$")
            close = next((j for j in range(i + 1, len(lines)) if ends.match(lines[j])), None)
            if close is not None:
                found.update(range(i, close + 1))
                i = close
        i += 1
    return found


def blocks(text: str, root: Path) -> Iterator[tuple[str, list[str]]]:
    """The file in its order, as (name of the list, lines); the name is empty for what stays.

    The list of commands goes too, but only when every line names a workflow that is there:
    a command somebody added by hand would not be found anywhere else."""
    lines = text.splitlines(keepends=True)
    code = in_code(lines)
    i = 0
    while i < len(lines):
        start = i
        i += 1
        found = None if start in code else LIST_LINE.match(lines[start])
        section = None if start in code else next((s for s in LIST_SECTIONS if re.match(rf"{s}(\s|$)", lines[start])), None)
        if found:
            name = found.group(1)
            item = re.compile(r"[ \t]+\S|- \S*(?:docs|\.agentcortex)/(?:specs|adr)/" if "Index" in name else r"[ \t]+\S")
            while True:
                after = i
                while after < len(lines) and not lines[after].strip():
                    after += 1  # an empty line between two items does not end the list
                if after == len(lines) or not item.match(lines[after]):
                    break
                i = after + 1
            if name == "Canonical Commands":
                names = [COMMAND.match(line) for line in lines[start + 1 : i] if line.strip()]
                if not all(n and (root / f".agent/workflows/{n.group(1)}.md").is_file() for n in names):
                    name = ""
            yield name, lines[start:i]
        elif section:
            while i < len(lines) and (i in code or not lines[i].startswith("## ")):
                i += 1
            yield section, lines[start:i]
        else:
            yield "", lines[start:i]


def split_lists(text: str, root: Path) -> tuple[str, str]:
    """(state file without the lists, the lists), each line in exactly one of them."""
    parts = list(blocks(text, root))
    return tuple("".join(line for name, block in parts if bool(name) is listed for line in block) for listed in (False, True))  # type: ignore[return-value]


def looks_like_a_list(text: str) -> list[str]:
    """Lines that stay although they read like one of the lists; a person should look at them."""
    lines = text.splitlines()
    code = in_code(lines)
    pattern = re.compile(r"\s*- \S*(?:docs|\.agentcortex)/(?:specs|adr)/\S+\.md|### Ship-")
    return [line.strip() for i, line in enumerate(lines) if i not in code and pattern.match(line)]


def move_lists(root: Path, now: datetime.datetime) -> tuple[int, str]:
    from guard_context_write import main as guard_main, read_text_and_sha  # noqa: PLC0415

    state = root / STATE
    text, sha = read_text_and_sha(state)
    if text is None:
        return 1, f"{STATE} not found"
    rest, lists = split_lists(text, root)
    if not lists:
        return 0, f"nothing to move: {STATE} holds no lists"
    # The place of the first list; a file without a top-level bullet gets the line at its end.
    first = next(
        (rest[: m.start()] for m in re.finditer(r"(?m)^(?:- \*\*Active Backlog|> \[!NOTE\]|## )", rest)),
        rest.rstrip("\n") + "\n",
    )
    new = rest if POINTER in rest else first + POINTER + rest[len(first) :]
    if sorted((new.replace(POINTER, "", 1) + lists).splitlines()) != sorted(text.replace(POINTER, "", 1).splitlines()):
        return 1, "refused: a line would have been lost; nothing was written"
    new = re.sub(
        r"(?m)^(- \*\*Update Sequence\*\*:[ \t]*)(\d+)", lambda m: m.group(1) + str(int(m.group(2)) + 1), new, count=1
    )
    new = re.sub(
        r"(?m)^(- \*\*Last Updated\*\*:[ \t]*).*$", lambda m: m.group(1) + now.strftime("%Y-%m-%dT%H:%M:%SZ"), new, count=1
    )
    # The name holds a hash of the content: two branches that move the same lists write the same file.
    name = f"{ARCHIVE}/state/lists-{hashlib.sha256(lists.encode('utf-8')).hexdigest()[:8]}.md"
    page = (
        "# Lists from the State File\n\n"
        f"> Word for word from `{STATE}`. They are no longer kept there: the specs, the ADRs and the archive\n"
        "> index say the same (`python .agentcortex/tools/project_lists.py`). In a code block, because the links in\n"
        "> them were written for the folder above.\n\n~~~~text\n" + lists.rstrip("\n") + "\n~~~~\n"
    )
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    # guard-exempt: a new file, named by its content; the state file below goes through the guard
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(page)
    with tempfile.TemporaryDirectory() as folder:
        draft = Path(folder) / "current_state.md"
        draft.write_text(new, encoding="utf-8")
        argv, sys.argv = sys.argv, [
            "guard_context_write.py", "write", "--root", str(root), "--path", STATE,
            "--lock-key", "ship-ssot", "--input", str(draft), "--expected-sha", sha,
        ]  # fmt: skip
        said = io.StringIO()
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                code = guard_main()
        finally:
            sys.argv = argv
    if code:
        return 1, f"refused: {said.getvalue().strip()}"
    gone = listed_but_gone(root, text)
    left = looks_like_a_list(new)
    note = f"\nThey name files that are not there any more: {', '.join(gone)}" if gone else ""
    if left:
        note += f"\n{len(left)} lines that read like a list stay in the state file; look at them: {left[0][:100]}"
    return 0, f"moved {len(lists.splitlines())} lines from {STATE} to {name}{note}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print a project's specs, ADRs and ships from the files themselves.")
    parser.add_argument("what", nargs="?", default="all", choices=["all", "specs", "adrs", "ships", "check", "move"])
    parser.add_argument("--root", default=".", help="Repository root (default: cwd)")
    parser.add_argument("--last", type=int, help="ships: only the newest N (`all`: 5)")
    parser.add_argument("--about", help="ships: only those that name this word, file or spec")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        if args.what == "move":
            code, message = move_lists(root, datetime.datetime.now(datetime.timezone.utc))
            print(message)
            return code
        if args.what == "check":
            problems = find_problems(root)
            for problem in problems:
                print(problem)
            return 1 if any(problem.startswith("FAIL") for problem in problems) else 0
        last = args.last or (5 if args.what == "all" and not args.about else None)
        parts = {
            "specs": lambda: spec_lines(root),
            "adrs": lambda: adr_lines(root),
            "ships": lambda: ship_lines(root, last, args.about),
        }
        for name in parts if args.what == "all" else [args.what]:
            if args.what == "all":
                print({"specs": "Specs", "adrs": "Decisions", "ships": "Ships, newest first"}[name] + ":")
            print("\n".join(parts[name]()) or "(none)")
    except (OSError, ValueError) as exc:
        print(f"project_lists: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
