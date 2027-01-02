#!/usr/bin/env python3
"""Write the records of a workflow: Work Log, lock, receipts, archive, ship entry.

Spec: docs/specs/slimmer-flow-part-2.md, Rules 9 to 15. ADR-016.

  work_record.py start --tier <tier> --request "<the user's words>" [--paths <file>...]
      Opens the log of this branch. A log is there and not finished: takes it up again and
      prints where it stands. Another --tier (with --why): reclassifies, and bootstrap begins anew.
  work_record.py step <plan|implement|review|test|handoff> --did "<one line>"
      Records the end of a phase. --verdict "NOT READY" or FAIL for one that did not pass.
      --pause: the work stops here for now, so the lock is released.
  work_record.py ship --what "<what a user gets>"
      Last receipt, archive, entry in archive/index/, lock. Run it before the last commit.

The caller says what was done and what speaks for it; the time, the order, the lock and the
places come from here. It cannot know whether a review was a good one: a receipt is the word of
the caller. It never commits, pushes, or writes outside `.agentcortex/context/`.

Exit codes: 0 recorded; 1 refused, nothing written; 2 another session holds the lock;
3 a file could not be written, the records are as before.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import getpass
import hashlib
import io
import os
import re
import sys
import tempfile
import time
from pathlib import Path
from typing import Iterator

import append_chain_entry as chain
import check_decision_disposition as decisions
import check_gate_progression as order
import record_test_run as runs
import recover_worklog_lock as locks
from check_adr_coverage import adr_globs, covering_adrs
from project_lists import head, split_lists

TIERS = ("quick-win", "hotfix", "feature", "architecture-change")
BIG = ("feature", "architecture-change")
PHASES = ("bootstrap", "plan", "implement", "review", "test", "handoff")
AFTER = {"bootstrap": "plan", "plan": "implement", "implement": "review", "review": "test", "test": "ship"}
SESSION_VARS = ("CLAUDE_CODE_SESSION_ID", "CODEX_SESSION_ID", "CODEX_THREAD_ID", "GEMINI_SESSION_ID")
WORK, ARCHIVE = Path(".agentcortex/context/work"), Path(".agentcortex/context/archive")
STATE = Path(".agentcortex/context/current_state.md")
PLACEHOLDER = "Pending: bootstrap only"
UNDO_RE = re.compile(r"roll(ed|ing)?[ -]?back|revert|undo|回滾|回滚|復原|还原|還原|撤銷|撤销|ロールバック|取り消", re.I)

# A name that is not clearly a test counts as product code: one review too many, never one too few.
NOT_PRODUCT_RE = re.compile(r"^(docs|\.agentcortex)/|(^|/)(tests?|specs?|__tests__|__mocks__|e2e|testdata|__pycache__)/"
                            r"|(^|/)(test[._-][^/]*|conftest\.py)$|[._](test|spec)s?\.(?!json|ya?ml|toml)\w+$|Tests?\.\w+$"
                            r"|\.(md|rst|pyc)$|(^|/)\.gitignore$")
APPROVED = ("frozen", "shipped", "living")
SPEC_LINE_RE = re.compile(r"\s*-\s*(?:Spec|Removes):\s*`?(docs/specs/[^`|]*?\.md)")


class Refused(Exception):
    """A rule is not met. Nothing was written."""


# --- text of a log ---------------------------------------------------------------------------

def line(text: str) -> str:
    """One harmless line: no heading, receipt, fence or comment can begin inside it."""
    text = " ".join(text.split())
    return text.replace("<!--", "<! --").replace("-->", "-- >")


def section(lines: list[str], name: str) -> tuple[int, int] | None:
    """(first line after the heading, end) of `## name`; headings in code fences do not count."""
    fence, start = False, None
    for i, text in enumerate(lines):
        if re.match(r" {0,3}(`{3,}|~{3,})", text):
            fence = not fence
        elif not fence and start is None and text.strip() == f"## {name}":
            start = i + 1
        elif not fence and start is not None and (text.startswith("## ") or text.strip() == "---"):
            return start, i
    return None if start is None else (start, len(lines))


def body(lines: list[str], name: str) -> list[str]:
    """What stands in a section, without the template's `>` hints and placeholders."""
    at = section(lines, name)
    return [] if at is None else [t for t in lines[at[0]:at[1]] if t.strip() and not t.lstrip().startswith(">")
                                  and t.strip() != "none" and PLACEHOLDER not in t]


def add(lines: list[str], name: str, new: list[str]) -> None:
    """Append lines to a section; creates it at the end, replaces a lone `none`."""
    if not new:
        return
    at = section(lines, name)
    if at is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ["", f"## {name}", *new, ""]
        return
    kept = lines[at[0]:at[1]]
    said = [t.strip() for t in kept if t.strip() and not t.lstrip().startswith(">")]
    if all(t == "none" or t.startswith(f"- {PLACEHOLDER}") for t in said):  # nothing but the template's own words
        kept = [t for t in kept if t.strip() not in said]
    while kept and not kept[-1].strip():
        kept.pop()
    lines[at[0]:at[1]] = [*kept, *([""] if kept and kept[-1].lstrip().startswith(">") else []), *new, ""]


def field(lines: list[str], name: str) -> str:
    for text in lines:
        m = re.match(rf"^(?:-\s+|\|\s*)(?:\*\*)?{re.escape(name)}(?:\*\*)?\s*[:|]\s*`?([^`|]*)", text, re.I)
        if m:
            return m.group(1).strip()
    return ""


