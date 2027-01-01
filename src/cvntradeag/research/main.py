"""The three methods of M1b: one call, independent calls, and an agent that reads the report of each trial.

Runs alone in the bench's container: standard library only, and no import from the package. It reads its
instructions, the name of the method and one brief, and speaks to the bench by lines of JSON.
"""

import json
import re
import sys
from collections.abc import Callable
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
Ask = Callable[[str, int], str | None]  # None when the bench refuses the call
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
    if type(effect) not in (int, float) or not abs(effect) <= 1000:  # false for a NaN
        return False
    return isinstance(reason, str) and bool(reason.strip())


def read_list(text: str | None) -> list[Proposal]:
    """The proposals of a reply, without their reasons. Empty if anything in it is not as asked."""
    if text is None:
        return []
    try:
        answer = json.loads(text[text.index("{") : text.rindex("}") + 1])
    except ValueError, RecursionError:
        return []
    if not isinstance(answer, dict) or answer.keys() != {"proposals"} or not isinstance(answer["proposals"], list):
        return []
    proposals = answer["proposals"]
    if not 1 <= len(proposals) <= MAX_PROPOSALS or not all(map(_is_proposal, proposals)):
        return []
    return [{name: value for name, value in one.items() if name != "reason"} for one in proposals]


def merge(lists: list[list[Proposal]]) -> list[Proposal]:
    """By number of lists, then best place, then order of the calls. The effect is that of the first list."""
    first: dict[tuple[Any, ...], Proposal] = {}
    votes: dict[tuple[Any, ...], int] = {}
    place: dict[tuple[Any, ...], tuple[int, int]] = {}
    for call, proposals in enumerate(lists):
        seen = set()
        for position, one in enumerate(proposals):
            key = tuple(one[name] for name in CHOICES)
            if key in seen:
                continue
            seen.add(key)
            first.setdefault(key, one)
            votes[key] = votes.get(key, 0) + 1
            place[key] = min(place.get(key, (MAX_PROPOSALS, 0)), (position, call))
    return [first[key] for key in sorted(first, key=lambda key: (-votes[key], place[key]))]


def solve(method: str, brief: str, ask: Ask, try_list: Try) -> None:
    if method == "agent":
        _iterate(brief, ask, try_list)
        return
    calls = 1 if method == "single" else CALLS
    prompt = compose(method, brief, [])
    merged = merge([read_list(ask(prompt, OUTPUT_TOKENS // calls)) for _ in range(calls)])
    if merged:
        try_list(merged)


def _iterate(brief: str, ask: Ask, try_list: Try) -> None:
    reports: list[dict[str, Any]] = []
    for _ in range(CALLS):
        reply = ask(compose("agent", brief, reports), OUTPUT_TOKENS // CALLS)
        if reply is None:
            return
        proposals = read_list(reply)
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


def _ask(prompt: str, output_tokens: int) -> str | None:
    reply = _exchange({"type": "model", "prompt": prompt, "max_output_tokens": output_tokens})
    return reply["text"] if reply["type"] == "reply" else None


if __name__ == "__main__":
    case = json.loads(sys.stdin.readline())
    solve(case["method"], case["content"], _ask, lambda proposals: _exchange({"type": "trial", "proposals": proposals}))
    sys.stdout.write(json.dumps({"type": "result", "output": None}) + "\n")
