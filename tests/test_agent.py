"""The loop of method C, with scripted replies."""

import json
from typing import Any

import pytest

from cvntradeag.agent import main as agent
from cvntradeag.m0 import EXAMPLES
from tests.conftest import perfect_answer

BRIEF = (EXAMPLES / "example-1.json").read_text(encoding="utf-8")
KEY = json.loads((EXAMPLES / "answers.json").read_text(encoding="utf-8"))["cases"]
GOOD = perfect_answer(KEY["example-1"])
OTHER = GOOD | {"issues": [{"statements": ["s12"], "missing": [], "reason": "r"}]}
REWORDED = json.loads(json.dumps(GOOD).replace('"text"', '"other words"'))
ADMITTED = GOOD | {"admission": "admitted"}
REFUSED = None


def solve(*replies: Any) -> tuple[Any, list[str]]:
    """The result and the tasks asked. A reply that is not a text is sent as JSON."""
    prompts: list[str] = []
    script = iter(replies)

    def ask(prompt: str) -> str | None:
        prompts.append(prompt)
        reply = next(script)
        return reply if reply is None or isinstance(reply, str) else json.dumps(reply)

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
        ([f"Here it is:\n```json\n{json.dumps(GOOD)}\n```", GOOD], GOOD, ["Draft", "Verification"]),
        ([OTHER, REFUSED], OTHER, ["Draft", "Verification"]),
        ([GOOD, "{", REFUSED], GOOD, ["Draft", "Verification", "Repair"]),
        (["{", "[" * 100_000, "{}", "last"], "last", ["Draft", *["Repair"] * 3]),
        ([REFUSED], None, ["Draft"]),
    ],
)
def test_loop(replies: list[Any], result: Any, tasks: list[str]) -> None:
    assert solve(*replies) == (result, tasks)


def test_a_prompt_is_self_contained() -> None:
    prompt = agent.compose("Repair", BRIEF, ("Answer", "ANSWER"), ("Errors", "ERRORS"))
    conventions = (agent.FOLDER / "conventions.md").read_text(encoding="utf-8").strip()
    assert prompt.startswith(conventions) and BRIEF in prompt and prompt.endswith("# Errors\n\nERRORS")
    assert "## Verification" not in prompt