def set_field(lines: list[str], name: str, value: str) -> None:
    for i, text in enumerate(lines):
        m = re.match(rf"^(-\s+(?:\*\*)?{re.escape(name)}(?:\*\*)?\s*:\s*|\|\s*(?:\*\*)?{re.escape(name)}(?:\*\*)?\s*\|\s*)", text, re.I)
        if m:
            lines[i] = m.group(1) + f"`{value}`" + (" |" if text.startswith("|") else "")
            return
    at = section(lines, "Header")
    lines.insert(at[0] if at else 1, f"- {name}: `{value}`")


def receipt(phase: str, verdict: str, tier: str, now: str) -> str:
    edge = " | Transition: REVIEWED→IMPLEMENTING" if phase == "review" and verdict == "NOT READY" else ""
    return f"- Gate: {phase} | Verdict: {verdict} | Classification: {tier}{edge} | Timestamp: {now}"


def passed(lines: list[str]) -> list[str]:
    """Phases in the order of their receipts; one that did not pass has a `!`."""
    out = []
    for _, text in order.gate_evidence(lines)[0]:
        m = order.RECEIPT_RE.match(text)
        v = order.VERDICT_RE.search(text)
        if m:
            out.append(m.group(1).lower() + ("" if v and v.group(1).strip().strip("`").upper() == "PASS" else "!"))
    return out


# --- where things are ------------------------------------------------------------------------

class Place:
    def __init__(self, args: argparse.Namespace) -> None:
        self.root = Path(args.root).resolve()
        top = runs._git(self.root, "rev-parse", "--show-toplevel") if runs.shutil.which("git") else None
        inside = [self.root, *self.root.parents]
        if top is not None and top.returncode == 0:
            repo = Path(top.stdout.strip()).resolve()
            inside = [p for p in inside if p == repo or repo in p.parents]
        else:
            repo = self.root
            inside = [p for p in inside if p != Path.home()]  # ~/.agentcortex holds the user's own settings
        # A project in a sub-directory of its repository has its records there.
        self.root = next((p for p in inside if (p / ".agentcortex").is_dir()), repo)
        found = runs._git(self.root, "symbolic-ref", "-q", "--short", "HEAD") if top is not None else None
        self.branch = args.branch or (found.stdout.strip() if found is not None and found.returncode == 0 else "")
        if not self.branch:
            raise Refused("no branch: detached HEAD or no git repository. Name it with --branch")
        self.key = runs.worklog_key(self.branch)
        sha = runs._git(self.root, "rev-parse", "HEAD") if top is not None else None
        self.head = sha.stdout.strip() if sha is not None and sha.returncode == 0 else "none"
        name = runs._git(self.root, "config", "user.name").stdout.strip() if top is not None else ""
        self.owner = args.owner or name or getpass.getuser()
        self.session = args.session or next((os.environ[v] for v in SESSION_VARS if os.environ.get(v)), "unnamed")
        self.now = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.day = self.now[:10]

    def log(self) -> Path | None:
        """The log of this branch, also under a name an older version or a second person gave it."""
        folder = self.root / WORK
        if not folder.is_dir():
            return None
        mine = [p for p in sorted(folder.glob("*.md")) if runs.is_log_of(p, self.branch)]
        if len(mine) > 1:
            own = [p for p in mine if field(read(p), "Owner") == self.owner]
            if len(own) != 1:
                raise Refused("several logs belong to this branch: " + ", ".join(p.name for p in mine))
            mine = own
        return mine[0] if mine else None

    def archived(self) -> list[Path]:
        folder = self.root / ARCHIVE
        rx = re.compile(rf"(?:.+-)?(?:{'|'.join(map(re.escape, runs.log_names(self.branch)))})(?:--\d+)?-\d{{8}}\.md", re.I)
        mine = [p for p in sorted(folder.glob("*.md")) if rx.fullmatch(p.name)
                and runs._header_branch(p) == self.branch] if folder.is_dir() else []
        return sorted(mine, key=lambda p: (p.stem[-8:], int((re.search(r"--(\d+)-\d{8}$", p.stem) or (0, 1))[1])))  # the newest last

    def interrupted(self) -> Path | None:
        """A log that `ship` archived before it was killed: no entry yet, and its lock or its date shows that it was now."""
        held_by = [locks._read_payload(self.root / WORK / f"{n}.lock.json")[0] or {} for n in runs.log_names(self.branch)]
        shipping = any(h.get("phase") == "ship" for h in held_by)
        left = [p for p in self.archived() if shipping or p.stem.endswith(self.day.replace("-", ""))]
        known = {e.get("log") for _, e in chain.all_entries(self.root / ARCHIVE / "INDEX.jsonl")} if left else set()
        left = [p for p in left[-1:] if p.name not in known and "ship" in passed(read(p))]
        return left[0] if left else None

    def take_lock(self, log: Path, phase: str, takeover: bool) -> locks.LockDecision:
        lock = log.with_suffix(".lock.json")
        if takeover and not log.exists():  # a start that was killed before it wrote the log
            lock.unlink(missing_ok=True)
        minutes = setting(self.root, "worklog_lock", "stale_timeout_minutes", "60")
        found = locks.ensure_lock(lock, owner=self.owner, session=self.session, branch=self.branch, phase=phase,
                                  worklog=log if log.exists() else None, takeover=takeover and log.exists(),
                                  stale_timeout_minutes=int(minutes) if minutes.isdigit() and int(minutes) else 60)
        if found.exit_code == 2 and setting(self.root, "worklog_lock", "mode", "blocking") == "advisory":
            print(f"note: session {(found.holder or {}).get('session', '?')} works on this log too (the lock is advisory in config.yaml)")
            return locks.LockDecision("advisory", found.reason, holder=found.holder)
        return found

    def free_lock(self, log: Path) -> None:
        if locks.release_lock(log.with_suffix(".lock.json"), owner=self.owner, session=self.session).exit_code:
            print("note: the lock could not be released; it runs out by itself")


