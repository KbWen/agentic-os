"""Guard the workflow adapters' retained doc-lookup obligations."""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ".agents/skills/doc-lookup/SKILL.md"
WHEN = ".agent/when/external-library.md"


class TestDocLookupWorkflowDelegation(unittest.TestCase):
    def read(self, path: str) -> str:
        return (ROOT / path).read_text(encoding="utf-8")

    def clause(self, phase: str) -> str:
        """What the phase does with a library: in the condition file that the phase file names."""
        self.assertIn(f"`{WHEN}`", self.read(f".agent/workflows/{phase}.md"))
        return self.read(WHEN).split(f"## In `/{phase}`", 1)[1].split("\n## ", 1)[0]

    def test_workflows_delegate_to_existing_skill_sections(self) -> None:
        skill = self.read(SKILL)
        for heading in (
            "### Hard Rule", "#### When to Fetch", "#### When You May Skip",
            "#### Platform Awareness", "## Doc URL Registry", "## Fetch Protocol",
            "### Trust Boundary", "### Failure Handling", "## Checklist",
        ):
            self.assertIn(heading, skill)
        # implement.md no longer carries the training-data caveat inline; the skill must.
        self.assertIn("// TODO: verify against official docs", skill)
        self.assertIn("As in `/implement`, by the skill.", self.clause("review"))
        for text in (self.clause("implement"),):
            self.assertIn(f"[doc-lookup](../../{SKILL})", text)
            self.assertIn("Doc URL Registry", text)
            self.assertIn("Fetch Protocol", text)
            self.assertIn("shared phase-entry metadata/cache protocol", text)
            self.assertIn("partial, or stale", text)

    def test_implement_preserves_only_the_four_workflow_skip_cases(self) -> None:
        clause = self.clause("implement")
        for expected in (
            "standard-library-only", "same page fetched this session",
            "local typed source covering the exact API", "non-code changes without framework APIs",
            "permits skipping lookup only for",
        ):
            self.assertIn(expected, clause)
        # The skill must not allow skips the workflow forbids.
        skips = self.read(SKILL).split("#### When You May Skip", 1)[1].split("#### Platform Awareness", 1)[0]
        for removed in ("Trivial config", "stable APIs"):
            self.assertNotIn(removed, skips)
        for expected in (
            "Before any framework/library API use", "signature", "parameter names",
            "return type", "defaults", "against official docs", "Ref: [URL]", "in the Work Log",
        ):
            self.assertIn(expected, clause)

    def test_review_keeps_work_log_trace_and_unverified_fallback(self) -> None:
        clause = self.clause("review")
        for expected in (
            "parameter order", "return types", "deprecations/migration",
            "pinned versions", "`Ref:` traces in the Work Log",
            "remains unverified", "does not resolve caveats",
        ):
            self.assertIn(expected, clause)


if __name__ == "__main__":
    unittest.main()
