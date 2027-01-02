"""Who reviews and what blocks. spec_ref: docs/specs/slimmer-flow.md Rules 6 to 8.

What the AI does with this text was measured in the trial of that spec; here only its parts are held.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / ".agent/workflows/review.md").read_text(encoding="utf-8")
# Since v1.12.0 what only a second reviewer needs stands in a file of its own (slimmer-flow-part-2.md Rule 1).
SECOND = (ROOT / ".agent/when/second-reviewer.md").read_text(encoding="utf-8")


def section(heading: str, text: str = TEXT) -> str:
    return text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def test_who_reviews() -> None:
    """The owner, 2026-12-23: a second agent for big changes or on request; it had spent what one /ship less saves."""
    who = section("Who Reviews")
    assert who.lstrip().startswith("You, by the sections below. Write `Reviewer: same session` in `## Review Feedback`, and say in the closing message that the review was your own.\n\n"
                                   "An `architecture-change`, or any change for which the user wants somebody other than you to review: a subagent that did not write the code, "
                                   "started with the prompt in `.agent/when/second-reviewer.md`.\n")
    start = section("Start the Reviewer", SECOND)
    assert start.lstrip().startswith("A subagent that did not write the code. Start a new one; one that already took part in `/implement` is not independent. "
                                     "Its prompt holds these lines and nothing else: no reasons why the code is as it is, nothing more from the Work Log.\n")
    prompt = start.split("```")[1]
    for line in ("Review a change you did not write. Read only: change no file, write no record, start no other agent.",
                 "Change: `git diff <Diff Base SHA>`, new files: <names | none>", "Spec: <path | none>",
                 "The user's words: <User request (verbatim), all of it>", "Classification: <tier>",
                 "Rules: `.agent/workflows/review.md` from `What Blocks` to `Self-Check Protocol`, and <the project's rule files for this kind of code | none>",
                 "Return: the Burden of Proof table; each finding with severity, file:line and what it breaks, or an input and its wrong result; the verdict."):
        assert line in prompt.splitlines(), line


def test_the_author_does_not_drop_a_finding_in_silence() -> None:
    assert ("Check each finding against the code; one you do not take stands with its reason in `## Review Feedback`. "
            "The records and the receipt you write yourself, with `Reviewer: subagent` there.") in section("Start the Reviewer", SECOND)


def test_the_rules_every_workflow_reads_say_so_too() -> None:
    """Haiku sessions of the trial wrote a review receipt without opening review.md, others went through eight rounds."""
    agents = (ROOT / ".agent/rules/workflow-rules.md").read_text(encoding="utf-8")
    assert ("Only an `architecture-change`, or a change for which the user wants somebody other than you to review, "
            "is reviewed by a subagent that did not write the code (`.agent/when/second-reviewer.md`): one look at the change, one by the same reviewer at your fixes, "
            "and one more only if nothing was missing but tests for rules of the spec. What still blocks then, you ask the user; their OK allows one more look, it is not a PASS.") in agents


def test_the_reviewer_reads_first_that_it_writes_nothing_and_starts_nobody() -> None:
    """`.claude/agents/acx-reviewer.md` sends it to the top of the file, where the records are written."""
    line = ("**Did another agent start you as its reviewer?** Write nothing, start no other agent and go straight to `What Blocks`; "
            "what stands before it is for the agent that started you.")
    assert TEXT.index(line) < TEXT.index("\n## ")


def test_a_tool_without_subagents_says_so() -> None:
    assert ("- **Your tool cannot start a subagent**: review it yourself, and say so.\n") in section("Start the Reviewer", SECOND)


def test_the_outside_signal_stays() -> None:
    assert ("- `architecture-change` and trust-boundary work: the review MUST add at least one external signal: WebFetch of authoritative "
            "published sources, `/ask-openrouter` to a different vendor, OR human review. ") in section("Who Reviews")


def test_what_blocks_in_each_round() -> None:
    assert ("A blocking finding also names what it breaks (a rule of the spec, the user's words, the design, a project or security rule), "
                 "or gives an input and its wrong result. \"Could be misused\" alone goes on the list and does not block.\n") in section("What Blocks")
    assert "The user's OK does not turn a NOT READY into a PASS, except for a row they accept as `[NEEDS_HUMAN]`." in section("What Blocks")
    rounds = section("The Second Round", SECOND)
    for part in ("- **Second round** with a subagent: the same one looks at the fixes and what they touch (cannot be reached again: a new one, with the findings of the first). "
                 "Something new outside them blocks only with an input and its wrong result, an unproven rule of the spec, or a CRITICAL or HIGH security finding.\n",
                 "- Only unproven rules are left after it: write a test for each and let the same reviewer look at these tests, once. All proven: the receipt is PASS.\n",
                 "- Still blocked then: ask the user, naming your default. Their OK says what to change next and allows one more look at it. "
                 "What it cannot do: `review.md §What Blocks`.\n"):
        assert part in rounds, part


def test_the_prompt_names_headings_that_exist() -> None:
    order = [TEXT.index(f"\n## {h}") for h in ("Who Reviews", "What Blocks", "Minimum Checks", "Security Scan", "Red Team Scan", "Burden of Proof Protocol", "Self-Check Protocol")]
    assert order == sorted(order)