def setting(root: Path, block: str, key: str, default: str) -> str:
    """One value of a block in .agent/config.yaml."""
    config = root / ".agent" / "config.yaml"
    text = config.read_text(encoding="utf-8", errors="replace") if config.is_file() else ""
    m = re.search(rf"^{block}:[ \t]*\r?\n((?:[ \t]+.*\r?\n|[ \t]*#.*\r?\n|[ \t]*\r?\n)*)", text + "\n", re.M)
    m = re.search(rf"^[ \t]+{key}:[ \t]*([\w-]+)", m.group(1), re.M) if m else None
    return m.group(1) if m else default


def read(path: Path) -> list[str]:
    return path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n").split("\n")


def write(path: Path, lines: list[str]) -> None:
    """All or nothing, with the line ends the file had."""
    newline = "\r\n" if path.exists() and b"\r\n" in path.read_bytes() else "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        tmp.write_bytes(("\n".join(lines).rstrip("\n") + "\n").replace("\n", newline).encode("utf-8"))
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def held(decision: locks.LockDecision, log: Path) -> int:
    if decision.exit_code == 0:
        return 0
    who = decision.holder or {}
    if decision.exit_code == 2:
        print(f"LOCKED: {log.name} belongs to {who.get('owner', '?')}, session {who.get('session', '?')}, since "
              f"{who.get('updated_at', '?')} ({who.get('stale_timeout_minutes', 60)} minutes). Write nothing to this log. Ask the "
              "user: wait, take it over (--takeover, only with their OK), or work on another branch.")
    else:
        print(f"ERROR: the lock could not be written: {decision.reason}")
    return decision.exit_code


def spec_problem(root: Path, spec: str, removed: list[str]) -> str | None:
    path = root / spec
    if not path.is_file():
        return f"the spec {spec} is not there"
    status = head(path).get("status", "").strip().lower()
    if status == "cancelled":  # taking a topic out is a change like any other
        return None if spec in removed else (f"the spec {spec} is `cancelled`. This task takes that topic out: say --removes {spec}. "
                                             "Else name the spec that holds now")
    if status not in APPROVED:
        return f"the spec {spec} is `{status or 'without a status'}`: show it to the user and wait for the OK, then `status: frozen`"
    return None


def spec_list(lines: list[str]) -> list[str]:
    out = []
    for text in body(lines, "External References"):
        named = SPEC_LINE_RE.match(text)
        out += [named.group(1)] if named else re.findall(r"docs/specs/[\w./-]+\.md", text)
    return [s for s in dict.fromkeys(out) if "/_" not in s]


def removes(args: argparse.Namespace, lines: list[str]) -> list[str]:
    return (args.removes or []) + [m.group(1) for t in body(lines, "External References") if "- Removes:" in t and (m := SPEC_LINE_RE.match(t))]


def spec_path(root: Path, text: str) -> str:
    """The name of a spec as the log holds it. A wrong one is refused here, not at the ship."""
    full = Path(os.path.normpath(root / text.strip().replace("\\", "/")))
    if root not in full.parents:  # an absolute path through a link
        full = full.parent.resolve() / full.name
    name = full.relative_to(root).as_posix() if root in full.parents else text
    if not full.is_file():
        raise Refused(f"the spec {name} is not there")
    if not re.fullmatch(r"docs/specs/[^`|]+\.md", name):
        raise Refused(f"{name} is no spec: a spec is docs/specs/<topic>.md")
    return name


def own_specs(lines: list[str]) -> list[str]:
    """The specs this task builds; one that was only read for a value does not hold it up."""
    named = [m.group(1) for t in body(lines, "External References") if (m := SPEC_LINE_RE.match(t))]
    return list(dict.fromkeys(named)) or spec_list(lines)


def order_problems(name: str, before: list[str], after: list[str]) -> list[str]:
    """What the new receipt breaks. What an old log broke before does not stop its work."""
    old = order.check_log(name, "\n".join(before), True)
    new = order.check_log(name, "\n".join(after), True)
    return [t.removeprefix("WARN: ") for t in new[0] + new[1] if t not in old[0] + old[1]]


def not_seen_yet(done: list[str], tier: str, phase: str) -> list[str]:
    """What `test` or `ship` still waits for, whatever else an old log did wrong before."""
    steps = [p for p in done if p.rstrip("!") in order.STEPS]
    steps = steps[max((i for i, p in enumerate(steps) if p == "bootstrap"), default=0):]
    last = lambda name: max((i for i, p in enumerate(steps) if p == name), default=-1)  # noqa: E731
    small, lacks = tier in ("quick-win", "tiny-fix"), []
    if phase in ("test", "ship"):
        if last("review!") > last("review"):
            lacks.append("the last review was NOT READY: implement, then review again")
        elif not small and last("review") < max(last("implement"), 0):
            lacks.append("no review PASS after the last implement")
    if phase == "ship":
        lacks += [f"no {name} PASS" for name in ("plan", "implement") if last(name) < 0]
        if last("test!") > max(last("test"), last("implement")):
            lacks.append("the last test was a FAIL")
        elif not small and last("test") < max(last("implement"), 0):
            lacks.append("no test PASS after the last implement")
    return lacks


