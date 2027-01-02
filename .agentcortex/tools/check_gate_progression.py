#!/usr/bin/env python3
"""Check the order of gate receipts in the active Work Logs (ADR-006).

The one implementation behind validate.sh and validate.ps1
(docs/specs/slimmer-flow.md, Rules 1, 11 and 12). `handoff` is not a step:
its receipt may appear anywhere, and no ship needs it.

A log with no `## Gate Evidence` section, or with no receipt that has a
`Verdict:` field, is left to the validators' native receipt checks.

Exit codes:
  0  no failure (`WARN: ...` lines may still be printed)
  1  at least one failure, one line per finding, naming the log
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from record_test_run import _git, _header_branch, worklog_key

STEPS = ("bootstrap", "plan", "implement", "review", "test")
# Out-of-band receipts: not steps, so they are skipped wherever they appear.
SKIPPED = ("handoff", "retro", "research", "brainstorm", "decide", "audit", "govern-audit")

# Legal next steps. quick-win / tiny-fix may ship straight from implement.
LEGAL_FAST = {
    "bootstrap": ("plan",),
    "plan": ("implement",),
    "implement": ("review", "test", "ship"),
    "review": ("implement", "test", "ship"),
    "test": ("ship", "implement"),
    "ship": (),
}
# Everything else, including an unknown or misspelled classification (fail closed).
LEGAL_STRICT = dict(LEGAL_FAST, implement=("review", "test"), review=("implement", "test"))

HEADER_CLASS_RES = (
    re.compile(r"^-\s+(?:\*\*)?[Cc]lassification(?:\*\*)?\s*:\s+`?([a-zA-Z][\w-]*)"),
    re.compile(r"^\|\s*(?:\*\*)?[Cc]lassification(?:\*\*)?\s*\|\s*`?([a-zA-Z][\w-]*)"),  # table form
)
FRONTMATTER_CLASS_RE = re.compile(r"^classification\s*:\s*[\"'`]?([a-zA-Z][\w-]*)", re.I)
RECLASS_RE = re.compile(r"\bReclassif\w*\s*[:\-]\s*([\w-]+)\s*(?:->|=>|→)\s*([\w-]+)")
RECEIPT_RE = re.compile(r"^(?:`?- )?gate:\s*(\w+)\s*\|", re.I)
# Inside fences lines may be indented, so masked receipts allow leading space.
MASKED_RECEIPT_RE = re.compile(r"^\s*(?:`?- )?gate:\s*\w+\s*\|", re.I)
ANY_VERDICT_RE = re.compile(r"^\s*(?:`?- )?gate:.*verdict:", re.I)
VERDICT_RE = re.compile(r"\|\s*verdict:([^|]*)", re.I)
REVERSE_RE = re.compile(r"(?:NOT[ _-]READY|FAIL)\b", re.I)
EVIDENCE_HEADING_RE = re.compile(r"^## Gate Evidence")


def classification(lines: list[str]) -> str:
    for line in lines:
        for pattern in HEADER_CLASS_RES:
            m = pattern.match(line)
            if m:
                return m.group(1).lower()
    if lines and lines[0].strip() == "---":
        for line in lines[1:]:
            if line.strip() == "---":
                break
            m = FRONTMATTER_CLASS_RE.match(line)
            if m:
                return m.group(1).lower()
    return ""


def reclassifications(lines: list[str]) -> int:
    """Structured records in the Drift Log; prose mentions do not count."""
    in_drift, count = False, 0
    for line in lines:
        if line.startswith("## Drift Log"):
            in_drift = True
        elif in_drift and line.startswith("## "):
            break
        elif in_drift:
            m = RECLASS_RE.search(line)
            if m and m.group(1).lower() != m.group(2).lower():
                count += 1
    return count


def gate_evidence(lines: list[str]) -> tuple[list[tuple[int, str]], str | None]:
    """(line number, text) of the unmasked lines in the first Gate Evidence section,
    or the reason the section cannot be trusted."""
    collected: list[tuple[int, str]] = []
    inside = seen = masked_receipt = fence = comment = False
    for number, line in enumerate(lines, 1):
        was_fence, was_comment = fence, comment
        if re.match(r" {0,3}(`{3,}|~{3,})", line):
            fence = not fence
        for marker in re.finditer(r"<!--|-->", line):
            comment = marker.group() == "<!--"
        masked = was_fence or fence or was_comment or comment
        if EVIDENCE_HEADING_RE.match(line) and not seen and not fence and not comment:
            inside = seen = True
        elif inside and line.startswith("## ") and not masked:
            inside = False
        elif inside and not masked:
            collected.append((number, line))
        elif inside and MASKED_RECEIPT_RE.match(line):
            masked_receipt = True
    if not seen:
        return [], ("gate-evidence-suppressed (unclosed fence or HTML comment above "
                    "## Gate Evidence -- validate manually)")
    if fence or comment:
        return [], ("unterminated-fence-or-comment (unclosed code fence or HTML comment "
                    "in ## Gate Evidence -- validate manually)")
    if masked_receipt and not any(RECEIPT_RE.match(l) for _, l in collected):
        return [], ("receipts-in-fence (Gate Evidence has receipt-format lines but all are "
                    "inside code fences or HTML comments -- move receipts out of code blocks)")
    return collected, None


def check_log(name: str, text: str, is_current: bool) -> tuple[list[str], list[str]]:
    """Return (failures, warnings) for one Work Log."""
    lines = text.splitlines()
    if not any(EVIDENCE_HEADING_RE.match(l) for l in lines) or not any(ANY_VERDICT_RE.match(l) for l in lines):
        return [], []
    tier = classification(lines)
    label = f"(classification:{tier or 'unknown'})"
    receipts, problem = gate_evidence(lines)
    if problem:
        return [f"incomplete gate receipts in {name}: missing {problem}"], []

    legal = LEGAL_FAST if tier in ("quick-win", "tiny-fix") else LEGAL_STRICT
    if tier == "tiny-fix":
        required: tuple[str, ...] = ()
    elif tier == "quick-win":
        required = STEPS[:3]
    else:
        required = STEPS

    fails: list[str] = []
    gates: list[str] = []  # forward progress, in order
    passed: set[str] = set()  # every step with a PASS, also one a NOT READY review popped
    shipped = not_ready = had_not_ready = ship_failed = False
    nr_index = 0  # gates recorded after the latest review NOT READY start here
    resets_left = reclassifications(lines)
    for number, line in receipts:
        m = RECEIPT_RE.match(line)
        if not m:
            continue
        phase = m.group(1).lower()
        if phase == "ship":
            shipped = True  # any ship receipt, whatever its verdict
        if phase in SKIPPED:
            continue
        found = VERDICT_RE.search(line)
        verdict = found.group(1).strip().rstrip("`").strip() if found else ""
        if verdict.upper() != "PASS":
            if not REVERSE_RE.match(verdict):
                fails.append(f"illegal gate progression in {name}: missing or unreadable verdict "
                             f"on line {number}: {line.strip()[:120]}")
            elif phase == "review":
                # Reverse edge: drop the preceding implement. Earlier gates stay, so an
                # illegal edge logged before this point is still seen.
                if gates and gates[-1] == "implement":
                    gates.pop()
                not_ready = had_not_ready = True
                nr_index = len(gates)
            elif phase == "ship":
                ship_failed = True
            continue
        if phase == "review":
            not_ready = False
        if phase == "bootstrap" and gates and resets_left > 0:  # one reset per record
            gates, passed, nr_index = [], set(), 0
            resets_left -= 1
            ship_failed = False
        if phase == "implement" and ship_failed and gates and gates[-1] == "implement":
            # Reverse edge from a failed quick-win ship back to implement: collapse the
            # fix's replacement implement PASS instead of flagging implement->implement.
            ship_failed = False
            passed.add(phase)
            continue
        ship_failed = False
        gates.append(phase)
        passed.add(phase)

    shipped = shipped or "ship" in gates
    if shipped:
        # After a ship PASS every step must still stand; after a failed one a review may have sent the work back.
        missing = sorted(set(required) - (set(gates) if "ship" in gates else passed))
        if missing:
            fails.append(f"incomplete gate receipts in {name}: missing {','.join(missing)} {label}")
            return fails, []

    order = progression_error(gates, tier, legal, not_ready, had_not_ready, nr_index, label)
    if order:
        fails.append(f"illegal gate progression in {name}: {order}")

    warns: list[str] = []
    if is_current and not shipped and not fails:
        reached = max((STEPS.index(p) for p in passed if p in STEPS), default=0)
        skipped = [p for p in STEPS[:reached] if p in required and p not in passed]
        if skipped:
            warns.append(f"WARN: {name}: receipts skip required earlier steps: {','.join(skipped)} {label}")
    return fails, warns


def progression_error(gates, tier, legal, not_ready, had_not_ready, nr_index, label) -> str | None:
    if not_ready:
        for gate in gates[nr_index:]:
            if gate in ("test", "ship"):
                return (f"NOT_READY-review->{gate} (re-review skipped after NOT READY -- "
                        "implement->review required per review.md)")
    if tier == "tiny-fix":
        return None
    for prev, curr in zip(gates, gates[1:]):
        if curr not in legal.get(prev, ()):
            if curr == "review" and had_not_ready:
                return (f"{prev}->review (NOT READY re-review: add a fresh "
                        "'Gate: implement | Verdict: PASS' receipt for the fix BEFORE the "
                        "re-review PASS -- review.md §Reverse Transition)")
            return f"{prev}->{curr} {label}"
    # Stale review: implement after the last review PASS, then test or ship.
    # quick-win treats review as optional.
    if tier != "quick-win" and "review" in gates and "implement" in gates:
        last_review = max(i for i, g in enumerate(gates) if g == "review")
        last_impl = max(i for i, g in enumerate(gates) if g == "implement")
        if last_impl > last_review:
            for gate in gates[last_impl + 1:]:
                if gate in ("test", "ship"):
                    return (f"implement-after-review->{gate} (stale review: implement occurred "
                            "after last review PASS; re-review required)")
    return None


def current_logs(root: Path, logs: list[Path]) -> set[Path]:
    """The current branch's log(s): <key>.md, or <owner>-<key>.md naming this branch."""
    if shutil.which("git") is None:
        return set()
    head = _git(root, "symbolic-ref", "-q", "--short", "HEAD")
    if head.returncode != 0:
        return set()
    branch = head.stdout.strip()
    key = worklog_key(branch)
    return {p for p in logs if p.name.lower() == f"{key}.md"
            or (p.name.lower().endswith(f"-{key}.md") and _header_branch(p) == branch)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".")
    root = Path(parser.parse_args(argv).root).resolve()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    work = root / ".agentcortex" / "context" / "work"
    logs = sorted(p for p in work.glob("*.md") if not p.name.startswith(".") and p.is_file())
    current = current_logs(root, logs)
    failed = False
    for path in logs:
        text = path.read_text(encoding="utf-8", errors="replace").removeprefix("\ufeff")
        fails, warns = check_log(path.name, text, path in current)
        failed = failed or bool(fails)
        for finding in fails + warns:
            print(f"  {finding}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
