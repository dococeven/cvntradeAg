"""The loop of method C, with scripted replies."""

import json
from typing import Any

import pytest

from cvntradeag.agent import main as agent
from cvntradeag.answers import perfect_answer
from cvntradeag.m0 import EXAMPLES
from tests.conftest import KEY, as_text

BRIEF = (EXAMPLES / "example-1.json").read_text(encoding="utf-8")
GOOD = perfect_answer(KEY["example-1"])
OTHER = GOOD | {"issues": [{"statements": ["s12"], "missing": [], "reason": "r"}]}
REWORDED = json.loads(as_text(GOOD).replace('"text"', '"other words"'))
ADMITTED = GOOD | {"admission": "admitted"}
REFUSED = None


def solve(*replies: Any) -> tuple[Any, list[str]]:
    """The result and the tasks asked. A reply that is not a text is sent as JSON."""
    prompts: list[str] = []
    script = iter(replies)

    def ask(prompt: str) -> str | None:
        prompts.append(prompt)
        reply = next(script)
        return reply if reply is None or isinstance(reply, str) else as_text(reply)

    result = agent.solve(BRIEF, ask)
    assert next(script, "used") == "used"
    tasks = {
        agent.compose(task, "").partition("# Task\n\n")[2][:40]: task for task in ("Draft", "Verification", "Repair")
    }
    return result, [tasks[prompt.partition("# Task\n\n")[2][:40]] for prompt in prompts]


@pytest.mark.parametrize(
    ("replies", "result", "tasks"),
    [
        ([GOOD, GOOD], GOOD, ["Draft", "Verification"]),
        ([GOOD, REWORDED], REWORDED, ["Draft", "Verification"]),  # the wording is not graded
        ([OTHER, GOOD, GOOD], GOOD, ["Draft", "Verification", "Verification"]),
        ([OTHER, GOOD, OTHER, GOOD], GOOD, ["Draft", *["Verification"] * 3]),
        (["no JSON", GOOD, GOOD], GOOD, ["Draft", "Repair", "Verification"]),
        ([GOOD, ADMITTED, GOOD], GOOD, ["Draft", "Verification", "Repair"]),
        ([f"Here it is:\n```json\n{as_text(GOOD)}\n```", GOOD], GOOD, ["Draft", "Verification"]),
        ([OTHER, REFUSED], OTHER, ["Draft", "Verification"]),
        ([GOOD, "{", REFUSED], GOOD, ["Draft", "Verification", "Repair"]),
        (["{", "[" * 100_000, "{}", "last"], "last", ["Draft", *["Repair"] * 3]),
        ([REFUSED], None, ["Draft"]),
    ],
)
def test_loop(replies: list[Any], result: Any, tasks: list[str]) -> None:
    expected = result if result is None or isinstance(result, str) else as_text(result)
    assert solve(*replies) == (expected, tasks)


NAMED, EFFECT = (as_text(GOOD).replace(*change) for change in (('"Orlane', '"Caf\u00e9 Orlane'), ("5.4", "5.45")))


@pytest.mark.parametrize(
    ("first", "second", "calls"),
    [
        (NAMED, NAMED.replace("\u00e9", "e\u0301"), 2),  # the same name in the form NFC, as in A6
        (NAMED, NAMED.replace("\u00e9", "e"), 3),
        (EFFECT, EFFECT.replace("5.45", "5.450"), 2),
        (EFFECT, EFFECT.replace("5.45", "5.4500000000000001"), 3),  # the same number once read as a float
    ],
)
def test_agreement_is_that_of_the_conventions(first: str, second: str, calls: int) -> None:
    assert first != second
    result, tasks = solve(first, second, *[second] * (calls - 2))
    assert (result, len(tasks)) == (second, calls)


def test_a_prompt_is_self_contained() -> None:
    prompt = agent.compose("Repair", BRIEF, ("Answer", "ANSWER"), ("Errors", "ERRORS"))
    conventions = (agent.FOLDER / "conventions.md").read_text(encoding="utf-8").strip()
    assert prompt.startswith(conventions) and BRIEF in prompt and prompt.endswith("# Errors\n\nERRORS")
    assert "## Verification" not in prompt


@pytest.mark.parametrize("effect", ["5.45", "5.4500000000000001", "1e999"])
def test_the_verification_shows_the_exact_number(effect: str) -> None:
    prompts: list[str] = []

    def ask(prompt: str) -> str:
        prompts.append(prompt)
        return EFFECT.replace("5.45", effect)

    agent.solve(BRIEF, ask)
    assert len(prompts) == 2 and f'"value": {effect},' in prompts[1]