def next_step(lines: list[str]) -> str:
    done, tier = passed(lines), order.classification(lines)
    steps = [p for p in done if p.rstrip("!") in order.STEPS + ("ship",)]
    last = steps[-1] if steps else ""
    if not last:
        return "bootstrap: `start` once more, with --tier"
    if last.endswith("!"):
        return {"review!": "implement, then review again",
                "test!": "test again; product code has to change for it: implement, review, test"}.get(last, last[:-1])
    if last == "implement" and tier == "quick-win":
        if [p for p in steps if p.startswith("review")][-1:] == ["review!"]:
            return "review again: the last one was NOT READY"
        return "done; /ship only when the user asks (review and test are optional)"
    if last == "test":
        return "done; /ship only when the user asks"
    return AFTER.get(last, "nothing: this log is finished")


def unseen(root: Path, lines: list[str]) -> list[str]:
    """Product code that is not as it was at the last review; tests and documents may change after it."""
    then, now = field(lines, "Reviewed Tree"), runs.fingerprint(root)
    if not re.fullmatch(r"[0-9a-f]{40,64}", then) or not now:
        return []

    def names(old: str, new: str) -> set[str] | None:
        done = runs._git(root, "-c", "core.quotepath=off", "diff", "--name-only", "--no-renames", "--relative", old, new, "--")
        return set(done.stdout.splitlines()) if done.returncode == 0 else None

    mine = {n for n in names(then, now) or () if not NOT_PRODUCT_RE.search(n)}
    here = runs._git(root, "symbolic-ref", "-q", "--short", "HEAD").stdout.strip()
    base = field(lines, "Diff Base SHA")
    for main_line in ("origin/HEAD", "origin/main", "origin/master", "main", "master"):
        if mine and main_line != here and re.fullmatch(r"[0-9a-f]{40,64}", base):
            split = runs._git(root, "merge-base", base, main_line).stdout.strip()
            own, other = names(split, then) if split else None, names(main_line, now)
            if own is not None and other is not None:  # at the review not changed by us, now as it is in the main branch
                mine &= own | other
    return sorted(mine)


def size_note(root: Path, lines: list[str]) -> None:
    limit = {k: int(v) if (v := setting(root, "worklog", k, d)).isdigit() else int(d) for k, d in (("max_lines", "300"), ("max_kb", "12"))}
    if len(lines) > limit["max_lines"] or len("\n".join(lines).encode()) > limit["max_kb"] * 1024:
        print("note: the log is long; shorten it by .agent/when/log-too-long.md before the next phase")


# --- commands --------------------------------------------------------------------------------

def given(args: argparse.Namespace, lines: list[str]) -> None:
    """The optional facts of `start`, `step` and `ship`, each in its section."""
    for name, heading in (("risk", "Known Risk"), ("evidence", "Evidence"), ("note", "Drift Log"), ("ref", "External References"),
                          ("security", "Security Findings"), ("red_team", "Red Team Findings"), ("feedback", "Review Feedback")):
        add(lines, heading, [f"- {line(t)}" for t in getattr(args, name, None) or []])
    if getattr(args, "rollback", None):
        add(lines, "Known Risk", [f"- Rollback: {line(args.rollback)}"])
    have = [m.group(1) for t in body(lines, "External References") if (m := SPEC_LINE_RE.match(t))]
    add(lines, "External References", [f"- Spec: {s}" for s in args.spec or [] if s not in have])
    add(lines, "External References", [f"- Removes: {s}" for s in args.removes or [] if f"- Removes: {s}" not in lines])


def coverage(place: Place, paths: list[str]) -> tuple[list[str], str]:
    """Which ADRs cover the files: (names, text for the log)."""
    known = adr_globs(place.root / "docs" / "adr")
    names = sorted(covering_adrs(known, [Path(p).as_posix() for p in paths]))
    return names, "covered — " + ", ".join(names) if names else "not covered" if known else "no ADR found"


