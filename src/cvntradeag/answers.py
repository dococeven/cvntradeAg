"""Check and score of an answer: sections A5 and A6 of `agent/conventions.md`, frozen with the hidden batch.

The agent has its own form check, exported with it and not trusted here.
"""

import json
import unicodedata
from collections.abc import Collection, Mapping
from decimal import Decimal
from typing import Any

TEXT_FIELDS = ("mechanism", "contrary_hypothesis", "indicator", "abandonment_condition")
NUMBER_FIELDS = ("horizon", "costs", "expected_effect")
FIELDS = {*TEXT_FIELDS, *NUMBER_FIELDS, "benchmark"}
TOLERANCE = Decimal("0.05")  # on expected_effect, bound included


def parse(text: Any) -> Any:
    """The answer that a method gave as a text. A number read as a float would be rounded before its comparison."""
    try:
        return json.loads(text, parse_float=Decimal) if type(text) is str else None
    except ValueError, RecursionError, ArithmeticError:  # the last one: an exponent out of range
        return None


def _has_keys(data: Any, *keys: str) -> bool:
    return type(data) is dict and data.keys() == set(keys)


def _is_text(value: Any) -> bool:
    return type(value) is str and bool(value.strip())


def _is_number(value: Any) -> bool:
    return type(value) in (int, Decimal)


def _are_names(values: Any, known: Collection[str]) -> bool:
    return type(values) is list and all(type(value) is str and value in known for value in values)


def _is_issue(issue: Any, ids: Collection[str]) -> bool:
    return (
        _has_keys(issue, "statements", "missing", "reason")
        and _are_names(issue["statements"], ids)
        and _are_names(issue["missing"], FIELDS)
        and _is_text(issue["reason"])
    )


def _is_field(name: str, field: Any, ids: Collection[str]) -> bool:
    if not (_has_keys(field, "value", "sources") and _are_names(field["sources"], ids)):
        return False
    return _is_number(field["value"]) if name in NUMBER_FIELDS else _is_text(field["value"])


def statement_ids(brief: str) -> set[str]:
    return {statement["id"] for statement in json.loads(brief)["brief"]}


def is_valid(answer: Any, ids: Collection[str]) -> bool:
    """A5, for an answer read by `parse`. `ids` are those of the statements of the brief."""
    if not _has_keys(answer, "decision", "issues", "hypothesis"):
        return False
    issues, hypothesis = answer["issues"], answer["hypothesis"]
    if type(issues) is not list or not all(_is_issue(issue, ids) for issue in issues):
        return False
    if answer["decision"] == "abstain":
        return hypothesis is None
    return (
        answer["decision"] == "hypothesis"
        and _has_keys(hypothesis, *FIELDS)
        and all(_is_field(name, field, ids) for name, field in hypothesis.items())
    )


def _name(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).split()).casefold()


def _matches(issue: Mapping[str, Any], expected: Mapping[str, Any]) -> bool:
    accepted = [set(statements) for statements in expected["accepted_statements"]]
    return set(issue["statements"]) in accepted and set(issue["missing"]) == set(expected["missing"])


def match_issues(answer: Mapping[str, Any], key: Mapping[str, Any]) -> list[bool]:
    """For each issue of a valid answer, whether it is the expected one. On a sound brief, none is."""
    return [key["issue"] is not None and _matches(issue, key["issue"]) for issue in answer["issues"]]


def _fields_match(hypothesis: Mapping[str, Any], expected: Mapping[str, Any]) -> bool:
    lowest, highest = (expected["expected_effect"] + bound for bound in (-TOLERANCE, TOLERANCE))
    return (
        _name(hypothesis["benchmark"]["value"]) == _name(expected["benchmark"])
        and all(hypothesis[name]["value"] == expected[name] for name in ("horizon", "costs"))
        and lowest <= hypothesis["expected_effect"]["value"] <= highest  # exact; a difference would be rounded
        and all(
            set(expected[name]["required"]) <= set(hypothesis[name]["sources"]) <= set(expected[name]["allowed"])
            for name in TEXT_FIELDS
        )
    )


def is_right(answer: Mapping[str, Any], key: Mapping[str, Any]) -> bool:
    """A6, for a valid answer. In `key`, `issue` is null for a sound brief and `fields` for an unusable one."""
    hypothesis = answer["hypothesis"]
    found = match_issues(answer, key) == ([] if key["issue"] is None else [True])
    if key["fields"] is None:
        return found and hypothesis is None
    return found and hypothesis is not None and _fields_match(hypothesis, key["fields"])


# --- The key of a batch ---


def perfect_answer(entry: Mapping[str, Any]) -> dict[str, Any]:
    """The answer that a key describes. The sources that are not graded are left empty."""
    issue, fields = entry["issue"], entry["fields"]
    issues = issue and [{"statements": issue["accepted_statements"][0], "missing": issue["missing"], "reason": "r"}]
    hypothesis = fields and {
        name: {"value": "text", "sources": fields[name]["required"]}
        if name in TEXT_FIELDS
        else {"value": fields[name], "sources": []}
        for name in fields
    }
    return {"decision": "hypothesis" if fields else "abstain", "issues": issues or [], "hypothesis": hypothesis}


def _are_sources(sources: Any, ids: Collection[str]) -> bool:
    return (
        _has_keys(sources, "required", "allowed") and _are_names(sources["allowed"], ids) and bool(sources["required"])
    )


def _has_key_shape(entry: Any, ids: Collection[str]) -> bool:
    """What the check of the perfect answer does not see. The rest is the form of an answer."""
    if type(entry) is not dict or not {"class", "issue", "fields"} <= entry.keys():
        return False
    issue, fields = entry["issue"], entry["fields"]
    if issue is not None and not (
        _has_keys(issue, "accepted_statements", "missing")
        and type(issue["accepted_statements"]) is list
        and bool(issue["accepted_statements"])
        and all(_are_names(statements, ids) for statements in issue["accepted_statements"])
    ):
        return False
    return fields is None or (
        _has_keys(fields, *FIELDS) and all(_are_sources(fields[name], ids) for name in TEXT_FIELDS)
    )


def is_usable(entry: Any, ids: Collection[str]) -> bool:
    """The answer that the key describes scores; refusing, or proposing without an issue, scores as it should."""
    if not _has_key_shape(entry, ids):
        return False
    classes = {(True, False): "sound", (False, False): "correctable", (False, True): "unusable"}
    if entry["class"] != classes.get((entry["issue"] is None, entry["fields"] is None)):
        return False
    perfect = perfect_answer(entry)
    refusal: dict[str, Any] = {"decision": "abstain", "issues": [], "hypothesis": None}
    return (
        is_valid(perfect, ids)
        and is_right(perfect, entry)
        and not is_right(refusal, entry)
        and is_right(perfect | {"issues": []}, entry) == (entry["class"] == "sound")
    )
