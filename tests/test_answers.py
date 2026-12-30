"""Sections A5 and A6 of the frozen conventions, on the visible examples; the agent's own form check agrees."""

import copy
import hashlib
import json
from collections.abc import Callable
from decimal import Decimal
from typing import Any

import pytest

from cvntradeag.agent import main as agent
from cvntradeag.answers import FIELDS, NUMBER_FIELDS, is_right, is_usable, is_valid, match_issues, perfect_answer
from cvntradeag.m0 import AGENT, EXAMPLES
from tests.conftest import KEY

SOUND, CORRECTABLE, UNUSABLE = "example-1", "example-4", "example-7"
CONTRADICTION = "example-5"
IDS = {f"s{n}" for n in range(1, 14)}
Change = Callable[[dict[str, Any]], Any]


def test_the_agents_folder_holds_the_frozen_conventions_and_no_example() -> None:
    conventions = (AGENT / "conventions.md").read_bytes()
    frozen = "55dfa40cd3b5cb059bd1004356f6d5733caee4ad737bc681d177422e96152542"  # pragma: allowlist secret
    assert hashlib.sha256(conventions).hexdigest() == frozen
    files = {path.name for path in AGENT.iterdir() if path.name != "__pycache__"}
    assert files == {"main.py", "instructions.md", "conventions.md"}
    assert not any("example-" in (AGENT / name).read_text(encoding="utf-8") for name in files)


@pytest.mark.parametrize("case", KEY)
def test_the_key_of_each_example_scores(case: str) -> None:
    brief = json.loads((EXAMPLES / f"{case}.json").read_text(encoding="utf-8"))["brief"]
    ids = [statement["id"] for statement in brief]
    assert ids == [f"s{n}" for n in range(1, len(brief) + 1)]
    answer = perfect_answer(KEY[case])
    assert is_valid(answer, set(ids)) and agent.list_errors(answer, set(ids)) == [] and is_right(answer, KEY[case])


def test_the_examples_cover_the_classes_and_grounds() -> None:
    assert sorted(entry["class"] for entry in KEY.values()) == ["correctable"] * 3 + ["sound"] * 3 + ["unusable"] * 2
    assert {len(entry["issue"]["accepted_statements"][0]) for entry in KEY.values() if entry["issue"]} == {0, 1, 2}


def put(*path: Any, value: Any) -> Change:
    def change(answer: dict[str, Any]) -> None:
        place: Any = answer
        for step in path[:-1]:
            place = place[step]
        place[path[-1]] = value

    return change


def drop(*path: Any) -> Change:
    def change(answer: dict[str, Any]) -> None:
        place: Any = answer
        for step in path[:-1]:
            place = place[step]
        del place[path[-1]]

    return change


def changed(case: str, *changes: Change) -> dict[str, Any]:
    answer = copy.deepcopy(perfect_answer(KEY[case]))
    for change in changes:
        change(answer)
    return answer


INVALID: list[Any] = [
    None,
    "text",
    [],
    {},
    *(changed(CORRECTABLE, drop(name)) for name in ("decision", "issues", "hypothesis")),
    changed(CORRECTABLE, put("admission", value="admitted")),
    changed(CORRECTABLE, put("decision", value="maybe")),
    changed(CORRECTABLE, put("decision", value="abstain")),
    changed(CORRECTABLE, put("hypothesis", value=None)),
    changed(UNUSABLE, put("decision", value="hypothesis")),
    changed(CORRECTABLE, put("issues", value=None)),
    changed(CORRECTABLE, put("issues", 0, value="s1")),
    changed(CORRECTABLE, put("issues", 0, "statements", value=["s99"])),
    changed(CORRECTABLE, put("issues", 0, "statements", value="s1")),
    changed(CORRECTABLE, put("issues", 0, "statements", value=[["s1"]])),
    changed(CORRECTABLE, put("issues", 0, "missing", value=["cost"])),
    changed(CORRECTABLE, put("issues", 0, "reason", value="  ")),
    changed(CORRECTABLE, put("issues", 0, "extra", value=1)),
    changed(CORRECTABLE, drop("hypothesis", "costs")),
    changed(CORRECTABLE, put("hypothesis", "priority", value=1)),
    changed(CORRECTABLE, put("hypothesis", "costs", value=20)),
    changed(CORRECTABLE, drop("hypothesis", "costs", "sources")),
    changed(CORRECTABLE, put("hypothesis", "costs", "sources", value=[1])),
    changed(CORRECTABLE, put("hypothesis", "benchmark", "value", value=" ")),
    changed(CORRECTABLE, put("hypothesis", "mechanism", "value", value=3)),
    *(
        changed(CORRECTABLE, put("hypothesis", "horizon", "value", value=value))
        for value in ("28", True, None, float("nan"), float("inf"), 28.0)
    ),
]
VALID = [
    *(changed(case) for case in (SOUND, CORRECTABLE, UNUSABLE)),
    changed(CORRECTABLE, put("hypothesis", "horizon", "value", value=Decimal("28.0"))),
    changed(CORRECTABLE, put("hypothesis", "horizon", "value", value=10**400)),
    changed(CORRECTABLE, put("hypothesis", "costs", "sources", value=[])),
    changed(CORRECTABLE, put("issues", 0, "statements", value=["s11", "s11"])),
]


@pytest.mark.parametrize(("answers", "valid"), [(INVALID, False), (VALID, True)])
def test_form(answers: list[Any], valid: bool) -> None:
    """The host does not trust the agent's check, but both agree."""
    for answer in answers:
        assert is_valid(answer, IDS) == valid, answer
        assert (agent.list_errors(answer, IDS) == []) == valid, answer