def cmd_start(args: argparse.Namespace, place: Place) -> int:
    log = place.log()
    if log is not None:
        return resume(args, place, log)
    if not args.tier or not args.request:
        raise Refused("there is no log for this branch yet: --tier and --request (the user's own words) are needed")
    try:
        stopped = place.interrupted()
    except (OSError, ValueError) as exc:
        stopped = None
        print(f"note: the archive could not be read ({exc}); `validate` says more")
    if stopped:
        raise Refused(f"the ship of {stopped.name} was interrupted: run `ship` once more, it finishes the records")
    log = place.root / WORK / f"{place.key}.md"
    if log.exists():  # another branch has the same key
        log = log.with_name(f"{runs.unique_key(place.branch)}.md")
    state = place.root / STATE
    sequence = re.search(r"\*\*Update Sequence\*\*:\s*(\d+)", state.read_text(encoding="utf-8", errors="replace")) if state.is_file() else None
    full = args.tier != "quick-win"
    lines = [f"# Work Log: {place.branch}", "", "## Header", f"- Branch: `{place.branch}`", f"- Classification: `{args.tier}`",
             f"- Classified by: `{line(args.agent)}`", "- Frozen: `true`", f"- Created Date: `{place.day}`", f"- Owner: `{place.owner}`",
             f"- Guardrails Mode: `{'Full' if full else 'Quick'}`", "- Current Phase: `bootstrap`", "- Diff Base SHA: `none`",
             f"- Checkpoint SHA: `{place.head}`", f"- Recommended Skills: `{line(args.skills or 'none')}`",
             f"- Primary Domain Snapshot: `{line(args.domain or 'none')}`", f"- SSoT Sequence: `{sequence.group(1) if sequence else 'none'}`",
             "", "## Session Info", f"- Agent: `{line(args.agent)}`", f"- Session: `{place.now}` `{place.session}`",
             f"- Guardrails loaded: {'all' if full else 'skipped (quick-win)'}", "", "## Task Description",
             f"- User request (verbatim): \"{line(args.request)}\"", *([f"- {line(args.task)}"] if args.task else []), "", "## Phase Summary",
             f"- bootstrap: {line(args.why or 'classified as ' + args.tier)} ⚡ ACX", "", "## Gate Evidence",
             receipt("bootstrap", "PASS", args.tier, place.now), "", "## Drift Log", "", "## Evidence", f"- {PLACEHOLDER}; no implementation evidence yet.", ""]
    names, said = coverage(place, args.paths) if args.paths else ([], "no target files named yet")
    add(lines, "Drift Log", [f"- ADR coverage check: {said}"])
    add(lines, "External References", [f"- ADR: docs/adr/{n}" if n.endswith(".md") else f"- ADR: {n}" for n in names])
    old = place.archived()
    if old:
        add(lines, "Drift Log", [f"- Earlier log of this branch: {old[-1].name}"])
    given(args, lines)
    code = held(place.take_lock(log, "bootstrap", args.takeover), log)
    if code:
        return code
    write(log, lines)
    print(f"opened: {log.relative_to(place.root).as_posix()} | {args.tier} | ADR: {said}")
    if old:
        print(f"note: earlier work on this branch: {old[-1].relative_to(place.root).as_posix()}")
    print("next:", next_step(lines))
    if args.pause:
        place.free_lock(log)
    return 0


def resume(args: argparse.Namespace, place: Place, log: Path) -> int:
    lines = read(log)
    tier = order.classification(lines)
    if "ship" in passed(lines):
        raise Refused(f"{log.name} was shipped and not archived: run `ship` again, it finishes the move")
    change = bool(args.tier and tier and args.tier != tier)
    first = bool(args.tier) and not [p for p in passed(lines) if p.rstrip("!") in order.STEPS]  # an old log without receipts
    if change and not args.why:
        raise Refused(f"this log is `{tier}`. To make it `{args.tier}` say --why; something else for the user belongs on a branch of its own")
    phase = "bootstrap" if change else field(lines, "Current Phase") or "bootstrap"
    code = held(place.take_lock(log, phase, args.takeover), log)
    if code:
        return code
    lines = read(log)
    add(lines, "Session Info", [f"- Session: `{place.now}` `{place.session}` (resumed by {line(args.agent)})"])
    if change:
        add(lines, "Drift Log", [f"- Reclassified: {tier} -> {args.tier} — {line(args.why)}"])
    if args.tier and (change or not tier):
        set_field(lines, "Classification", args.tier)
    if change or first:
        set_field(lines, "Guardrails Mode", "Full" if args.tier != "quick-win" else "Quick")
        add(lines, "Gate Evidence", [receipt("bootstrap", "PASS", args.tier, place.now)])
        set_field(lines, "Current Phase", "bootstrap")
    if args.request and (change or first):
        add(lines, "Task Description", [f"- User request (verbatim): \"{line(args.request)}\""])
    elif args.request and line(args.request) not in "\n".join(lines):
        print("note: your --request was not written: this log is about the request below. Something else: on a branch of its own")
    for name, value in (("Recommended Skills", args.skills), ("Primary Domain Snapshot", args.domain)):
        if value:
            set_field(lines, name, line(value))
    if args.paths:
        names, said = coverage(place, args.paths)
        add(lines, "Drift Log", [f"- ADR coverage check: {said}"])
        have = " ".join(body(lines, "External References"))
        add(lines, "External References", [f"- ADR: docs/adr/{n}" if n.endswith(".md") else f"- ADR: {n}" for n in names if n not in have])
        print(f"ADR: {said}")
    given(args, lines)
    write(log, lines)
    print(f"{'reclassified' if change else 'resumed'}: {log.relative_to(place.root).as_posix()} | {args.tier or tier} | done: "
          + (", ".join(passed(lines)) or "nothing"))
    print("request:", next((t.strip("- ") for t in body(lines, "Task Description")), "not recorded"))
    for name in ("Resume", "Decisions", "Review Feedback", "Known Risk"):
        if body(lines, name):
            print(f"read in the log: ## {name}")
    if not section(lines, "Gate Evidence"):
        print("note: a log of an old form, without receipts")
    print("next:", next_step(lines))
    size_note(place.root, lines)
    if args.pause:
        place.free_lock(log)
    return 0


