"""Regression test: lifecycle scenarios MUST align with AGENTS.md hard rules."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENARIOS_PATH = ROOT / ".agentcortex" / "metadata" / "lifecycle-scenarios.json"

# Hard rules from AGENTS.md / CLAUDE.md:
REQUIRED_PHASES = {
    "quick-win": ["bootstrap", "plan", "implement", "ship"],
    "feature": ["bootstrap", "plan", "implement", "review", "test", "ship"],
    "architecture-change": ["bootstrap", "plan", "implement", "review", "test", "ship"],
    "hotfix": ["bootstrap", "implement", "review", "test", "ship"],
}

# Phases that are NOT required gates for quick-win
QUICK_WIN_FORBIDDEN_REQUIRED = {"review", "test", "handoff"}


class LifecycleContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scenarios = json.loads(SCENARIOS_PATH.read_text(encoding="utf-8"))["scenarios"]
        self.agents_text = (
            (ROOT / "AGENTS.md").read_text(encoding="utf-8") +
            (ROOT / ".agent" / "rules" / "workflow-rules.md").read_text(encoding="utf-8") +
            (ROOT / ".agent" / "workflows" / "shared-contracts.md").read_text(encoding="utf-8")
        )

    def test_agents_carries_a_request_through_without_a_pause(self) -> None:
        """A passed gate leads to the next legal phase in the same turn."""
        self.assertIn("**Carry the request through**", self.agents_text)
        self.assertIn("**Stop and ask only when**", self.agents_text)

    def test_phase_output_compression_contract_is_canonical(self) -> None:
        """shared-contracts.md should define the shared compression contract used by phase workflows."""
        self.assertIn("## Phase Output Compression", self.agents_text)
        self.assertIn("Each phase file has its own block", self.agents_text)
        for name, line in (("plan", "AC Coverage: AC-1"), ("implement", "Files: <list of files touched>"),
                           ("review", "**Burden of Proof table** (mandatory"), ("test", "Result: <passed>/<total> passed"),
                           ("ship", "Evidence: Ref: Work Log")):
            text = (ROOT / ".agent" / "workflows" / f"{name}.md").read_text(encoding="utf-8")
            self.assertIn(line, text, name)

    def test_plan_workflow_does_not_require_extra_wait_after_explicit_request(self) -> None:
        """Plan output follows its gate in the same turn."""
        plan_text = (ROOT / ".agent" / "workflows" / "plan.md").read_text(encoding="utf-8")
        self.assertIn("output the plan in the same turn", plan_text)
        self.assertNotIn("Awaiting your confirmation to proceed with planning.", plan_text)

    def test_implement_workflow_does_not_require_extra_wait_after_explicit_request(self) -> None:
        """Implementation follows its phase check in the same turn."""
        implement_text = (ROOT / ".agent" / "workflows" / "implement.md").read_text(encoding="utf-8")
        self.assertIn("implement in the same turn", implement_text)
        self.assertNotIn("Awaiting your confirmation to proceed with implementation.", implement_text)

    def test_ship_workflow_does_not_require_extra_wait_after_explicit_request(self) -> None:
        """Ship runs on request, then proceeds without a second question."""
        ship_text = (ROOT / ".agent" / "workflows" / "ship.md").read_text(encoding="utf-8")
        self.assertIn("runs only when the user asks for it", ship_text)
        self.assertNotIn("Awaiting your confirmation to proceed with shipping.", ship_text)

    def test_review_and_test_workflows_reference_output_compression(self) -> None:
        """Review/test should keep delta-only output guidance instead of re-expanding prose."""
        review_text = (ROOT / ".agent" / "workflows" / "review.md").read_text(encoding="utf-8")
        test_text = (ROOT / ".agent" / "workflows" / "test.md").read_text(encoding="utf-8")
        self.assertIn("Everything else is terse.", review_text)
        self.assertIn("no task description, plan or AC prose", review_text)
        self.assertIn("Output Compression Rule", test_text)
        self.assertIn("Do not reprint the full test skeleton", test_text)

    def test_review_invariant_proof_requires_boundary_evidence(self) -> None:
        """#203: a code citation must not prove an invariant, and a contradicting
        Red Team/Security observation must reopen a PROVEN row (downstream sim 2026-09-26)."""
        review_text = (ROOT / ".agent" / "workflows" / "review.md").read_text(encoding="utf-8")
        self.assertIn("code evidence alone leaves the row `✗ UNPROVEN`", review_text)
        self.assertIn("hits the boundary", review_text)
        self.assertIn("of any severity that contradicts a `✅ PROVEN` row reverts it to `✗ UNPROVEN`", review_text)
        self.assertIn("`✗ UNPROVEN` or `⚠️ PARTIAL` row without `[NEEDS_HUMAN]` makes the receipt `NOT READY`", review_text)
        # The invariant rule must govern BOTH evidence lists, so it sits above the first one.
        self.assertLess(review_text.index("code evidence alone"),
                        review_text.index("### For feature / architecture-change (Spec-Based)"))
        # The receipt is written after the Self-Check, so a reverted row never needs a re-issued receipt
        # (validate.sh ignores a NOT READY that follows a review PASS).
        self.assertIn("After completing the table and the Self-Check Protocol below, emit the Gate Receipt", review_text)
        self.assertNotIn("re-issue", review_text)
        self.assertLess(review_text.index("## Burden of Proof Protocol"), review_text.index("code evidence alone"))
        # An untagged PARTIAL row must not satisfy the PASS bullet.
        self.assertIn("**If every row is `✅ PROVEN` or tagged `[NEEDS_HUMAN]`**", review_text)
        self.assertIn("Verdict: NOT READY | Classification: <classification> | Transition: REVIEWED", review_text)

    def test_quick_win_phases_exclude_review_and_test(self) -> None:
        """Quick-win required phases MUST NOT include review/test per hard rules."""
        for scenario in self.scenarios:
            if scenario["classification"] != "quick-win":
                continue
            for phase in scenario["phases"]:
                self.assertNotIn(
                    phase, QUICK_WIN_FORBIDDEN_REQUIRED,
                    f"{scenario['id']}: quick-win phases must not include '{phase}' as required. "
                    f"Use optional_coverage instead."
                )

    def test_quick_win_optional_coverage_not_in_required_phases(self) -> None:
        """optional_coverage items MUST NOT appear in required phases."""
        for scenario in self.scenarios:
            if scenario["classification"] != "quick-win":
                continue
            optional = set(scenario.get("optional_coverage", []))
            required = set(scenario["phases"])
            overlap = optional & required
            self.assertFalse(
                overlap,
                f"{scenario['id']}: optional_coverage {sorted(overlap)} must not "
                f"also appear in required phases"
            )

    def test_feature_full_lifecycle_has_all_required_phases(self) -> None:
        """Feature scenarios starting from bootstrap MUST include all hard-rule phases."""
        required = set(REQUIRED_PHASES["feature"])
        for scenario in self.scenarios:
            if scenario["classification"] != "feature":
                continue
            # Skip mid-lifecycle continuation scenarios (don't start at bootstrap)
            if scenario["phases"][0] != "bootstrap":
                continue
            phases = set(scenario["phases"])
            missing = required - phases
            self.assertFalse(
                missing,
                f"{scenario['id']}: feature missing required phases {sorted(missing)}"
            )

    def test_hotfix_has_required_phases(self) -> None:
        """Hotfix scenarios MUST include all hard-rule phases."""
        required = set(REQUIRED_PHASES["hotfix"])
        for scenario in self.scenarios:
            if scenario["classification"] != "hotfix":
                continue
            phases = set(scenario["phases"])
            missing = required - phases
            self.assertFalse(
                missing,
                f"{scenario['id']}: hotfix missing required phases {sorted(missing)}"
            )


if __name__ == "__main__":
    unittest.main()
