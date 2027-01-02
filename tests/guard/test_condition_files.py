"""Phase files hold what every task needs; what holds under a condition is in `.agent/when/`.

Spec: docs/specs/slimmer-flow-part-2.md, Rules 1 to 4 and 17. Decision: ADR-014.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / ".agentcortex/tools/check_when_files.py"
WHEN = ROOT / ".agent/when"
WORKFLOWS = ROOT / ".agent/workflows"
GUARDRAILS = ".agent/rules/engineering_guardrails.md"

# What one small feature (an endpoint with a few rules) opens from /bootstrap to /ship. In the trial of v1.11.0 the
# sessions opened these. Gone since: `test-classify.md`, `test-skeleton.md` (in `test.md`), `brainstorm.md` (only while the
# direction is open) and `karpathy-principles` (only when the user names it).
ONE_SMALL_FEATURE = [
    "AGENTS.md", "CLAUDE.md",
    ".agent/rules/workflow-rules.md", GUARDRAILS, ".agent/rules/security_guardrails.md", ".agent/rules/skill_conflict_matrix.md",
    *(f".agent/workflows/{n}.md" for n in ("bootstrap", "shared-contracts", "spec", "plan", "implement", "review", "test", "ship")),
    *(f".agents/skills/{n}/SKILL.md" for n in ("test-driven-development", "red-team-adversarial", "api-design")),
    ".agent/when/api.md",
]
FLOW_CAP = 95_000
PHASE_CAP = 15_000


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_one_small_feature_reads_at_most_this_much() -> None:
    sizes = {rel: len(read(rel)) for rel in ONE_SMALL_FEATURE}
    total = sum(sizes.values())
    assert total <= FLOW_CAP, (
        f"{total} characters, limit {FLOW_CAP}. Everybody who uses the full flow reads them for every feature. "
        f"A rule that only some tasks need belongs in `.agent/when/`; else shorten something in the same change. {sizes}"
    )


def test_no_phase_file_is_longer_than_this() -> None:
    sizes = {p.name: len(p.read_text(encoding="utf-8")) for p in WORKFLOWS.glob("*.md") if p.name != "routing.md"}
    assert not {name: size for name, size in sizes.items() if size > PHASE_CAP}


def run_tool(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(TOOL), "--root", str(root), *args], capture_output=True, text=True, encoding="utf-8", check=False)


def test_every_named_condition_file_exists_and_every_file_is_named() -> None:
    result = run_tool(ROOT, "--strict")
    assert result.returncode == 0, result.stdout


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    (tmp_path / ".agent/when").mkdir(parents=True)
    (tmp_path / ".agent/workflows").mkdir()
    (tmp_path / "AGENTS.md").write_text("Open `.agent/when/ui.md` for UI work.\n", encoding="utf-8")
    (tmp_path / ".agent/when/ui.md").write_text("# UI\n\n**Open when** the change touches the UI.\n", encoding="utf-8")
    return tmp_path


def test_the_check_finds_a_duty_nobody_can_read(project: Path) -> None:
    assert run_tool(project).returncode == 0
    (project / ".agent/workflows/plan.md").write_text("A migration: `.agent/when/database.md`.\n", encoding="utf-8")
    result = run_tool(project)
    assert result.returncode == 1
    assert ".agent/workflows/plan.md -- names .agent/when/database.md, which does not exist" in result.stdout


def test_the_check_reads_the_skill_table(project: Path) -> None:
    (project / ".agent/workflows/shared-contracts.md").write_text("In `.agent/when/`: `auth-security` → `login.md`.\n", encoding="utf-8")
    assert "names .agent/when/login.md, which does not exist" in run_tool(project).stdout


def test_the_check_finds_a_file_nobody_opens(project: Path) -> None:
    (project / ".agent/when/lost.md").write_text("# Lost\n\n**Open when** lost; see `.agent/when/lost.md`.\n", encoding="utf-8")
    (project / ".agent/when/ui.md").write_text("# UI\n", encoding="utf-8")
    out = run_tool(project, "--strict").stdout
    assert ".agent/when/lost.md -- no rule or phase file names it" in out
    assert ".agent/when/ui.md -- does not say when to open it" in out


def test_a_project_that_kept_its_own_phase_file_passes(project: Path) -> None:
    """The old file holds the rules itself, so the new condition files are not named. That is no error."""
    (project / ".agent/when/state-file-full.md").write_text("# Full\n\n**Open when** full.\n", encoding="utf-8")
    (project / ".agent/workflows/ship.md").write_text("The state file is full: move the oldest entries.\n", encoding="utf-8")
    result = run_tool(project)
    assert result.returncode == 0
    assert "WARN: .agent/when/state-file-full.md" in result.stdout
    assert run_tool(project, "--strict").returncode == 1


@pytest.mark.parametrize("entry", ["CLAUDE.md", "GEMINI.md", "AGENTS.override.md"])
def test_a_file_of_the_project_may_be_named_in_any_entry_file(project: Path, entry: str) -> None:
    (project / ".agent/when/payments.md").write_text("# Payments\n\n**Open when** money moves.\n", encoding="utf-8")
    (project / entry).write_text("Payments: `.agent/when/payments.md`.\n", encoding="utf-8")
    assert run_tool(project).stdout == ""


def test_a_project_from_before_these_files_passes(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("# AGENTS.md\n", encoding="utf-8")
    assert run_tool(tmp_path).returncode == 0


@pytest.mark.parametrize("rel, kept", [
    # the stops and the OK on the spec
    ("plan.md", "`missing: [spec approval]`: show the spec and end the turn"),
    ("plan.md", "`missing: [unfreeze approval]`"),
    ("plan.md", "`missing: [design_link]`"),
    ("plan.md", "No official source in `## External References` → flag the gap and stop before `/implement`"),
    ("implement.md", "UI rendering code without a verified design link in `## Design Reference` = **Gate FAIL**"),
    ("implement.md", "AI MUST pause"),
    ("implement.md", "2 failed patches → STOP"),
    ("test.md", "manual evidence is NOT permitted without explicit user sign-off"),
    ("bootstrap.md", "it asks the user before it goes on"),
    ("implement.md", "`Approved: pending` there → ask the user first"),
    ("bootstrap.md", "An override may narrow a rule, never relax a gate"),
    ("shared-contracts.md", "Show the holder and ask the user: wait, take it over (`--takeover`, only after their OK), or another branch"),
    ("shared-contracts.md", "another live session works on this log: **Gate FAIL**"),
    ("ship.md", "warn and get user confirmation before merging"),
    ("ship.md", "a `draft` needs the user's approval first"),
    # the security checks
    ("implement.md", "security_guardrails.md` Always-On checks (§1 A01–A03) + Secret Detection (§3)"),
    ("review.md", "## Security Scan (MANDATORY — Auto-Enforced)"),
    ("review.md", "the review MUST add at least one external signal"),
    ("ship.md", "**Security Gate**: No unresolved CRITICAL/HIGH security findings"),
    # what blocks a review
    ("review.md", "No design link, a missing element or a HIGH deviation → **Not Ready**"),
    ("review.md", "Any **CRITICAL/HIGH** finding → Review verdict = **Not Ready**"),
    ("review.md", "**CRITICAL** Red Team finding → Review verdict = **Not Ready**"),
    ("review.md", "**Gate rule**: Any row (an AC, or the expected behavior of a `quick-win` / `hotfix`) remaining `✗ UNPROVEN`"),
    ("review.md", "does not turn a NOT READY into a PASS"),
    # no PASS for what did not take place
    ("ship.md", "A step that did not take place gets no PASS"),
    ("ship.md", "missing required receipt is a hard **`verdict: fail`**"),
    ("ship.md", "neither = ship gate fail"),
    ("test.md", "**`/review` MUST run again**"),
])
def test_what_protects_the_user_is_not_behind_a_condition(rel: str, kept: str) -> None:
    """Rule 2: who does not open a condition file is still stopped."""
    assert kept in (WORKFLOWS / rel).read_text(encoding="utf-8")


def headings(path: Path) -> list[str]:
    """Headings, and the bold name that opens a rule."""
    text = path.read_text(encoding="utf-8")
    return [n.strip() for pair in re.findall(r"(?m)^#{2,5} (.+)$|^\s*(?:> )?(?:- |\d+\.? )?\*\*(.+?)\*\*", text) for n in pair if n] + re.findall(r"(?m)^(\d+[a-z]?)\. ", text)


def resolves(name: str, known: list[str]) -> bool:
    if name[0].isdigit():
        return any(re.match(rf"{re.escape(name)}(?![.\w]*\w)", h) for h in known)  # "4.2 Spec Freezing", step "3."
    first = " ".join(name.split()[:2]).lower()
    return any(re.sub(r"[`*]|^\d+[a-z]?\. ", "", h).lower().startswith(first) for h in known)


def broken_pointers(text: str) -> list[str]:
    files = {p.name: p for folder in ("rules", "workflows", "when") for p in (ROOT / ".agent" / folder).glob("*.md")}
    found = []
    for name, target in re.findall(r"([\w-]+\.md)`? ?§§?(\d+(?:\.\d+)*[a-z]?|[A-Z][\w-]*(?: [A-Z&][\w-]*)*)", text):
        if name in files and not resolves(target, headings(files[name])) and f"§{target}" not in files[name].read_text(encoding="utf-8"):
            found.append(f"{name} §{target}")
    return found


def test_no_pointer_to_a_section_that_moved() -> None:
    broken = {}
    for path in [ROOT / "AGENTS.md", *(ROOT / ".agent").rglob("*.md"), *(ROOT / ".agents").rglob("*.md"),
                 *(ROOT / ".claude/agents").glob("*.md"), *(ROOT / ".agentcortex/docs").rglob("*.md"),
                 *(ROOT / ".agentcortex/templates").glob("*.md")]:
        if gone := broken_pointers(path.read_text(encoding="utf-8")):
            broken[path.relative_to(ROOT).as_posix()] = gone
    assert not broken, broken


def test_the_places_a_skill_names_in_the_registry_exist() -> None:
    gone = []
    for anchor in re.findall(r'(?m)^\s+- "?([\w./-]+\.md)#([^"\n]+)"?$', read(".agentcortex/metadata/trigger-registry.yaml")):
        path = ROOT / anchor[0]
        heads = [line for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("#")] if path.is_file() else []
        if not any(anchor[1] in head for head in heads):
            gone.append("#".join(anchor))
    assert not gone