def cmd_step(args: argparse.Namespace, place: Place) -> int:
    log = place.log()
    if log is None:
        raise Refused("there is no log for this branch: `start` opens one")
    lines = read(log)
    tier, done = order.classification(lines), passed(lines)
    verdict = args.verdict.upper().replace("_", " ")
    ok = verdict == "PASS"
    if "ship" in done:
        raise Refused(f"{log.name} is finished; run `ship` again to archive it")
    steps = [p for p in done if p.rstrip("!") in order.STEPS]
    again = ok and steps and steps[-1] == args.phase  # more work in the phase that is open: one receipt is enough
    lacks = []
    if ok and args.phase in ("plan", "implement") and args.confidence is None:
        lacks.append("--confidence <0-100>")
    if args.confidence is not None and args.confidence < 80 and ok:
        lacks.append(f"confidence is {args.confidence}%: below 80 you stop and ask the user")
    if args.phase == "implement" and ok and not (args.evidence or body(lines, "Evidence")):
        lacks.append("--evidence: what you ran and what came out")
    if args.phase == "review" and ok and tier != "quick-win" and not (args.security or body(lines, "Security Findings") and "review" not in done):
        lacks.append("--security: the findings, or \"none\" and what you checked")
    if args.phase == "review" and not ok and not args.feedback:
        lacks.append("--feedback: what blocks, one finding each")
    if args.phase == "plan" and ok and tier in BIG:
        specs = (args.spec or []) + (args.removes or []) or own_specs(lines)
        lacks += [p for s in specs if (p := spec_problem(place.root, s, removes(args, lines)))] or ([] if specs else ["--spec docs/specs/<topic>.md, approved by the user"])
        if not (args.rollback or any(UNDO_RE.search(t) for t in body(lines, "Known Risk"))):
            lacks.append("--rollback: how to undo it")
    if args.phase == "test" and ok:
        fails, warns = runs.check_log(log, runs.fingerprint(place.root), shipping=True)
        lacks += fails
        if not any(runs.RUN_RE.match(t) for t in lines) and tier != "quick-win":
            print("note: no test run is recorded (record_test_run.py run); say in --evidence what was run instead")
            if not args.evidence:
                lacks.append("--evidence, or a recorded test run")
        code = unseen(place.root, lines)
        if code:
            lacks.append("product code changed after the review: " + ", ".join(code[:5]) + "; implement, then review again")
    if args.phase == "handoff" and not body(lines, "Resume"):
        lacks.append("`## Resume` in the log, by handoff.md")
    new = list(lines)
    if not again:
        add(new, "Gate Evidence", [receipt(args.phase, verdict, tier or "unknown", place.now)])
        lacks += order_problems(log.name, lines, new) + (not_seen_yet(done, tier, args.phase) if ok else [])
    if lacks:
        raise Refused("; ".join(lacks) + f" | done so far: {', '.join(done) or 'nothing'} | next: {next_step(lines)}")
    now_in = args.phase if ok else "implement" if args.phase == "review" else args.phase
    shown = field(lines, "Current Phase") if args.phase == "handoff" else now_in
    code = held(place.take_lock(log, shown, args.takeover), log)
    if code:
        return code
    new = read(log)  # the lock may have added a line
    if not again:
        add(new, "Gate Evidence", [receipt(args.phase, verdict, tier or "unknown", place.now)])
    sure = f" | Confidence: {args.confidence}%" if args.confidence is not None else ""
    add(new, "Phase Summary", [f"- {args.phase}{'' if ok else ' (' + verdict + ')'}: {line(args.did)}{sure}"
                               + ("" if any("⚡ ACX" in t for t in body(new, "Phase Summary")) else " ⚡ ACX")])
    given(args, new)
    set_field(new, "Current Phase", shown)
    set_field(new, "Checkpoint SHA", place.head)
    if args.phase in ("plan", "implement") and field(new, "Diff Base SHA") in ("", "none"):
        set_field(new, "Diff Base SHA", place.head)
    if args.phase == "review" and ok:
        set_field(new, "Reviewed Tree", runs.fingerprint(place.root) or "none")
    if args.phase == "test" and tier in BIG and not body(new, "Test Gate Results"):
        add(new, "Test Gate Results", [f"- not recorded by a tool: {line(t)}" for t in args.evidence or ["see ## Evidence"]])
    write(log, new)
    if args.pause or args.phase == "handoff" or next_step(new).startswith("done"):  # /ship may come from a new conversation
        place.free_lock(log)
    print(f"recorded: {args.phase} {verdict}{' (the receipt from before stands)' if again else ''} | next: {next_step(new)}")
    size_note(place.root, new)
    return 0


def changed_files(place: Place, base: str) -> list[str]:
    """What this task changed, without the records; whole folders when there are many."""
    names: set[str] = set()
    if not runs.shutil.which("git"):
        return []
    if re.fullmatch(r"[0-9a-fA-F]{7,64}", base or ""):
        names.update(runs._git(place.root, "-c", "core.quotepath=off", "diff", "--name-only", "--relative", base).stdout.splitlines())
    else:  # the task began before the first commit
        names.update(runs._git(place.root, "-c", "core.quotepath=off", "ls-files").stdout.splitlines())
    names.update(runs._git(place.root, "-c", "core.quotepath=off", "ls-files", "-o", "--exclude-standard").stdout.splitlines())
    names = {n for n in names if not n.startswith(".agentcortex/context/")}
    return sorted(names) if len(names) <= 30 else sorted({(n.rsplit("/", 1)[0] + "/") if "/" in n else n for n in names})


