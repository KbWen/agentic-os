"""Guard: `verification-before-completion` is retired into the shared-contracts 5-Gate.

Spec: docs/specs/retire-verification-before-completion.md (AC-2, AC-3, AC-4, AC-6).

The 5-Gate used to be scoped by "When `verification-before-completion` is active",
which (through the skill's phase_scope) meant /implement, /test and /ship. These
tests pin that scope as an explicit phase list, keep the user trigger phrases
pointing at the contract, and keep the retired package from coming back half-way.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
RETIRED = "verification-before-completion"
SECTION = "## Verification Before Completion (5-Gate Sequence)"
POINTER = "§Verification Before Completion"
OPENER = (
    "When completion is claimed in `/implement`, `/test` or `/ship` for any non-`tiny-fix` task "
    "(not `/plan`, `/review`, `/handoff`), execute these gates IN ORDER before proceeding:"
)


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _five_gate_section() -> str:
    text = _read(".agent/workflows/shared-contracts.md")
    start = text.index(SECTION)
    end = text.index("\n## ", start + len(SECTION))
    return text[start:end]


def _skill_ids() -> set[str]:
    registry = yaml.safe_load(_read(".agentcortex/metadata/trigger-registry.yaml"))
    return {e["id"] for e in registry["entries"] if e.get("kind") == "skill"} | {RETIRED}


def test_five_gate_scope_is_an_explicit_phase_list() -> None:
    section = _five_gate_section()
    opener = section.split("\n\n")[1]
    assert RETIRED not in section, "5-Gate must not be conditioned on a skill"
    assert not re.search(r"\bis (active|loaded|enabled)\b|\bskill\b", opener, re.I), (
        "5-Gate opener must not be conditioned on any skill: " + opener
    )
    named = [s for s in _skill_ids() if s in opener]
    assert not named, f"5-Gate opener names skill(s) {named}"
    phases = re.findall(r"`(/[a-z]+)`", opener)
    in_scope = phases[: phases.index("/plan")] if "/plan" in phases else phases
    assert in_scope == ["/implement", "/test", "/ship"], opener
    assert "for any non-`tiny-fix` task" in opener, "tiny-fix exemption must stay explicit"
    exclusion = re.search(r"\(not ([^)]*)\)", opener)
    assert exclusion, "opener must carry an explicit (not ...) exclusion clause"
    assert re.findall(r"`(/[a-z]+)`", exclusion.group(1)) == ["/plan", "/review", "/handoff"], opener
    assert len(phases) == 6, f"extra phases named: {phases}"
    # Pin the whole sentence: any qualifier ("except quick-win", "or any phase",
    # "only when the user asks") changes the scope and must be a deliberate edit.
    assert opener == OPENER, f"5-Gate opener changed:\n{opener}"


def test_phase_workflows_point_to_the_contract_unconditionally() -> None:
    for wf in ("implement", "test", "ship"):
        text = _read(f".agent/workflows/{wf}.md")
        assert POINTER in text, f"{wf}.md lost its 5-Gate pointer"
        assert f"`{RETIRED}` is active" not in text, f"{wf}.md still gates the 5-Gate on the retired skill"
        lines = text.splitlines()
        idx = next(i for i, line in enumerate(lines) if POINTER in line)
        block = "\n".join(lines[max(0, idx - 2) : idx + 1])
        assert not re.search(r"(^|\*\*)\s*IF\b|\bis (active|loaded)\b", block), (
            f"{wf}.md re-conditions the 5-Gate hook:\n{block}"
        )


def test_user_trigger_phrases_route_to_the_contract() -> None:
    routing = _read(".agent/workflows/routing.md")
    row = next(line for line in routing.splitlines() if '"完成前檢查"' in line)
    for phrase in ('"verify before done"', '"completion check"'):
        assert phrase in row
    assert "shared-contracts.md" in row and POINTER in row
    assert f"`{RETIRED}` |" not in row


def test_retired_package_is_gone_everywhere() -> None:
    registry = yaml.safe_load(_read(".agentcortex/metadata/trigger-registry.yaml"))
    assert RETIRED not in {e["id"] for e in registry["entries"]}
    assert not (ROOT / ".agent" / "skills" / RETIRED).exists()
    assert not (ROOT / ".agents" / "skills" / RETIRED).exists()
    assert RETIRED not in _read(".agent/workflows/bootstrap.md")
    for agent in (ROOT / ".claude" / "agents").glob("*.md"):
        assert RETIRED not in agent.read_text(encoding="utf-8"), agent.name
