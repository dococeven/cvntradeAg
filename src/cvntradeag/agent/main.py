"""Method C of M0: turns a brief into a hypothesis or a justified refusal, and verifies its own answer.

Runs alone in the bench's container: standard library only, and no import from the package. It reads
its two Markdown files and one brief, and speaks to the bench by lines of JSON.
"""

import json
import re
import sys
import unicodedata
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import Any

CALLS = 4
OUTPUT_TOKENS = 8000  # per call, thinking included
FOLDER = Path(__file__).parent
TEXTS = ("mechanism", "contrary_hypothesis", "indicator", "abandonment_condition")
NUMBERS = ("horizon", "costs", "expected_effect")
FIELDS = (*TEXTS, *NUMBERS, "benchmark")


def compose(task: str, brief: str, *parts: tuple[str, str]) -> str:
    """A self-contained prompt: conventions, the section `task` of the instructions, the brief, then `parts`."""
    sections = re.split(r"^## (.+)\n", (FOLDER / "instructions.md").read_text(encoding="utf-8"), flags=re.MULTILINE)
    conventions = (FOLDER / "conventions.md").read_text(encoding="utf-8")
    blocks = [("Task", sections[sections.index(task) + 1].strip()), ("Brief", brief), *parts]
    return "\n\n".join([conventions.strip(), *(f"# {title}\n\n{text}" for title, text in blocks)])


def list_errors(answer: Any, ids: set[str]) -> list[str]:
    """Section A5 of the conventions: the form only. No rule of the domain is checked in code."""
    if not isinstance(answer, dict) or answer.keys() != {"decision", "issues", "hypothesis"}:
        return ["the answer must be one JSON object with exactly the keys decision, issues and hypothesis"]
    errors = []
    issues, hypothesis = answer["issues"], answer["hypothesis"]
    if not isinstance(issues, list):
        errors.append("issues must be a list")
    else:
        errors += [error for issue in issues for error in _issue_errors(issue, ids)]
    if answer["decision"] == "abstain":
        if hypothesis is not None:
            errors.append("hypothesis must be null when the decision is abstain")
    elif answer["decision"] != "hypothesis":
        errors.append("decision must be hypothesis or abstain")
    elif not isinstance(hypothesis, dict) or hypothesis.keys() != set(FIELDS):
        errors.append(f"hypothesis must be an object with exactly the keys {', '.join(FIELDS)}")
    else:
        errors += [error for name in FIELDS for error in _field_errors(name, hypothesis[name], ids)]
    return errors


def _list_error(place: str, values: Any, known: set[str]) -> list[str]:
    if isinstance(values, list) and all(isinstance(value, str) and value in known for value in values):
        return []
    return [f"{place} must be a list of names among: {', '.join(sorted(known))}"]


def _text_error(place: str, value: Any) -> list[str]:
    return [] if isinstance(value, str) and value.strip() else [f"{place} must be a text that is not empty"]


def _issue_errors(issue: Any, ids: set[str]) -> list[str]:
    if not isinstance(issue, dict) or issue.keys() != {"statements", "missing", "reason"}:
        return ["each issue must be an object with exactly the keys statements, missing and reason"]
    return [
        *_list_error("statements of an issue", issue["statements"], ids),
        *_list_error("missing of an issue", issue["missing"], set(FIELDS)),
        *_text_error("reason of an issue", issue["reason"]),
    ]


def _field_errors(name: str, field: Any, ids: set[str]) -> list[str]:
    if not isinstance(field, dict) or field.keys() != {"value", "sources"}:
        return [f"{name} must be an object with exactly the keys value and sources"]
    errors = _list_error(f"sources of {name}", field["sources"], ids)
    value = field["value"]
    if name not in NUMBERS:
        return errors + _text_error(f"value of {name}", value)
    if type(value) not in (int, Decimal):
        errors.append(f"value of {name} must be a finite number")
    return errors


def parse(text: str) -> tuple[Any, str]:
    """The JSON object of a reply, without a fence or a sentence around it, and its text. No number is rounded."""
    try:
        part = text[text.index("{") : text.rindex("}") + 1]
        return json.loads(part, parse_float=Decimal), part
    except ValueError, RecursionError, ArithmeticError:  # the last one: an exponent out of range
        return None, text


def graded(answer: dict[str, Any]) -> Any:
    """The parts that the conventions grade, in a form that can be compared."""
    issues = sorted((sorted(set(i["statements"])), sorted(set(i["missing"]))) for i in answer["issues"])
    hypothesis = answer["hypothesis"]
    if hypothesis is None:
        return issues, None
    values = [hypothesis[name]["value"] for name in NUMBERS]
    sources = [sorted(set(hypothesis[name]["sources"])) for name in TEXTS]
    benchmark = " ".join(unicodedata.normalize("NFC", hypothesis["benchmark"]["value"]).split()).casefold()
    return issues, (benchmark, values, sources)


def solve(brief: str, ask: Callable[[str], str | None]) -> str | None:
    """Draft, then verify until two successive valid answers agree. `ask` returns None when the bench refuses.

    The result is the text of the answer, as the model wrote it.
    """
    ids = {statement["id"] for statement in json.loads(brief)["brief"]}
    prompt = compose("Draft", brief)
    valid: dict[str, Any] | None = None
    result: str | None = None
    for _ in range(CALLS):
        reply = ask(prompt)
        if reply is None:
            break
        answer, text = parse(reply)
        errors = list_errors(answer, ids)
        if errors:
            result = reply if valid is None else result
            prompt = compose(
                "Repair", brief, ("Answer", reply), ("Errors", "\n".join(f"- {error}" for error in errors))
            )
            continue
        agreed = valid is not None and graded(valid) == graded(answer)
        valid, result = answer, text
        if agreed:
            break
        shown = json.dumps(answer, ensure_ascii=False, indent=1, default=float)
        if parse(shown)[0] != answer:  # a float has rounded a number
            shown = text
        prompt = compose("Verification", brief, ("Answer", shown))
    return result


def _exchange(message: dict[str, Any]) -> dict[str, Any]:
    sys.stdout.write(json.dumps(message) + "\n")
    sys.stdout.flush()
    reply: dict[str, Any] = json.loads(sys.stdin.readline())
    return reply


def _ask(prompt: str) -> str | None:
    reply = _exchange({"type": "model", "prompt": prompt, "max_output_tokens": OUTPUT_TOKENS})
    return reply["text"] if reply["type"] == "reply" else None


if __name__ == "__main__":
    case = json.loads(sys.stdin.readline())["content"]
    sys.stdout.write(json.dumps({"type": "result", "output": solve(case, _ask)}) + "\n")
