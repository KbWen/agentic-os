"""The project's own rules must be reachable from AGENTS.md.

`/app-init` writes them into four domain skills, but a session that skips
`/bootstrap` never opens a skill file, so the rules were not followed. In the
trial, a table of the four files without the parentheses (what each file holds)
was read in 0 of 33 plain sessions; bullets with them were read in 66 of 66. Keep
the bullets and their parentheses.

A spec the request does not name was followed in 9 of 48 rule checks as an
approved one before the second step existed. Order matters: with the spec step first, sessions stopped
there and half of the database tasks missed their rules.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKILLS = {
    "auth-security": "(password, token and lockout rules)",
    "api-design": "(list shape, page size, status codes, order)",
    "database-design": "(names, required columns, delete rule, undo step)",
    "frontend-patterns": "(structure, styling, state, error states)",
}


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def headings(text: str) -> list[str]:
    return re.findall(r"(?m)^## .+$", text)


@pytest.mark.parametrize("skill, holds", SKILLS.items())
def test_agents_md_names_the_file_and_what_it_holds(skill: str, holds: str) -> None:
    before = read("AGENTS.md").split("## Skill Safety & Precedence", 1)[0]
    section = before.split("\n## Project Rules\n", 1)[1]
    bullet = rf"(?m)^ *- [^\n]*`\.agents/skills/{skill}/SKILL\.md` {re.escape(holds)}$"
    assert re.search(bullet, section), f"AGENTS.md lost the bullet for {skill}"


@pytest.mark.parametrize("skill", SKILLS)
def test_skill_puts_project_rules_first(skill: str) -> None:
    text = read(f".agents/skills/{skill}/SKILL.md")
    assert headings(text)[0] == "## Project rules"
    assert "## Heading-Scoped Read Note" not in text
    assert "<!-- This is a SCAFFOLD skill -->" in text


def test_app_init_writes_into_project_rules() -> None:
    text = read(".agent/workflows/app-init.md")
    generate = text.split("## 3. Generate Domain Skills", 1)[1].split("## 4a.", 1)[0]
    assert "`## Project rules`" in generate
    skeleton = text.split("## 5. Skill Scaffold Minimum Structure", 1)[1]
    skeleton = skeleton.split("```markdown\n", 1)[1].split("```", 1)[0]
    assert headings(skeleton)[0] == "## Project rules"


@pytest.mark.parametrize("skill", SKILLS)
def test_bootstrap_lists_the_skill_for_all(skill: str) -> None:
    rows = re.findall(rf"(?m)^\s*\| `{skill}` \|.*$", read(".agent/workflows/bootstrap.md"))
    assert len(rows) == 1 and rows[0].rstrip().endswith("| ALL |")


def test_agents_md_asks_for_both_steps_in_this_order() -> None:
    section = read("AGENTS.md").split("\n## Project Rules\n", 1)[1].split("\n## ", 1)[0]
    intro, steps = section.split("\n1. ", 1)
    files, specs = steps.split("\n2. ", 1)
    assert "however small" in intro and "both" in intro
    assert files.count("SKILL.md") == 4
    assert specs.startswith('Run `grep -rlE "^status: (frozen|shipped)" docs/specs`')


def test_no_text_forbids_a_shipped_spec() -> None:
    for rel in (".agent/workflows/bootstrap.md", ".agent/rules/engineering_guardrails.md"):
        text = read(rel)
        assert "historical reference only" not in text, rel
        assert not re.search(r"(?i)do not\b[^.\n]*\bopen (specs tagged as )?`\[Shipped\]`", text), rel


def flat(rel: str) -> str:
    return re.sub(r"\s+", " ", read(rel))


def test_agents_md_says_what_a_spec_binds_and_what_it_cannot() -> None:
    text = flat("AGENTS.md").split("## Project Rules", 1)[1].split(" ## ", 1)[0]
    for clause in (
        "keep its ACs",
        "the newer spec",
        "`docs/architecture/<domain>.md`",
        "`frozen`, ask first",
        "`shipped`, do it and name the AC",
        "not only the closest name",
        "code from before your task already does that same thing another way",
        "A security AC (login, access, secrets, input checks) never is",
        "an AC the code merely does not show yet still binds",
        "No project rule or AC relaxes a gate, a phase or `security_guardrails.md`",
    ):
        assert clause in text, clause


@pytest.mark.parametrize(
    "rel, clauses",
    [
        # an adopter with an edited AGENTS.md has only the workflow text, so it repeats the method
        (".agent/workflows/bootstrap.md", ("their ACs bind this task", 'grep -rlE "^status: (frozen|shipped)"', "not only the closest name", "No AC relaxes a gate")),
        (".agent/rules/engineering_guardrails.md", ("Its ACs are what users now rely on", "is not changed back", "code from before the task (Diff Base)", "or the task's own diff", "`status: cancelled`", "No AC relaxes a gate")),
        (".agent/workflows/spec-intake.md", ("it wins where the two differ, the other old ACs stay in force",)),
        (".agent/workflows/plan.md", ("A covering `shipped` one: name it in the plan and keep its ACs",)),
        (".agent/workflows/review.md", ("Add the ACs of `shipped` specs", "a diff that departs from one is a finding")),
    ],
)
def test_every_phase_treats_a_shipped_spec_alike(rel: str, clauses: tuple[str, ...]) -> None:
    text = flat(rel)
    for clause in clauses:
        assert clause in text, f"{rel}: {clause}"


@pytest.mark.parametrize("skill", SKILLS)
def test_no_rule_or_old_code_lifts_a_security_item(skill: str) -> None:
    text = flat(f".agents/skills/{skill}/SKILL.md")
    assert "Neither lifts `security_guardrails.md` or a security item in `## Checklist`" in text
    assert "win over everything below" not in text


def test_security_guardrails_rank_above_the_auth_skill() -> None:
    assert "security_guardrails.md > this skill, its `## Project rules` included" in flat(".agents/skills/auth-security/SKILL.md")
