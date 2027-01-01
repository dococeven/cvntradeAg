"""The three methods of M1b: one call, independent calls, and an agent that reads the report of each trial.

Runs alone in the bench's container: standard library only, and no import from the package. It reads its
instructions, the name of the method and one brief, and speaks to the bench by lines of JSON.
"""

import json
import re
import sys
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import Any

CALLS = 4
OUTPUT_TOKENS = 32_000  # of an attempt, thinking included; the same total for the three methods
MAX_PROPOSALS = 8
CHOICES: dict[str, tuple[str | int, ...]] = {
    "signal": ("S1", "S2", "S3", "S4", "S5", "S6"),
    "holding_days": (1, 3, 7, 14, 30),
    "segment": ("large", "middle", "small", "all"),
    "regime": ("calm", "turbulent", "all"),
}
FIELDS = {*CHOICES, "expected_effect", "reason"}
NOT_A_LIST = {"note": "The answer of this round did not have the required form. Nothing was tried."}

Proposal = dict[str, Any]
Ask = Callable[[str, int], dict[str, Any]]
Try = Callable[[list[Proposal]], dict[str, Any]]


def compose(method: str, brief: str, reports: list[dict[str, Any]]) -> str:
    """The same text for the three methods, except the section named after the method and the reports."""
    text = (Path(__file__).parent / "instructions.md").read_text(encoding="utf-8")
    sections = re.split(r"^## (.+)\n", text, flags=re.MULTILINE)

    def section(name: str) -> str:
        return sections[sections.index(name) + 1].strip()

    blocks = [("Rules", section("Rules")), ("This market", brief), ("Your list", section(method))]
    if reports:
        lines = (json.dumps(report, separators=(",", ":")) for report in reports)
        blocks.append(("Reports", "\n".join(f"Round {number}: {line}" for number, line in enumerate(lines, 1))))
    return "\n\n".join(f"# {title}\n\n{content}" for title, content in [*blocks, ("Answer", section("Answer"))])


def _is_proposal(one: Any) -> bool:
    if not isinstance(one, dict) or one.keys() != FIELDS:
        return False
    if any(type(one[name]) is not type(known[0]) or one[name] not in known for name, known in CHOICES.items()):
        return False
    effect, reason = one["expected_effect"], one["reason"]
    if type(effect) not in (int, Decimal) or not -1000 <= effect <= 1000:  # a NaN or an infinity is a `float`
        return False
    return isinstance(reason, str) and bool(reason.strip())


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    if len({name for name, _ in pairs}) != len(pairs):
        raise ValueError
    return dict(pairs)


def read_list(text: str) -> list[Proposal]:
    """The proposals of a whole answer, without their reasons. Empty if anything in it is not as asked.

    An expected effect goes on as a text, with every digit of the answer: rounded, it could cross a limit of the judge.
    """
    try:
        answer = json.loads(text, object_pairs_hook=_unique, parse_float=Decimal)
    except ValueError, ArithmeticError, RecursionError:  # the second one: an exponent beyond any decimal
        return []
    if not isinstance(answer, dict) or answer.keys() != {"proposals"} or not isinstance(answer["proposals"], list):
        return []
    proposals = answer["proposals"]
    if not 1 <= len(proposals) <= MAX_PROPOSALS or not all(map(_is_proposal, proposals)):
        return []
    return [
        {**{name: one[name] for name in CHOICES}, "expected_effect": str(one["expected_effect"])} for one in proposals
    ]


def read_reply(reply: dict[str, Any]) -> list[Proposal]:
    """An answer that the provider did not end by itself proposes nothing, whatever it holds."""
    return read_list(reply["text"]) if reply.get("stop") == "end_turn" else []


def merge(lists: list[list[Proposal]]) -> list[Proposal]:
    """By number of lists, then best place, then order of the calls. The effect is that of the first list."""
    first: dict[tuple[Any, ...], Proposal] = {}
    places: dict[tuple[Any, ...], dict[int, int]] = {}  # for each list that names it, its best position there
    for call, proposals in enumerate(lists):
        for position, one in enumerate(proposals):
            key = tuple(one[name] for name in CHOICES)
            first.setdefault(key, one)
            places.setdefault(key, {}).setdefault(call, position)

    def rank(key: tuple[Any, ...]) -> tuple[int, tuple[int, int]]:
        return -len(places[key]), min((position, call) for call, position in places[key].items())

    return [first[key] for key in sorted(first, key=rank)]


def solve(method: str, brief: str, ask: Ask, try_list: Try) -> None:
    if method == "agent":
        _iterate(brief, ask, try_list)
        return
    calls = 1 if method == "single" else CALLS
    prompt = compose(method, brief, [])
    merged = merge([read_reply(ask(prompt, OUTPUT_TOKENS // calls)) for _ in range(calls)])
    if merged:
        try_list(merged)


def _iterate(brief: str, ask: Ask, try_list: Try) -> None:
    reports: list[dict[str, Any]] = []
    for _ in range(CALLS):
        reply = ask(compose("agent", brief, reports), OUTPUT_TOKENS // CALLS)
        if reply["type"] != "reply":  # refused by the bench
            return
        proposals = read_reply(reply)
        if not proposals:
            reports.append(NOT_A_LIST)
            continue
        report = try_list(proposals)
        if report["type"] != "report" or (report["trial"] and report["trial"]["verdict"] == "PROMOTE"):
            return
        reports.append({name: value for name, value in report.items() if name != "type"})


def _exchange(message: dict[str, Any]) -> dict[str, Any]:
    sys.stdout.write(json.dumps(message) + "\n")
    sys.stdout.flush()
    reply: dict[str, Any] = json.loads(sys.stdin.readline())
    return reply


def _ask(prompt: str, output_tokens: int) -> dict[str, Any]:
    return _exchange({"type": "model", "prompt": prompt, "max_output_tokens": output_tokens})


if __name__ == "__main__":
    case = json.loads(sys.stdin.readline())
    solve(case["method"], case["content"], _ask, lambda proposals: _exchange({"type": "trial", "proposals": proposals}))
    sys.stdout.write(json.dumps({"type": "result", "output": None}) + "\n")