NO_DECISION_RE = re.compile(r"(?:[-*+]\s+)?(?:none|n/a|no decisions?|無|没有|沒有|なし)(?: yet| made| so far)?\s*[.。]?(?:\s*[(（].*[)）])?", re.I)


def loose_decisions(text: list[str]) -> list[str]:
    """Decisions in a list or under a title of their own, without the `### D-` form: each with the lines that belong to it."""
    found: list[str] = []
    fenced = titled = False  # titled: under `### D-`, which parse_decision_entries reads
    before = ""
    for t in text:
        if t.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced or NO_DECISION_RE.fullmatch(t.strip()):
            pass
        elif t.startswith("### "):
            titled = t.startswith("### D-")
            if not titled:
                found.append(t)
        elif titled or not t.strip():
            pass
        elif re.match(r"(?:[-*+]|\d+[.)])\s+\S", t) and not (found and found[-1].startswith("### ")):
            found.append(t)
        elif found and (t[:1] in " \t" or before.strip() or found[-1].startswith("### ")):
            found[-1] += "\n" + t
        before = t
    return found


def finish(args: argparse.Namespace, place: Place, target: Path, lines: list[str], log: Path) -> Path:
    """The entry of an archived log. Running it twice writes it once."""
    index = place.root / ARCHIVE / "INDEX.jsonl"
    there = chain.entry_file(index, target.name)
    if there.exists():
        return there
    base = field(lines, "Diff Base SHA")
    entry = {"log": target.name, "branch": place.branch, "classification": order.classification(lines), "what": line(args.what),
             "ref": line(args.ref_to or ""), "modules": [line(m) for m in args.changed or changed_files(place, base)],
             "specs": [s for s in spec_list(lines)], "patterns": [line(t) for t in args.tag or []],
             "decisions": [line(d) for d in args.decision or []], "shipped": place.day}
    return chain.record_ship(index, entry)[1]


def cmd_ship(args: argparse.Namespace, place: Place) -> int:
    log = place.log()
    index = place.root / ARCHIVE / "INDEX.jsonl"
    if log is None:  # interrupted after the move? then the entry is what is missing
        target = place.interrupted()
        if target is None:
            raise Refused("there is no log for this branch" + ("; its last one is archived and recorded, or was written by hand" if place.archived() else ""))
        file = finish(args, place, target, read(target), target)
        for name in runs.log_names(place.branch):
            place.free_lock(place.root / WORK / f"{name}.md")
        return say_shipped(place, target, file, read(target))
    lines = read(log)
    tier = order.classification(lines)
    new = list(lines)
    given(args, new)
    if "ship" not in passed(lines):
        lacks = []
        add(new, "Gate Evidence", [receipt("ship", "PASS", tier or "unknown", place.now)])
        lacks += order_problems(log.name, lines, new) + not_seen_yet(passed(lines), tier, "ship")
        if not body(new, "Evidence"):
            lacks.append("`## Evidence` is empty")
        fails, warns = runs.check_log(log, runs.fingerprint(place.root), shipping=True)
        lacks += fails
        if tier in BIG:
            specs = own_specs(new)
            lacks += [p for s in specs if (p := spec_problem(place.root, s, removes(args, new)))] or ([] if specs else ["--spec: no spec is named"])
            if not any(UNDO_RE.search(t) for t in body(new, "Known Risk")):
                lacks.append("--rollback: how to undo it")
        code = unseen(place.root, lines)
        if code:
            lacks.append("product code changed after the review: " + ", ".join(code[:5]) + "; implement, review and test again")
        at = section(new, "Decisions")
        if at:
            open_ones = [e.splitlines()[0] for e in decisions.parse_decision_entries(["## Decisions", *new[at[0]:at[1]]])
                         + loose_decisions(new[at[0]:at[1]]) if not decisions.entry_is_disposed(e)]
            if open_ones:
                lacks.append("no marker by .agent/when/decisions.md: " + ", ".join(open_ones))
        if lacks:
            raise Refused("; ".join(lacks) + f" | done so far: {', '.join(passed(lines)) or 'nothing'} | next: {next_step(lines)}")
        for text in warns:
            print("note:", text)
    code = held(place.take_lock(log, "ship", args.takeover), log)
    if code:
        return code
    before = log.read_bytes()
    target, n = place.root / ARCHIVE / f"{log.stem}-{place.day.replace('-', '')}.md", 1
    while target.exists() or chain.entry_file(index, target.name).exists():
        n += 1
        target = target.with_name(f"{log.stem}--{n}-{place.day.replace('-', '')}.md")
    try:
        if "ship" not in passed(lines):
            new = read(log)
            given(args, new)
            add(new, "Phase Summary", [f"- ship: {line(args.what)} | {target.relative_to(place.root).as_posix()}"
                                       + (f" | Confidence: {args.confidence}%" if args.confidence is not None else "")])
            set_field(new, "Current Phase", "ship")
            set_field(new, "Checkpoint SHA", place.head)
            add(new, "Gate Evidence", [receipt("ship", "PASS", tier or "unknown", place.now)])
            write(log, new)
        target.parent.mkdir(parents=True, exist_ok=True)
        os.rename(log, target)
        file = finish(args, place, target, read(target), log)
    except (OSError, ValueError) as exc:
        if target.exists() and not log.exists():
            os.rename(target, log)
        log.write_bytes(before)
        print(f"ERROR: {exc}. The records are as they were; run it again.")
        return 3
    place.free_lock(log)
    return say_shipped(place, target, file, read(target))


