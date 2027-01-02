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


def test_agents_md_asks_for_all_steps_in_this_order() -> None:
    section = read("AGENTS.md").split("\n## Project Rules\n", 1)[1].split("\n## ", 1)[0]
    intro, steps = section.split("\n1. ", 1)
    files, specs = steps.split("\n2. ", 1)
    specs, write = specs.split("\n3. ", 1)
    assert "however small" in intro and "all three" in intro
    assert files.count("SKILL.md") == 4
    assert specs.startswith('Run `ls docs/adr; grep -rLE "^status: *cancelled" docs/specs --include="*.md"; cat .agentcortex/context/private/downstream-capabilities.yaml`')  # git does not list this file
    # docs/specs/spec-first.md: before this step existed, 0 of 20 products built with plain requests had a spec
    for clause in (
        "goes into the spec **before the code**",
        # docs/reviews/2026-12-23-slimmer-flow-trial.md: without it 16 of 30 plain requests allowed more than was asked
        "you settle with a default that allows no more than they say",
        "One topic has one spec",
        "says what holds now",
        "belongs in the same spec",
        "`(changed <date>: <why>)`",
        "search `docs/` and `README.md` for the old value",
        "not how the code does it",
        "point to it, do not repeat it",
        "It exists (`frozen`: ask first)",
        "(ADR or `frozen`: ask first)",
        "take out what is gone (a whole topic: `status: cancelled`, keep the file)",
        "not in records of the past (`*.log.md`, `docs/reviews/`, changelogs)",
        # without this bullet 6 of 6 products still carried every replaced line after five more changes
        "that an ADR or a newer `shipped` spec has already replaced: correct it in the same change",
        # without this exception the bullet reads as leave to change a frozen spec
        "do not only report it (a `frozen` spec or an ADR: report it, change nothing)",
        # spec-first.md AC-12. No examples in this bullet: they matched the trial and made its numbers too good
        "deletes, imports or bulk-changes saved data",
        "Take the rules of the specs you read one by one",
        "store the value it needs and test it on made-up data",
        "do not weaken it in the spec or hand the choice to the user",
        # without these words 3 of 10 sessions kept a hash of a customer who asked to be forgotten
        "keep no trace of a person who is to be forgotten, no code or hash either. Where a rule cannot be kept, say so",
        "mentions a decision or a wish for later: write it down in the same turn, with every value they gave",
        "one for the whole product: an ADR, one per topic",
        "a `Pending` row in `docs/specs/_product-backlog.md`; no such file: under `Later` in the spec",
        "under `/bootstrap` a `feature`, and always an `architecture-change`, first waits for the OK on its spec)",
        "build in the same turn",
        "the defaults you chose",
    ):
        assert clause in write, clause


def test_plain_work_is_committed_honestly_or_stopped() -> None:
    line = next(l for l in read("AGENTS.md").splitlines() if l.startswith("- **Asked to commit or ship work that has no Work Log**"))
    does, stops = line.split("Stop instead when", 1)
    for clause in ("a typed `/ship` runs its workflow", "do not open `ship.md`", "no log or receipt afterwards", "Run the tests", "for secrets", "set a fully built spec to `status: shipped`", '"commit it", like "ship it", approves its `draft`', "its row in `_product-backlog.md` to `Shipped`", "only this task's files", "in a new session: name the changed files you take for it", "`Phases not run: <list>`"):
        assert clause in does, clause
    for clause in ("a test fails", "something new for users has no spec", "has not seen its defaults", "passwords, login tokens, secrets or payment (`/review` first)"):
        assert clause in stops, clause


def test_a_plain_commit_does_not_write_the_state_file() -> None:
    text = read(".agent/rules/workflow-rules.md")
    allowed = text.split("**Non-ship SSoT write exceptions (exhaustive list)**", 1)[1].split("\n\n", 1)[0]
    assert "A commit without a Work Log" not in allowed and "index" not in allowed.lower()
    assert "index" not in next(l for l in read("AGENTS.md").splitlines() if l.startswith("- **Asked to commit"))
    assert "work without a Work Log: the commit rule in `AGENTS.md §Core Directives` (an `AGENTS.md` without that rule: `/ship`)" in read(".agent/workflows/routing.md")