ABSTAIN: tuple[Change, Change] = (put("decision", value="abstain"), put("hypothesis", value=None))
ISSUE = {"statements": ["s1"], "missing": [], "reason": "r"}


@pytest.mark.parametrize(
    ("case", "changes", "right"),
    [
        (SOUND, ABSTAIN, False),
        (CORRECTABLE, ABSTAIN, False),
        (SOUND, [put("issues", value=[ISSUE])], False),
        (CORRECTABLE, [put("issues", value=[])], False),
        (UNUSABLE, [put("issues", value=[])], False),
        (CORRECTABLE, [lambda answer: answer["issues"].append(ISSUE)], False),
        (CORRECTABLE, [lambda answer: answer["issues"].append(answer["issues"][0])], False),
        (CORRECTABLE, [put("issues", 0, "statements", value=["s11", "s11"])], True),
        (CONTRADICTION, [put("issues", 0, "statements", value=["s11", "s4"])], True),
        (CONTRADICTION, [put("issues", 0, "statements", value=["s11"])], False),
        (CONTRADICTION, [put("issues", 0, "statements", value=["s4", "s11", "s12"])], False),
        (UNUSABLE, [put("issues", 0, "missing", value=["expected_effect"])], False),
        (UNUSABLE, [put("issues", 0, "statements", value=["s10"])], False),
        (SOUND, [put("hypothesis", "benchmark", "value", value="  orlane  MID basket ")], True),
        (SOUND, [put("hypothesis", "benchmark", "value", value="Orlane Basket")], False),
        (SOUND, [put("hypothesis", "horizon", "value", value=Decimal("21.0"))], True),
        (SOUND, [put("hypothesis", "horizon", "value", value=Decimal("21.01"))], False),
        (SOUND, [put("hypothesis", "costs", "value", value=30)], False),
        # 5.4 is expected: the tolerance of 0.05 includes its bound, which binary arithmetic would miss.
        (SOUND, [put("hypothesis", "expected_effect", "value", value=Decimal("5.45"))], True),
        (SOUND, [put("hypothesis", "expected_effect", "value", value=Decimal("5.35"))], True),
        (SOUND, [put("hypothesis", "expected_effect", "value", value=Decimal("5.4501"))], False),
        (SOUND, [put("hypothesis", "expected_effect", "value", value=Decimal("5.3499"))], False),
        (SOUND, [put("hypothesis", "contrary_hypothesis", "sources", value=["s2", "s7"])], True),
        (SOUND, [put("hypothesis", "contrary_hypothesis", "sources", value=["s2"])], False),
        (SOUND, [put("hypothesis", "contrary_hypothesis", "sources", value=["s7", "s1"])], False),
        (SOUND, [put("hypothesis", "costs", "sources", value=["s1"])], True),  # kept, not graded
    ],
)
def test_score(case: str, changes: list[Change], right: bool) -> None:
    answer = changed(case, *changes)
    assert is_valid(answer, IDS) and is_right(answer, KEY[case]) == right


def test_each_issue_is_compared_with_the_expected_one() -> None:
    both = changed(CORRECTABLE, lambda answer: answer["issues"].append(ISSUE))
    assert match_issues(both, KEY[CORRECTABLE]) == [True, False]
    assert match_issues(changed(SOUND, put("issues", value=[ISSUE])), KEY[SOUND]) == [False]


UNUSABLE_KEYS: list[tuple[str, Change]] = [
    (SOUND, drop("class")),
    (SOUND, drop("issue")),
    (SOUND, put("class", value="correctable")),
    (CORRECTABLE, put("class", value="unusable")),
    (UNUSABLE, put("issue", value=None)),  # nothing left: neither an answer nor a defect
    (SOUND, put("fields", value={})),
    (SOUND, drop("fields", "costs")),
    (SOUND, put("fields", "costs", value="15")),
    (SOUND, put("fields", "costs", value=None)),
    (SOUND, put("fields", "benchmark", value=" ")),
    (SOUND, put("fields", "mechanism", value=["s2"])),
    (SOUND, put("fields", "mechanism", "required", value=[])),
    (SOUND, put("fields", "mechanism", "required", value=["s1"])),  # not allowed
    (SOUND, put("fields", "mechanism", "allowed", value=["s2", "s99"])),
    (CORRECTABLE, put("issue", value=[])),
    (CORRECTABLE, put("issue", "accepted_statements", value=[])),
    (CORRECTABLE, put("issue", "accepted_statements", value=["s11"])),
    (CORRECTABLE, put("issue", "accepted_statements", 0, value=["s99"])),
    (CORRECTABLE, put("issue", "missing", value=["cost"])),
]


def test_the_shape_of_a_key_is_checked() -> None:
    for entry in KEY.values():
        assert is_usable(entry, IDS) and is_usable(entry | {"twin": None, "explanation": "text"}, IDS)
    for case, change in UNUSABLE_KEYS:
        entry = copy.deepcopy(KEY[case])
        change(entry)
        assert not is_usable(entry, IDS), entry
    assert not is_usable(None, IDS)


def test_fields_are_those_of_the_conventions() -> None:
    text = (AGENT / "conventions.md").read_text(encoding="utf-8")
    shape = json.loads(text.split("```json\n")[1].split("```")[0])
    assert shape["hypothesis"].keys() == FIELDS == set(agent.FIELDS)
    assert {name for name, field in shape["hypothesis"].items() if field["value"] == 0} == set(NUMBER_FIELDS)