def say_shipped(place: Place, target: Path, file: Path, lines: list[str]) -> int:
    print(f"shipped: {target.relative_to(place.root).as_posix()} | entry: {file.relative_to(place.root).as_posix()}")
    print("commit both with this task's files")
    for spec in own_specs(lines):
        path = place.root / spec
        if path.is_file() and head(path).get("status") not in ("shipped", "living", "cancelled"):
            print(f"note: {spec} is `{head(path).get('status')}`; fully built, it becomes `status: shipped`")
    state = place.root / STATE
    if state.is_file() and split_lists(state.read_bytes().decode("utf-8", errors="replace"), place.root)[1].strip():
        print("note: current_state.md still holds lists: .agent/when/state-file-full.md")
    return 0


@contextlib.contextmanager
def one_at_a_time(place: Place) -> Iterator[None]:
    """Two calls of one session in the same second: the lock lets both in, so each waits for the other here."""
    name = hashlib.sha256(f"{place.root}|{place.branch}".encode("utf-8")).hexdigest()[:16]
    busy = Path(tempfile.gettempdir()) / f"acx-record-{name}"
    for _ in range(200):
        try:
            os.close(os.open(busy, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            with contextlib.suppress(OSError):
                if time.time() - busy.stat().st_mtime > 15:  # left behind by a killed call
                    busy.unlink()
            time.sleep(0.05)
        except OSError:  # no temporary folder to write in, or Windows is deleting the file just now
            time.sleep(0.01)
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            busy.unlink()


def parse(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    every = argparse.ArgumentParser(add_help=False)
    for name, text in (("--root", "the project"), ("--branch", "instead of the one git names"), ("--owner", "instead of git's user.name"),
                       ("--session", "id of this conversation, if the tool gives none"), ("--agent", "name of the AI")):
        every.add_argument(name, default={"--root": ".", "--agent": os.environ.get("AI_AGENT", "AI")}.get(name), help=text)
    every.add_argument("--takeover", action="store_true", help="only after the user said so")
    for name, text in (("--spec", "docs/specs/<topic>.md"), ("--removes", "the `cancelled` spec of a topic this task takes out"),
                       ("--risk", "risk: what prevents it"), ("--evidence", "what was run and what came out"),
                       ("--ref", "document, ADR, official page: why"), ("--note", "deviation from the plan, for the Drift Log"),
                       ("--security", "finding of the security check, or none"), ("--red-team", "finding of the red team scan"),
                       ("--feedback", "what the review found")):
        every.add_argument(name, action="append", help=text + " (repeatable)")
    every.add_argument("--rollback", help="how to undo it in production")
    every.add_argument("--confidence", type=int, help="0 to 100")
    s = sub.add_parser("start", parents=[every], help="open the log of this branch, or take it up again")
    s.add_argument("--tier", choices=TIERS)
    s.add_argument("--request", help="the user's own words, with every constraint")
    s.add_argument("--task", help="what is done and why, one line")
    s.add_argument("--why", help="why this class")
    s.add_argument("--skills", help="skill (reason), ...")
    s.add_argument("--domain", help="primary domain of the spec")
    s.add_argument("--paths", nargs="+", help="files the task will change; says which ADRs cover them")
    s.add_argument("--pause", action="store_true", help="the turn ends with a question to the user: hold no lock meanwhile")
    p = sub.add_parser("step", parents=[every], help="record the end of a phase")
    p.add_argument("phase", choices=PHASES[1:])
    p.add_argument("--did", required=True, help="what changed and what was decided, one line")
    p.add_argument("--verdict", default="PASS", type=str.upper, choices=("PASS", "NOT READY", "NOT_READY", "FAIL"))
    p.add_argument("--pause", action="store_true", help="the work stops here for now: release the lock")
    e = sub.add_parser("ship", parents=[every], help="last receipt, archive, entry, lock")
    e.add_argument("--what", required=True, help="what a user gets, one or two lines")
    e.add_argument("--ref-to", help="pull request or issue")
    e.add_argument("--changed", nargs="+", help="files or modules (default: from git)")
    e.add_argument("--tag", nargs="+")
    e.add_argument("--decision", action="append", help="one line each (repeatable)")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse(argv)
    try:
        for name, value in vars(args).items():
            if any(isinstance(v, str) and not v.strip() for v in (value if isinstance(value, list) else [value])):
                raise Refused(f"--{name.replace('_', '-')} is empty")
        if args.confidence is not None and not 0 <= args.confidence <= 100:
            raise Refused("--confidence is a number from 0 to 100")
        place = Place(args)
        for name in ("spec", "removes"):
            setattr(args, name, list(dict.fromkeys(spec_path(place.root, s) for s in getattr(args, name) or [])))
        with one_at_a_time(place):
            return {"start": cmd_start, "step": cmd_step, "ship": cmd_ship}[args.cmd](args, place)
    except Refused as why:
        print(f"REFUSED, nothing written: {why}")
        return 1
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 3


def cli() -> int:
    """Everything is written before the first word is said: a reader that stops early (`| head -1`) stops no record."""
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            return main()
    finally:
        if sys.stdout is not None:  # None: started with a closed output
            try:
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
                print(said.getvalue(), end="", flush=True)
            except OSError:  # nobody reads on, or the disk is full: the exit code says what happened
                os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


if __name__ == "__main__":
    sys.exit(cli())