def test_a_draft_waits_for_approval_in_the_full_flow() -> None:
    assert "(a) an `architecture-change` (under `/bootstrap` also a `feature`) spec needs approval" in read("AGENTS.md")
    assert "back to `status: draft` until approved" in read(".agent/workflows/spec.md")


def test_a_bug_fix_is_finished_without_breaking_other_readers() -> None:
    """spec_ref: docs/specs/remove-needless-stops.md AC-10. Longer wordings did worse in the trial."""
    line = re.search(r"(?m)^- \*\*Finish a bug fix\.\*\* .+$", read("AGENTS.md"))
    assert line, "AGENTS.md lost the bug-fix line"
    for part in ("about the reported problem", "your own fix, close that gap now and test it; do not offer it as a choice",
                 "Storing one more value is fine", "old files still load",
                 "every other reader of the file still works", "name them, leave them alone"):
        assert part in line[0], part
    assert len(line[0].encode()) <= 360
    for rel in (".agent/workflows/hotfix.md", ".agents/skills/systematic-debugging/SKILL.md"):
        assert "leaves no gap you can name" in read(rel), rel
    assert "a gap in your own bug fix belongs to it" in read(".agent/rules/engineering_guardrails.md")


@pytest.mark.parametrize("command", ["bootstrap", "hotfix"])
def test_a_task_start_does_not_ask_for_the_state_machine(command: str) -> None:
    """spec_ref: docs/specs/cheaper-task-start.md AC-9. 23 of 36 small tasks read 6.5 KB for nothing."""
    assert "state_machine" not in read(f".claude/commands/{command}.md")


def test_no_text_keeps_the_old_rule_text_beside_the_new_one() -> None:
    for rel in (".agent/workflows/bootstrap.md", ".agent/workflows/spec-intake.md", ".agent/workflows/spec.md", ".agent/rules/engineering_guardrails.md", ".agentcortex/templates/docs-readme.md", ".agentcortex/templates/adr-tech-stack.md", ".agent/workflows/adr.md", ".agent/workflows/app-init.md", ".agent/workflows/decide.md", ".agent/workflows/ship.md", "AGENTS.md"):
        text = flat(rel)
        for old in ("keep its text", "keeps its text", "Do NOT edit the old text", "append the changed AC", "immutable once accepted", "create superseding ADR", "new ADR that supersedes", "NEW ADR (next number)", "author/amend"):
            assert old.lower() not in text.lower(), f"{rel}: {old}"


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
        "`draft` or `shipped`, do it and name the AC",
        # Sonnet rewrote a decision of the board because a shipped AC may be changed
        "But an ADR, or an AC that records a decision (a board, a customer, the law, privacy), is not yours to change on the way: ask first and change nothing",
        "the later one wins: an AC marked `(changed <date>: …)`, a line under `## Amendments`, the newer spec",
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
        (".agent/workflows/bootstrap.md", ("their ACs bind this task", 'grep -rLE "^status: *cancelled" docs/specs', "not only the closest name", "No AC relaxes a gate")),
        (".agent/rules/engineering_guardrails.md", ("Its ACs are what users now rely on", "is not changed back", "code from before the task (Diff Base)", "or the task's own diff", "`status: cancelled`", "No AC relaxes a gate")),
        (".agent/workflows/spec-intake.md", ("add or change the ACs in place, `(changed <date>: <why>)`", "git keeps the old text", "back to `status: draft` until the new ACs are approved")),
        (".agent/workflows/plan.md", ("A covering `shipped` one: name it in the plan and keep its ACs", 'grep -rLE "^status: *cancelled" docs/specs')),
        (".agent/workflows/spec.md", ("one topic, one spec", "Keep the layers apart", "`(from the code, to confirm)`")),
        (".agent/workflows/adr.md", ("One topic has one ADR", "add a line under `## History`")),
        (".agent/workflows/govern-docs.md", ("Correcting an outdated value in place", "is not a rewrite")),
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
