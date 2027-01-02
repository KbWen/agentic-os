"""The lists of specs, ADRs and ships come from the files (ADR-015), one file per ship (ADR-003)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / ".agentcortex/tools"
sys.path.insert(0, str(TOOLS))

import append_chain_entry as ace  # noqa: E402
import project_lists  # noqa: E402

INDEX = ".agentcortex/context/archive/INDEX.jsonl"
STATE = ".agentcortex/context/current_state.md"
OLD_STATE = """# Project Current State (vNext)

- **Project Intent**: Seats for a cinema.
- **Last Updated**: 2026-12-01T00:00:00Z
- **Update Sequence**: 7
- **ADR Index**: `docs/adr/ADR-001-store.md` (accepted) - on the header line
  - [ADR-002](../../docs/adr/ADR-002-mail.md) - a link · applies_to: src/**
- **Active Backlog**: none
- **Spec Index** (project specs at `docs/specs/`):
  - docs/specs/orders.md - Orders, [shipped 2026-11-01]
- **Canonical Commands**:
  - `/ship`: Consolidate evidence.
- **Our Rule**: prices are in cents.

## Global Lessons (AI Error Pattern Registry)

- [Category: a][Severity: HIGH][Trigger: b][prev: GENESIS] Never round twice. See `## Ship History`.

```text
## Ship History
an example in a code block stays
```

## Ship History

### Ship-a-2026-11-01
- Shipped: orders — für alle

## Our Own Section

- kept

## Spec Index Archive

  - docs/specs/old.md - Old, [shipped 2025-01-01]
"""


def tool(name: str, *args: str, root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(TOOLS / name), *args], cwd=root, capture_output=True, text=True, encoding="utf-8"
    )


def git(root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", *args],
        cwd=root, capture_output=True, text=True, encoding="utf-8",
    )  # fmt: skip
    assert done.returncode == 0, (args, done.stdout, done.stderr)
    return done.stdout


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return path


def doc(status: str, title: str | None = None, heading: str = "Heading") -> str:
    return f"---\nstatus: {status}\n" + (f"title: {title}\n" if title else "") + f"---\n\n# {heading}\n"


def ship(root: Path, log: str, **more: object) -> dict:
    write(root, f".agentcortex/context/archive/{log}", "# Work Log\n")
    entry = {"log": log, "branch": "b", "shipped": "2027-01-02", **more}
    done = tool("append_chain_entry.py", "append", "--path", INDEX, "--entry", json.dumps(entry), root=root)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def chain(root: Path) -> subprocess.CompletedProcess[str]:
    return tool("check_audit_chain.py", "--path", INDEX, "--quiet", root=root)


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    write(tmp_path, ".agent/workflows/ship.md", "# ship\n")
    write(tmp_path, ".gitignore", ".agentcortex/context/.guard_receipt.json\n.agentcortex/context/.guard_receipts/\n.agentcortex/context/.guard_locks/\n")
    write(tmp_path, STATE, OLD_STATE)
    write(tmp_path, "docs/specs/orders.md", doc("shipped", '"Orders"  # a note'))
    write(tmp_path, "docs/specs/old.md", doc("shipped", heading="Old rules"))
    write(tmp_path, "docs/specs/gone.md", doc("cancelled", "Gone"))
    write(tmp_path, "docs/specs/_product-backlog.md", doc("living", "Backlog"))
    write(tmp_path, "docs/adr/ADR-001-store.md", doc("accepted", heading="ADR-001: Store"))
    write(tmp_path, "docs/adr/ADR-002-mail.md", "# ADR-002: Mail\n")
    return tmp_path


# --- the printed lists ----------------------------------------------------- #


def test_specs_and_adrs_come_from_the_heads_of_the_files(project: Path) -> None:
    assert project_lists.spec_lines(project) == [
        "- docs/specs/old.md - Old rules [shipped]",
        "- docs/specs/orders.md - Orders [shipped]",
    ]
    write(project, "docs/adr/ADR-003-x.md", "---\nstatus: accepted\napplies_to:\n  - \"src/**\"\n  - docs/*.md  # why\nlifecycle:\n  owner: x\n---\n\n# ADR-003: X\n")
    assert project_lists.adr_lines(project) == [
        "- docs/adr/ADR-001-store.md - ADR-001: Store [accepted]",
        "- docs/adr/ADR-002-mail.md - ADR-002: Mail [no status]",
        "- docs/adr/ADR-003-x.md - ADR-003: X [accepted] · applies_to: src/**, docs/*.md",
    ]


def test_ships_come_from_old_lines_and_new_files(project: Path) -> None:
    write(project, INDEX, json.dumps({"log": "old-20261101.md", "shipped": "2026-11-01", "decisions": ["d1"],
                                      "modules": ["src/orders.py"], "prev_sha": "GENESIS"}) + "\n")  # fmt: skip
    before = (project / INDEX).read_bytes()
    ship(project, "new-20270102.md", what="Guests change their seats", ref="PR 7", modules=["src/seats.py"])
    assert (project / INDEX).read_bytes() == before, "the old index stays word for word"
    assert project_lists.ship_lines(project, None, None) == [
        "- 2027-01-02 Guests change their seats (PR 7) - .agentcortex/context/archive/new-20270102.md",
        "- 2026-11-01 d1 - .agentcortex/context/archive/old-20261101.md",
    ]
    assert len(project_lists.ship_lines(project, 1, None)) == 1
    found = tool("project_lists.py", "ships", "--about", "src/orders.py", root=project).stdout
    assert "old-20261101.md" in found and "new-20270102.md" not in found


def test_a_project_with_nothing_yet_prints_none(tmp_path: Path) -> None:
    done = tool("project_lists.py", root=tmp_path)
    assert done.returncode == 0 and done.stdout.count("(none)") == 3


# --- move ------------------------------------------------------------------ #


def test_move_takes_the_lists_word_for_word_and_nothing_else(project: Path) -> None:
    done = tool("project_lists.py", "move", root=project)
    assert done.returncode == 0, done.stdout + done.stderr
    state = (project / STATE).read_text(encoding="utf-8")
    (page,) = (project / ".agentcortex/context/archive/state").glob("lists-*.md")
    moved = page.read_text(encoding="utf-8")
    for line in OLD_STATE.splitlines():
        if re.match(r"- \*\*(Update Sequence|Last Updated)", line):
            continue
        assert (line in state.splitlines()) or (line in moved.splitlines()), line
    for kept in ("- **Our Rule**: prices are in cents.", "## Our Own Section", "an example in a code block stays"):
        assert kept in state and kept not in moved
    for gone in ("**ADR Index**", "**Spec Index**", "**Canonical Commands**", "## Spec Index Archive", "### Ship-a"):
        assert gone in moved and gone not in state
    assert "- **Update Sequence**: 8" in state and "2026-12-01" not in state
    assert state.count("project_lists.py") == 1
    assert state.index("project_lists.py") < state.index("**Active Backlog**")


@pytest.mark.parametrize(
    ("old", "new", "goes", "stays"),
    [
        # An empty line inside a list
        ("  - [ADR-002]", "\n  - [ADR-002]", "ADR-002-mail.md", None),
        # A code block with a heading inside the history
        ("### Ship-a", "```\n## Not a heading\n```\n### Ship-a", "### Ship-a", None),
        # A fence that nobody closes hides nothing
        ("Never round twice.", "Never.\n```\n", "### Ship-a", None),
        ("Never round twice.", "Never.\n```x``` is code in a line.", "### Ship-a", None),
        # The other kind of fence
        ("```text\n## Ship History\nan example in a code block stays\n```", "~~~\n## Ship History\nexample\n~~~", "### Ship-a", "example"),
        ("## Spec Index Archive", "## Spec Index Archive (older)", "old.md", None),
        # Items at the left edge
        ("  - docs/specs/orders.md", "- docs/specs/orders.md", "docs/specs/orders.md", "**Our Rule**"),
    ],
)
def test_move_understands_files_written_by_hand(project: Path, old: str, new: str, goes: str, stays: str | None) -> None:
    text = OLD_STATE.replace(old, new)
    if "Never.\n" in new:  # leave no other fence that could close it
        text = text.replace("```text\n## Ship History\nan example in a code block stays\n```\n", "")
    assert text != OLD_STATE
    write(project, STATE, text)
    assert "lines that read like a list stay" not in tool("project_lists.py", "move", root=project).stdout
    state = (project / STATE).read_text(encoding="utf-8")
    (page,) = (project / ".agentcortex/context/archive/state").glob("lists-*.md")
    moved = page.read_text(encoding="utf-8")
    assert goes in moved and goes not in state
    assert stays is None or (stays in state and stays not in moved)


def test_move_names_what_it_did_not_understand(project: Path) -> None:
    write(project, STATE, OLD_STATE.replace("## Our Own Section\n", "## Our Own Section\n\n- docs/specs/orders.md - still here\n"))
    assert "1 lines that read like a list stay" in tool("project_lists.py", "move", root=project).stdout


def test_move_twice_does_nothing_the_second_time(project: Path) -> None:
    tool("project_lists.py", "move", root=project)
    before = (project / STATE).read_bytes()
    done = tool("project_lists.py", "move", root=project)
    assert done.returncode == 0 and "nothing to move" in done.stdout
    assert (project / STATE).read_bytes() == before


def test_move_keeps_a_command_somebody_added(project: Path) -> None:
    write(project, STATE, OLD_STATE.replace("  - `/ship`: Consolidate evidence.\n", "  - `/ship`: x\n  - `make prod`: ours\n"))
    assert tool("project_lists.py", "move", root=project).returncode == 0
    assert "  - `make prod`: ours" in (project / STATE).read_text(encoding="utf-8")


def test_move_refuses_while_another_session_writes(project: Path) -> None:
    import guard_context_write as guard  # noqa: PLC0415

    with guard.file_lock(guard.lock_path_for_target(project.resolve(), (project / STATE).resolve()), metadata={"target": STATE}):
        done = tool("project_lists.py", "move", root=project)
    assert done.returncode == 1 and "refused" in done.stdout
    assert (project / STATE).read_text(encoding="utf-8") == OLD_STATE


# --- check ----------------------------------------------------------------- #


def check(root: Path) -> tuple[int, str]:
    done = tool("project_lists.py", "check", root=root)
    return done.returncode, done.stdout


def test_check_an_old_state_file_is_valid(project: Path) -> None:
    code, said = check(project)
    assert code == 0 and "still holds lists" in said and "ADR-002-mail.md -- no `status`" in said
    (project / "docs/specs/old.md").unlink()
    code, said = check(project)
    assert code == 1 and "lists docs/specs/old.md, and that file is gone" in said


def test_check_two_decisions_with_one_number(project: Path) -> None:
    write(project, "docs/adr/ADR-001-other.md", doc("accepted", "Other"))
    code, said = check(project)
    assert code == 0 and "ADR-001 is there 2 times" in said


def test_check_a_deleted_spec_or_adr_fails_until_something_says_why(project: Path) -> None:
    write(project, "docs/specs/idea.md", doc("draft", "Idea"))
    tool("project_lists.py", "move", root=project)
    git(project, "init", "-q")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "start")
    git(project, "update-ref", "refs/remotes/origin/main", "HEAD")
    for name in ("docs/specs/orders.md", "docs/adr/ADR-001-store.md", "docs/specs/idea.md"):
        (project / name).unlink()
    git(project, "add", "-A")
    git(project, "commit", "-qm", "away")
    code, said = check(project)
    assert code == 1 and "docs/specs/orders.md" in said and "ADR-001-store.md" in said
    assert "idea.md" not in said, "a draft binds nobody"
    write(project, "docs/specs/sales.md", doc("shipped", "Sales") + "\nReplaces orders.md and ADR-001-store.md.\n")
    assert check(project)[0] == 0


def test_check_a_spec_that_only_the_ship_history_names_may_be_gone(project: Path) -> None:
    write(project, STATE, OLD_STATE.replace("orders — für alle", "merged docs/specs/basket.md into docs/specs/orders.md"))
    assert check(project)[0] == 0
    assert "not there any more" not in tool("project_lists.py", "move", root=project).stdout


def test_check_a_deletion_in_the_last_commit_of_main_is_seen(project: Path) -> None:
    tool("project_lists.py", "move", root=project)
    write(project, "docs/adr/README.md", "# Our decisions\n")
    git(project, "init", "-q", "-b", "master")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "start")
    assert check(project)[0] == 0
    (project / "docs/adr/README.md").unlink()
    git(project, "commit", "-qam", "a readme is no decision")
    assert check(project)[0] == 0
    (project / "docs/specs/orders.md").unlink()
    write(project, "docs/specs/more.md", doc("shipped") + "\nReplaces reorders.md.\n")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "away")
    code, said = check(project)
    assert code == 1 and "docs/specs/orders.md" in said


def test_check_says_when_it_could_not_compare(project: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    git(project, "init", "-q", "-b", "main")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "start")
    git(project, "checkout", "-q", "-b", "work")
    (project / "docs/specs/orders.md").unlink()
    git(project, "commit", "-qam", "away")
    clone = tmp_path_factory.mktemp("shallow") / "clone"
    git(project, "clone", "-q", "--depth", "1", "-b", "work", project.resolve().as_uri(), str(clone))
    assert "not compared with the main branch -- the clone is shallow" in check(clone)[1]


# --- one file per ship ----------------------------------------------------- #


def start(project: Path) -> None:
    write(project, INDEX, "")
    (project / INDEX).unlink()
    ace.append_chained(project / INDEX, {"log": "first-20261101.md", "shipped": "2026-11-01"})
    git(project, "init", "-q", "-b", "main")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "start")


def test_two_branches_that_both_ship_and_add_a_spec_merge(project: Path) -> None:
    tool("project_lists.py", "move", root=project)
    start(project)
    for name in ("one", "two"):
        git(project, "checkout", "-q", "-b", name, "main")
        write(project, f"docs/specs/{name}.md", doc("shipped", name.title()))
        write(project, f"docs/adr/ADR-10{len(name)}-{name}.md", doc("accepted", name.title()))
        ship(project, f"{name}-20270102.md", what=name)
        git(project, "add", "-A")
        git(project, "commit", "-qm", name)
    git(project, "merge", "--no-edit", "one")
    assert chain(project).returncode == 0
    said = ship(project, "three-20270103.md", what="three")
    assert said["prev_sha"].count(",") == 1, "the next ship names both"
    assert chain(project).returncode == 0, chain(project).stderr
    listed = tool("project_lists.py", root=project).stdout
    assert all(word in listed for word in ("specs/one.md", "specs/two.md", "one-20270102", "two-20270102", "three-20270103"))


def test_both_branches_move_the_same_old_lists(project: Path) -> None:
    start(project)
    for name in ("one", "two"):
        git(project, "checkout", "-q", "-b", name, "main")
        assert tool("project_lists.py", "move", root=project).returncode == 0
        time.sleep(1.1)  # the receipts of the guard hold the time; a project ignores them, as `deploy.sh` sets it up
        text = (project / STATE).read_text(encoding="utf-8")
        write(project, STATE, re.sub(r"(Last Updated\*\*: ).*", r"\g<1>2027-01-02T00:00:00Z", text))
        git(project, "add", "-A")
        git(project, "commit", "-qm", name)
    git(project, "merge", "--no-edit", "one")
    assert len(list((project / ".agentcortex/context/archive/state").glob("*.md"))) == 1


@pytest.mark.parametrize("how", ["edit", "delete", "prev_sha"])
def test_an_entry_another_one_names_cannot_change(project: Path, how: str) -> None:
    start(project)
    ship(project, "a-20270102.md")
    ship(project, "b-20270102.md")
    file = project / ".agentcortex/context/archive/index/a-20270102.json"
    entry = json.loads(file.read_text(encoding="utf-8"))
    if how == "delete":
        file.unlink()
    else:
        entry.update({"branch": "forged"} if how == "edit" else {"prev_sha": "GENESIS"})
        file.write_text(json.dumps(entry), encoding="utf-8")
    done = chain(project)
    assert done.returncode == 1 and "chain broken" in done.stderr


def test_the_newest_published_entry_cannot_go(project: Path) -> None:
    start(project)
    git(project, "branch", "-m", "work")
    ship(project, "a-20270102.md")
    assert "WARN: entry files not compared" in chain(project).stdout, "no main to compare with: said, not silent"
    git(project, "add", "-A")
    git(project, "commit", "-qm", "ship")
    git(project, "update-ref", "refs/remotes/origin/main", "HEAD")
    assert "WARN" not in chain(project).stdout
    shutil.rmtree(project / ".agentcortex/context/archive/index")
    done = chain(project)
    assert done.returncode == 1, "a deleted folder is a deleted entry"


def test_an_entry_with_a_name_in_chinese_cannot_change(project: Path) -> None:
    start(project)
    ship(project, "功能-20270102.md", what="x")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "ship")
    git(project, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(project, "checkout", "-q", "-b", "work")
    write(project, "a.txt", "a")
    git(project, "add", "-A")
    git(project, "commit", "-qm", "work")
    assert chain(project).returncode == 0
    file = project / ".agentcortex/context/archive/index/功能-20270102.json"
    before = file.read_text(encoding="utf-8")
    write(project, file.relative_to(project).as_posix(), before.replace('"x"', '"y"'))
    assert "edited or deleted here" in chain(project).stderr
    file.unlink()
    assert "edited or deleted here" in chain(project).stderr


def test_an_entry_that_is_broken_on_main_can_be_repaired(project: Path) -> None:
    start(project)
    ship(project, "a-20270102.md")
    file = project / ".agentcortex/context/archive/index/a-20270102.json"
    good = file.read_text(encoding="utf-8")
    write(project, file.relative_to(project).as_posix(), "<<<<<<< HEAD\n" + good)
    git(project, "add", "-A")
    git(project, "commit", "-qm", "ship")
    git(project, "checkout", "-q", "-b", "work")
    done = chain(project)
    assert done.returncode == 1 and "parse error" in done.stderr and "Traceback" not in done.stderr
    file.unlink()
    assert chain(project).returncode == 1, "repaired is not deleted"
    write(project, file.relative_to(project).as_posix(), good)
    git(project, "add", "-A")
    git(project, "commit", "-qm", "repair")
    assert chain(project).returncode == 0


@pytest.mark.parametrize("index", ["none", "empty"])
def test_a_lesson_archived_after_the_first_ship_breaks_nothing(tmp_path: Path, index: str) -> None:
    """INDEX.jsonl begins with the first archived lesson; the first ship was there before it."""
    (tmp_path / INDEX).parent.mkdir(parents=True)
    if index == "empty":
        write(tmp_path, INDEX, "")
    ship(tmp_path, "a-20270102.md")
    assert chain(tmp_path).returncode == 0, chain(tmp_path).stderr
    ace.append_chained(tmp_path / INDEX, {"type": "lesson_archive"})
    assert chain(tmp_path).returncode == 0, chain(tmp_path).stderr
    ship(tmp_path, "b-20270103.md")
    assert chain(tmp_path).returncode == 0, chain(tmp_path).stderr


def test_the_first_lesson_of_a_project_can_be_written(project: Path) -> None:
    """Nothing follows the lessons in the new template, nor in an old file after `move`."""
    template = (ROOT / ".agentcortex/templates/current_state.md").read_text(encoding="utf-8")
    old = re.sub(r"(?s)(## Global Lessons[^\n]*\n).*?(## Ship History\n\n### )", r"\1\n(none yet)\n\n\2", OLD_STATE)
    assert "[Category" not in old
    for text in (template, old):
        write(project, STATE, text.replace("\n## Our Own Section\n\n- kept\n", ""))
        assert tool("project_lists.py", "move", root=project).returncode == 0
        for body in ("first", "second"):
            done = tool("append_lesson.py", "--category", "a", "--severity", "LOW", "--trigger", body, "--body", body, root=project)
            assert done.returncode == 0, done.stdout + done.stderr
        state = (project / STATE).read_text(encoding="utf-8")
        assert state.index("## Global Lessons") < state.index("] first") < state.index("] second")
        assert tool("check_lesson_chain.py", root=project).returncode == 0


def test_an_entry_is_not_written_twice_or_over_another(project: Path) -> None:
    start(project)
    ship(project, "a-20270102.md", what="x")
    assert ship(project, "a-20270102.md", what="x")["status"] == "already-recorded"
    for log in ("a-20270102.md", "first-20261101.md", "../out.md", "no-suffix"):
        entry = json.dumps({"log": log, "branch": "other"})
        done = tool("append_chain_entry.py", "append", "--path", INDEX, "--entry", entry, root=project)
        assert done.returncode != 0, log
    assert len(list((project / ".agentcortex/context/archive/index").iterdir())) == 1


def test_a_file_name_that_is_not_its_log_fails(project: Path) -> None:
    start(project)
    ship(project, "a-20270102.md")
    folder = project / ".agentcortex/context/archive/index"
    (folder / "a-20270102.json").rename(folder / "b-20270102.json")
    assert "its 'log' is" in chain(project).stderr


def test_the_checks_do_not_cut_the_history_of_a_clone(project: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    """A clone of one branch has no origin/main. Getting it with `--depth=1` would make the clone shallow."""
    start(project)
    for name in "abc":
        write(project, name, name)
        git(project, "add", "-A")
        git(project, "commit", "-qm", name)
    git(project, "checkout", "-q", "-b", "work")
    (project / "docs/specs/orders.md").unlink()
    git(project, "commit", "-qam", "away")
    clone = tmp_path_factory.mktemp("single") / "clone"
    git(project, "clone", "-q", "--single-branch", "-b", "work", project.resolve().as_uri(), str(clone))
    code, said = check(clone)
    assert code == 1 and "docs/specs/orders.md -- main has it" in said
    assert chain(clone).returncode == 0
    assert git(clone, "rev-list", "--count", "HEAD").strip() == "5"
    for script in ("validate.sh", "validate.ps1"):
        text = (ROOT / ".agentcortex/bin" / script).read_text(encoding="utf-8-sig")
        assert "fetch -q --depth" not in text and "is-shallow-repository" in text


def test_the_whole_old_index_cannot_go(project: Path) -> None:
    start(project)
    git(project, "checkout", "-q", "-b", "work")
    (project / INDEX).unlink()
    done = chain(project)
    assert done.returncode == 1 and "INDEX.jsonl: published on main, and deleted here" in done.stderr


# --- this repository ------------------------------------------------------- #


def test_no_rule_still_asks_for_a_line_in_a_list() -> None:
    """A phase file that writes an index line would bring the lists back."""
    allowed = {".agent/when/state-file-full.md", ".agent/workflows/ship.md"}
    for path in [ROOT / "AGENTS.md", *(ROOT / ".agent").rglob("*.md")]:
        if path.relative_to(ROOT).as_posix() not in allowed:
            assert not re.search(r"(Spec|ADR) Index\b", path.read_text(encoding="utf-8")), path
    template = (ROOT / ".agentcortex/templates/current_state.md").read_text(encoding="utf-8")
    assert project_lists.split_lists(template, ROOT)[1] == "" and project_lists.POINTER in template
