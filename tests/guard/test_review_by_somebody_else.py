"""Who reviews and what blocks. spec_ref: docs/specs/slimmer-flow.md Rules 6 to 8.

What the AI does with this text was measured in the trial of that spec; here only its parts are held.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / ".agent/workflows/review.md").read_text(encoding="utf-8")


def section(heading: str) -> str:
    return TEXT.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def test_the_reviewer_did_not_write_the_code() -> None:
    who = section("Who Reviews")
    assert who.lstrip().startswith("A `feature`, `architecture-change` or `hotfix` for which the user typed a command, in this session or an earlier one (`/bootstrap`, `/review`, `/ship`, …): "
                                   "a subagent that did not write the code. "
                                   "Start a new one; one that already took part in `/implement` is not independent. "
                                   "Its prompt holds these lines and nothing else: no reasons why the code is as it is, nothing more from the Work Log.\n")
    prompt = who.split("```")[1]
    for line in ("Review a change you did not write. Read only: change no file, write no record, start no other agent.",
                 "Change: `git diff <Diff Base SHA>`, new files: <names | none>", "Spec: <path | none>",
                 "The user's words: <User request (verbatim), all of it>", "Classification: <tier>",
                 "Rules: `.agent/workflows/review.md` from `What Blocks` to `Self-Check Protocol`, and <the project's rule files for this kind of code | none>",
                 "Return: the Burden of Proof table; each finding with severity, file:line and what it breaks, or an input and its wrong result; the verdict."):
        assert line in prompt.splitlines(), line


def test_a_plain_request_starts_no_reviewer() -> None:
    """The spec leaves plain requests as they are. Without this Sonnet started a reviewer for them too, at nearly twice the price."""
    assert "\n- `quick-win`, or a plain request without any command: your own review is enough.\n" in section("Who Reviews")


def test_the_author_does_not_drop_a_finding_in_silence() -> None:
    assert ("Check each finding against the code; one you do not take stands with its reason in `## Review Feedback`. "
            "The records and the receipt you write yourself, with `Reviewer: subagent` there.") in section("Who Reviews")


def test_the_file_everybody_reads_says_so_too() -> None:
    """Haiku sessions of the trial wrote a review receipt without opening review.md, later ones went through up to eight rounds."""
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "If the user typed a command for the task (`/bootstrap`, `/review`, `/ship`, …), the review of a `feature`, `architecture-change` or `hotfix` is done by a subagent that did not write the code (`review.md §Who Reviews`): one look at the change, one by the same reviewer at your fixes, and one more only if nothing was missing but tests for rules of the spec. What still blocks then, you ask the user; their OK allows one more look, it is not a PASS." in agents


def test_the_reviewer_reads_first_that_it_writes_nothing_and_starts_nobody() -> None:
    """`.claude/agents/acx-reviewer.md` sends it to the top of the file, where the records are written."""
    line = ("**Did another agent start you as its reviewer?** Write nothing, start no other agent and go straight to `What Blocks`; "
            "what stands before it is for the agent that started you.")
    assert TEXT.index(line) < TEXT.index("\n## ")


def test_a_tool_without_subagents_says_so() -> None:
    assert ("- **Your tool cannot start a subagent**: review it yourself by the same rules, and write `Reviewer: same session` "
            "in `## Review Feedback` and in the closing message.\n") in section("Who Reviews")


def test_the_outside_signal_stays() -> None:
    assert ("- `architecture-change` and trust-boundary work: the review MUST add at least one external signal: WebFetch of authoritative "
            "published sources, `/ask-openrouter` to a different vendor, OR human review. ") in section("Who Reviews")


def test_what_blocks_in_each_round() -> None:
    blocks = section("What Blocks")
    for part in ("A blocking finding also names what it breaks (a rule of the spec, the user's words, the design, a project or security rule), "
                 "or gives an input and its wrong result. \"Could be misused\" alone goes on the list and does not block.\n",
                 "- **Second round**: the same reviewer looks at the fixes and what they touch (cannot be reached again: a new one, with the findings of the first). "
                 "Something new outside them blocks only with an input and its wrong result, an unproven rule of the spec, or a CRITICAL or HIGH security finding.\n",
                 "- Only unproven rules are left after it: write a test for each and let the same reviewer look at these tests, once. All proven: the receipt is PASS.\n",
                 "- Still blocked then: ask the user, naming your default. Their OK says what to change next and allows one more look at it; "
                 "it does not turn a NOT READY into a PASS, except for a row they accept as `[NEEDS_HUMAN]`.\n"):
        assert part in blocks, part


def test_the_prompt_names_headings_that_exist() -> None:
    order = [TEXT.index(f"\n## {h}") for h in ("Who Reviews", "What Blocks", "Minimum Checks", "Security Scan", "Red Team Scan", "Burden of Proof Protocol", "Self-Check Protocol")]
    assert order == sorted(order)
