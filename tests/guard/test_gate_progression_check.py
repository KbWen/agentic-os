"""check_gate_progression.py: the one gate-order check behind both validators.

Spec: docs/specs/slimmer-flow.md Part 1, Rules 1, 11, 12. Backlog #148, #237.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / ".agentcortex" / "tools" / "check_gate_progression.py"
VALIDATORS = [ROOT / ".agentcortex" / "bin" / n for n in ("validate.sh", "validate.ps1")]
FULL = "bootstrap plan implement review test"


def receipts(steps: str, tier: str = "feature") -> str:
    """'plan review:NOT_READY' -> receipt lines; underscores in a verdict are spaces."""
    out = []
    for step in steps.split():
        phase, _, verdict = step.partition(":")
        verdict = (verdict or "PASS").replace("_", " ")
        out.append(f"- Gate: {phase} | Verdict: {verdict} | Classification: {tier} "
                   "| Timestamp: 2026-12-23T00:00:00Z")
    return "\n".join(out)


def log(steps: str = "", tier: str = "feature", *, evidence: str | None = None,
        drift: str = "none", header: str | None = None) -> str:
    header = f"- Classification: `{tier}`" if header is None else header
    body = receipts(steps, tier) if evidence is None else evidence
    return (f"# Work Log\n\n## Header\n\n{header}\n\n## Gate Evidence\n\n{body}\n\n"
            f"## Drift Log\n\n{drift}\n")


def run(tmp_path: Path, text: str, name: str = "some-log.md", branch: str | None = None):
    work = tmp_path / ".agentcortex" / "context" / "work"
    work.mkdir(parents=True, exist_ok=True)
    (work / name).write_bytes(text.encode("utf-8"))
    if branch:
        if not shutil.which("git"):
            pytest.skip("git not available")
        subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
        subprocess.run(["git", "-C", str(tmp_path), "symbolic-ref", "HEAD",
                        f"refs/heads/{branch}"], check=True)
    proc = subprocess.run([sys.executable, str(TOOL), "--root", str(tmp_path)],
                          capture_output=True, text=True, encoding="utf-8")
    assert proc.stderr == "", proc.stderr
    return proc.returncode, proc.stdout


def ok(tmp_path, text, **kw):
    assert run(tmp_path, text, **kw) == (0, "")


def fails(tmp_path, text, *needles, **kw):
    code, out = run(tmp_path, text, **kw)
    assert code == 1, out
    for needle in ("some-log.md", *needles):
        assert needle in out, out


# --- Rule 1 / 11: handoff is not a step --------------------------------------

@pytest.mark.parametrize("tier", ["feature", "architecture-change", "hotfix", "mystery"])
def test_ship_without_handoff_is_legal(tmp_path, tier):
    ok(tmp_path, log(f"{FULL} ship", tier))


@pytest.mark.parametrize("steps", [
    f"{FULL} handoff ship",
    "bootstrap handoff plan implement handoff review test ship handoff retro",
    f"{FULL} handoff ship:NOT_READY implement review test handoff ship",  # old reverse edge
    f"{FULL} handoff:NOT_READY ship",
])
def test_handoff_receipt_is_allowed_anywhere(tmp_path, steps):
    ok(tmp_path, log(steps))


@pytest.mark.parametrize("tier,steps,missing", [
    ("feature", "bootstrap plan implement ship", "review,test"),
    ("architecture-change", "plan implement review test ship", "bootstrap"),
    ("hotfix", "bootstrap plan implement review ship", "test"),
    ("mystery", "bootstrap plan implement ship", "review,test"),
    ("quick-win", "bootstrap implement ship", "plan"),
    ("feature", "ship:FAIL", "bootstrap,implement,plan,review,test"),
])
def test_ship_requires_the_steps_of_the_tier(tmp_path, tier, steps, missing):
    fails(tmp_path, log(steps, tier), "incomplete gate receipts", f"missing {missing} ")


def test_quick_win_and_tiny_fix_fast_paths(tmp_path):
    ok(tmp_path, log("bootstrap plan implement ship", "quick-win"))
    ok(tmp_path, log("ship", "tiny-fix"))


def test_illegal_order(tmp_path):
    fails(tmp_path, log("bootstrap implement"), "illegal gate progression", "bootstrap->implement")


def test_strict_tier_cannot_go_from_implement_to_ship(tmp_path):
    fails(tmp_path, log(f"{FULL} implement ship"), "implement->ship")


@pytest.mark.parametrize("tier", ["feature", "hotfix", "mystery"])
def test_stale_review(tmp_path, tier):
    fails(tmp_path, log(f"{FULL} implement test", tier), "implement-after-review->test", "stale review")


def test_quick_win_review_is_optional(tmp_path):
    ok(tmp_path, log("bootstrap plan implement review implement ship", "quick-win"))


# --- Rule 2: reclassification arrows ------------------------------------------

@pytest.mark.parametrize("arrow", ["->", "=>", "→"])
def test_reclassification_resets_once(tmp_path, arrow):
    drift = f"- Reclassification: quick-win {arrow} feature"
    ok(tmp_path, log("bootstrap plan implement bootstrap plan", drift=drift))
    fails(tmp_path, log("bootstrap plan implement bootstrap plan implement bootstrap", drift=drift),
          "implement->bootstrap")


@pytest.mark.parametrize("drift", [
    "- reclassification considered but rejected",
    "- Reclassification: feature -> feature",
])
def test_prose_is_not_a_reclassification(tmp_path, drift):
    fails(tmp_path, log("bootstrap plan bootstrap", drift=drift), "plan->bootstrap")


# --- Rule 3: verdicts ---------------------------------------------------------

@pytest.mark.parametrize("verdict", [
    "NOT READY", "NOT-READY", "NOT_READY", "not-ready", "Not Ready (2 blockers)", "FAIL",
    "fail - tests red",
])
def test_non_pass_review_is_a_reverse_edge(tmp_path, verdict):
    evidence = receipts("bootstrap plan implement") + f"\n- Gate: review | Verdict: {verdict} | x"
    ok(tmp_path, log(evidence=evidence))
    fails(tmp_path, log(evidence=evidence + "\n" + receipts("test")), "NOT_READY-review->test")


@pytest.mark.parametrize("line", [
    "- Gate: test | Verdict: | Classification: feature",
    "- Gate: test | Classification: feature",
    "- Gate: test | Verdict: PASSED | Classification: feature",
    "- Gate: test | Verdict: PASS (mostly) | Classification: feature",
    "- Gate: test | Verdict: NOTREADY? | Classification: feature",
])
def test_unreadable_verdict_fails_and_names_the_line(tmp_path, line):
    text = log(evidence=receipts("bootstrap plan implement") + "\n" + line)
    number = text.split("\n").index(line) + 1
    fails(tmp_path, text, "unreadable verdict", f"line {number}", "Gate: test")


def test_lower_case_pass_counts(tmp_path):
    ok(tmp_path, log(f"{FULL} ship:pass"))


def test_latest_review_verdict_wins(tmp_path):
    steps = "bootstrap plan implement review review:NOT_READY"
    ok(tmp_path, log(steps))
    fails(tmp_path, log(f"{steps} test"), "NOT_READY-review->test")


def test_not_ready_keeps_earlier_illegal_edges(tmp_path):
    fails(tmp_path, log("bootstrap implement review review:NOT_READY"), "bootstrap->implement")


def test_re_review_after_not_ready(tmp_path):
    ok(tmp_path, log("bootstrap plan implement review:NOT_READY implement review test ship"))
    fails(tmp_path, log("bootstrap plan implement review:NOT_READY review"),
          "NOT READY re-review: add a fresh",
          "receipt for the fix BEFORE the re-review PASS", "review.md §Reverse Transition")


def test_quick_win_retry_after_failed_ship(tmp_path):
    """#265: a failed post-sync re-test writes `ship:FAIL` without `PASS`. A quick-win
    must be able to stop there, retry ship directly, or return to implement and ship."""
    ok(tmp_path, log("bootstrap plan implement ship:FAIL", "quick-win"))
    ok(tmp_path, log("bootstrap plan implement ship:FAIL ship", "quick-win"))
    ok(tmp_path, log("bootstrap plan implement ship:FAIL implement ship", "quick-win"))
    # Without ship:FAIL in between (or on a second duplicate implement), still fails.
    fails(tmp_path, log("bootstrap plan implement implement ship", "quick-win"), "implement->implement")
    fails(tmp_path, log("bootstrap plan implement ship:FAIL implement implement ship", "quick-win"),
          "implement->implement")
    # A review that finds a defect in that fix sends it back once more; shipping on top of it still fails.
    back = "bootstrap plan implement ship:FAIL implement review:NOT_READY"
    ok(tmp_path, log(back, "quick-win"))
    fails(tmp_path, log(back + " ship", "quick-win"), "missing implement")
    # Missing implement before ship:FAIL still fails completeness.
    fails(tmp_path, log("bootstrap plan ship:FAIL", "quick-win"), "missing implement")
    # Feature retry after ship:FAIL still requires review+test (cannot jump test->review).
    ok(tmp_path, log("bootstrap plan implement review test ship:FAIL implement review test ship"))
    fails(tmp_path, log("bootstrap plan implement review test ship:FAIL review"), "test->review")


# --- Rule 4: frontmatter classification ----------------------------------------

def test_frontmatter_classification_is_read(tmp_path):
    front = "---\nclassification: quick-win\n---\n"
    ok(tmp_path, front + log("bootstrap plan implement ship", header="- Owner: x"))


def test_header_classification_wins_over_frontmatter(tmp_path):
    front = "---\nclassification: quick-win\n---\n"
    fails(tmp_path, front + log("bootstrap plan implement ship"), "missing review,test ")


def test_table_form_classification(tmp_path):
    ok(tmp_path, log("bootstrap plan implement ship",
                     header="| **Classification** | `quick-win` |"))


# --- Rule 5: current branch skipping earlier steps -----------------------------

FRONT = "---\nclassification: feature\n---\n"


def test_current_branch_skipped_steps_warn(tmp_path):
    text = FRONT + log("review test", header="- Owner: x")
    code, out = run(tmp_path, text, name="feat-x.md", branch="feat/x")
    assert code == 0, out
    assert "WARN: feat-x.md" in out and "bootstrap,plan,implement" in out, out


def test_owner_prefixed_log_of_current_branch_warns(tmp_path):
    text = log("review", header="- Branch: `feat/x`\n- Classification: `feature`")
    code, out = run(tmp_path, text, name="sam-feat-x.md", branch="feat/x")
    assert code == 0 and "WARN: sam-feat-x.md" in out, out


def test_other_branch_skipped_steps_stay_silent(tmp_path):
    ok(tmp_path, log("review test"), branch="feat/x")


def test_current_branch_with_ship_receipt_fails(tmp_path):
    code, out = run(tmp_path, log("review test ship"), name="feat-x.md", branch="feat/x")
    assert code == 1 and "missing bootstrap,implement,plan" in out and "WARN" not in out, out


@pytest.mark.parametrize("tier,steps", [
    ("feature", "bootstrap plan implement review:NOT_READY"),
    ("quick-win", "bootstrap plan implement test"),
    ("tiny-fix", "review"),
])
def test_current_branch_without_a_skip_is_silent(tmp_path, tier, steps):
    ok(tmp_path, log(steps, tier), name="feat-x.md", branch="feat/x")


# --- Rule 6: not this tool's business ------------------------------------------

@pytest.mark.parametrize("text", [
    "# Work Log\n\n- Classification: `feature`\n",
    log(evidence="none"),
    log(evidence="> Format: `- Gate: <phase> | Verdict: PASS`\n\nnone"),
    log(evidence="- Gate: ship | Classification: feature"),  # no Verdict field anywhere
])
def test_logs_without_section_or_receipt_are_skipped(tmp_path, text):
    ok(tmp_path, text)


def test_no_logs(tmp_path):
    proc = subprocess.run([sys.executable, str(TOOL), "--root", str(tmp_path)], capture_output=True)
    assert (proc.returncode, proc.stdout) == (0, b"")


# --- Masking protections -------------------------------------------------------

BAD = "- Gate: ship | Verdict: PASS | Classification: feature"


@pytest.mark.parametrize("wrapped", [f"```\n{BAD}\n```", f"~~~~\n{BAD}\n~~~~", f"<!--\n{BAD}\n-->"])
def test_masked_receipts_beside_real_ones_are_ignored(tmp_path, wrapped):
    ok(tmp_path, log(evidence=receipts("bootstrap plan") + "\n" + wrapped))


@pytest.mark.parametrize("wrapped", [f"```\n  {BAD}\n## x\n```", f"<!--\n{BAD}\n-->"])
def test_only_masked_receipts_fail(tmp_path, wrapped):
    fails(tmp_path, log(evidence=wrapped), "receipts-in-fence")


@pytest.mark.parametrize("opener", ["```", "<!--"])
def test_unterminated_block_in_section_fails(tmp_path, opener):
    fails(tmp_path, log(evidence=receipts("bootstrap") + f"\n{opener}\n" + receipts("plan")),
          "unterminated-fence-or-comment")


def test_suppressed_section_fails(tmp_path):
    fails(tmp_path, "```\n" + log("bootstrap"), "gate-evidence-suppressed")


def test_only_the_first_section_counts(tmp_path):
    ok(tmp_path, log("bootstrap plan") + "\n## Gate Evidence\n\n" + receipts("ship"))
    ok(tmp_path, log("bootstrap plan") + "\n## Notes\n\n" + receipts("ship"))


# --- Encoding and file form ----------------------------------------------------

@pytest.mark.parametrize("prefix,newline", [("", "\r\n"), ("\ufeff", "\n"), ("\ufeff", "\r\n")])
def test_bom_and_crlf(tmp_path, prefix, newline):
    text = prefix + log(f"{FULL} ship", drift="- 中文 → note").replace("\n", newline)
    ok(tmp_path, text)
    # A BOM must not hide frontmatter classification.
    front = prefix + ("---\nclassification: quick-win\n---\n"
                      + log("bootstrap plan implement ship", header="x")).replace("\n", newline)
    ok(tmp_path, front)


def test_non_ascii_log_name_and_line_print_as_utf8(tmp_path):
    code, out = run(tmp_path, log(evidence="- Gate: plan | Verdict: 通過"), name="功能.md")
    assert code == 1 and "功能.md" in out and "通過" in out, out


# --- One implementation ---------------------------------------------------------

@pytest.mark.parametrize("validator", VALIDATORS, ids=lambda p: p.name)
def test_validator_has_no_gate_table_of_its_own(validator):
    text = validator.read_text(encoding="utf-8-sig")
    assert "check_gate_progression.py" in text
    for leftover in ("LEGAL_", "$legalDefault", "$legalStrict", "$legalHotfix",
                     "'implement' = @(", "illegal gate progression"):
        assert leftover not in text, leftover


def test_ps1_without_python_misses_the_same_receipts(tmp_path) -> None:
    """validate.ps1 looks for the receipts itself when there is no Python. Only its function runs here:
    the whole script finds its root on Windows only."""
    powershell = shutil.which("pwsh") or shutil.which("powershell")
    if not powershell:
        pytest.skip("PowerShell not available")
    text = VALIDATORS[1].read_text(encoding="utf-8-sig")
    function = text[text.index("function Get-MissingReceipts {"):].split("\n}\n", 1)[0] + "\n}\n"
    swapped = "\n".join(f"- Gate: {s} | Classification: feature | Verdict: PASS" for s in (FULL + " ship").split())
    later = "\n\n## Notes\n\n- Classification: quick-win | Guardrails Mode: Quick\n"
    front = "---\nclassification: quick-win\n---\n"
    fast = "bootstrap plan implement ship"
    fenced = receipts(fast) + "\n```\n" + receipts("review test") + "\n```"
    commented = receipts(fast) + "\n<!--\n" + receipts("review test") + "\n-->"
    cases = {
        **{f"{tier}-{'all' if 'review' in steps else 'short'}": log(steps, tier)
           for tier in ("feature", "architecture-change", "hotfix", "quick-win", "tiny-fix", "quick-winner")
           for steps in (FULL + " ship", fast)},
        "no-plan": log("bootstrap implement ship", "quick-win"), "no-bootstrap": log("plan implement review test ship"),
        "ship-only-tiny": log("ship", "tiny-fix"), "not-shipped": log("bootstrap plan implement"),
        "ship-failed": log("bootstrap plan implement ship:FAIL"), "no-class": log(fast, header="none"),
        "bold": log(fast, header="- **Classification**: quick-win"), "table": log(fast, header="| Classification | `quick-win` |"),
        "frontmatter": front + log(fast, header="none"), "header-first": log(fast) + later,
        "swapped": log(evidence=swapped), "swapped-short": log(evidence="\n".join(l for l in swapped.splitlines() if "review" not in l)),
        "other-section": log(fast) + "\n## Notes\n\n" + receipts("review test"), "fenced": log(evidence=fenced), "commented": log(evidence=commented),
        "prose": log(evidence=receipts(fast) + "\nStill owed: Gate: review | Verdict: PASS, Gate: test | Verdict: PASS"),
        "unfinished": log("bootstrap plan implement review:PASSED test ship"),
    }
    expected = {}
    sys.path.insert(0, str(TOOL.parent))
    try:
        import check_gate_progression as tool
    finally:
        sys.path.pop(0)
    folder = tmp_path / "logs"
    folder.mkdir()
    for name, body in cases.items():
        for ending, newline in (("lf", "\n"), ("crlf", "\r\n")):
            (folder / f"{name}.{ending}.md").write_bytes(body.replace("\n", newline).encode("utf-8"))
            found = [f.split(": missing ", 1)[1].split(" (")[0] for f in tool.check_log(name, body, False)[0] if ": missing " in f]
            expected[f"{name}.{ending}"] = sorted(found[0].split(",")) if found and "verdict" not in found[0] else []
    for ending in ("lf", "crlf"):
        expected[f"unfinished.{ending}"] = ["review"]  # the tool names the unreadable verdict instead
    script = tmp_path / "run.ps1"
    script.write_text(function + "Get-ChildItem $args[0] -Filter *.md | ForEach-Object {\n"
                      "  $c = [IO.File]::ReadAllText($_.FullName)\n"
                      "  $m = @(Get-MissingReceipts $c)\n  \"$($_.BaseName)=$($m.Count):$($m -join ',')\"\n}\n", encoding="utf-8-sig")
    proc = subprocess.run([powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), str(folder)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    got = dict(line.split("=", 1) for line in proc.stdout.splitlines() if "=" in line)
    assert {k: sorted(filter(None, v.split(":")[1].split(","))) for k, v in got.items()} == expected, proc.stderr
    assert all(int(v.split(":")[0]) == len(expected[k]) for k, v in got.items())  # the script asks for the count
