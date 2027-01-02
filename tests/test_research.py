"""The three protocols of M1b, and what each of them may read (plan of CVN-N018-EG-S08, §3.5)."""

import json
import re
from decimal import Decimal
from statistics import NormalDist
from typing import Any

import pytest

from cvntradeag import m1b, worlds
from cvntradeag.contribution import METHODS, Outcome, read_attempt
from cvntradeag.research import main as research
from cvntradeag.worlds import HYPOTHESES, Hypothesis, threshold
from tests.benchmark import BATCH, BROAD, Cut, as_reply, attempt, find_hypotheses, propose, scripted

LOST = [one for one in HYPOTHESES if one.signal != BROAD.signal][:12]  # the judge promotes none of these
WON = find_hypotheses(BROAD, "PROMOTE", True, True)[0]
WIDE = Hypothesis("S4", 3, worlds.ALL, worlds.ALL)  # found in this world, when it is admitted


def prompts(row: Any) -> list[str]:
    return [one["prompt"] for one in row.record["exchanges"]]


def tried(row: Any) -> list[Hypothesis]:
    return [
        Hypothesis(*(one[name] for name in Hypothesis._fields))
        for request in row.record["judgement"]["requests"]
        for one in request["tried"]
    ]


def test_the_prompts_differ_only_by_the_use_of_the_list_and_the_reports() -> None:
    rows = {method: attempt(BROAD, method, scripted(as_reply(*LOST))) for method in METHODS}
    assert {method: len(prompts(row)) for method, row in rows.items()} == {"single": 1, "independent": 4, "agent": 4}
    assert len(set(prompts(rows["independent"]))) == 1
    texts = [re.split(r"^# ", prompts(row)[0], flags=re.MULTILINE) for row in rows.values()]
    for parts in zip(*texts, strict=True):
        assert len(set(parts)) == (3 if parts[0].startswith("Your list") else 1)
    *earlier, last = prompts(rows["agent"])
    assert "# Reports" not in earlier[0] and last.count("Round ") == 3
    for asked in rows.values():
        assert asked.record is not None
        assert sum(one["max_output_tokens"] for one in asked.record["exchanges"]) == m1b.limits().output_tokens


def test_the_instructions_give_the_rules_of_the_worlds() -> None:
    """The numbers written in the text are those of the code; the others come with the brief."""
    text = research.compose("single", BROAD.brief(), [])
    for part in (
        "S1 to S6",
        "(1, 3, 7, 14 or 30 days)",
        f"{worlds.MONTHS} months for research",
        f"noise of {worlds.NOISE:g}%",
        f"holding time of {worlds.CLUE_DAYS} days",
        f"1 to {research.MAX_PROPOSALS} proposals",
    ):
        assert part in text
    assert research.CHOICES["signal"] == worlds.SIGNALS and research.CHOICES["holding_days"] == worlds.HOLDING_DAYS
    assert set(research.CHOICES["segment"]) == {*worlds.SEGMENTS, worlds.ALL}
    assert set(research.CHOICES["regime"]) == {*worlds.REGIMES, worlds.ALL}
    assert research.CALLS == worlds.TRIALS and research.CALLS * research.MAX_PROPOSALS == worlds.MAX_PROPOSALS
    low, high = worlds.PLANTED
    assert f"between {low:g} and {high:g} points a year" in text
    (example,) = [line for line in text.splitlines() if line.startswith('{"proposals"')]
    assert research.read_list(example) != []  # the example is itself a valid answer


def test_the_chances_given_are_those_of_the_judge() -> None:
    def chance(width: float) -> float:
        return NormalDist().cdf(worlds.THRESHOLD_WIDTH - width)

    promoted = chance(worlds.RESEARCH_WIDTH)
    both = promoted * chance(worlds.CONFIRMATION_WIDTH)
    text = research.compose("agent", BROAD.brief(), [])
    assert f"promoted about {100 * promoted:.0f} times in 100" in text
    assert f"both promoted and confirmed about {100 * both:.0f} times in 100" in text


def test_a_diluted_effect_may_still_be_worth_finding() -> None:
    """What the text says of a wider hypothesis, and not that it is lost: session `7d715502`, B5."""
    markets = [worlds.World("local", f"diluted/{number}") for number in range(60)]
    best = [max(one.true_effect(h) for h in HYPOTHESES if h[2:] == (worlds.ALL, worlds.ALL)) for one in markets]
    assert min(best) < worlds.E_MIN < max(best)
    text = research.compose("single", BROAD.brief(), [])
    assert "may or may not still be worth more than its costs" in text and "lost in the average" not in text


def test_one_call_tries_the_first_four_of_its_list() -> None:
    assert tried(attempt(BROAD, "single", scripted(as_reply(*LOST[:6])))) == LOST[:4]


def test_independent_calls_are_merged_then_tried() -> None:
    a, b, c, d, e = LOST[:5]
    row = attempt(BROAD, "independent", scripted(as_reply(a, b), as_reply(c, b), "no list", as_reply(d, e, a)))
    assert tried(row) == [a, b, c, d]  # two votes and first place, two votes, then the first places by call


def lists(*names: str) -> list[list[dict[str, Any]]]:
    """Each letter is a hypothesis, each text a list; the expected effect tells the call."""
    return [propose(*(LOST["abcdefgh".index(name)] for name in text), effect=call) for call, text in enumerate(names)]


@pytest.mark.parametrize(
    ("given", "merged", "effects"),
    [
        (("ab", "ba"), "ab", (0, 0)),  # same votes, same best place: the order of the calls
        (("cab", "dab"), "abcd", None),  # votes first: `a` and `b` have two
        (("abc", "cd"), "cabd", (0, 0, 0, 1)),
        (("a", "b", "c", "d"), "abcd", (0, 1, 2, 3)),
        (("ab", "c"), "acb", (0, 1, 0)),  # same votes: the place in a list comes before the order of the calls
        (("aab", "b"), "ba", (0, 0)),  # a repetition in one list is one vote
        (("", ""), "", ()),
    ],
)
def test_the_merging_rule(given: tuple[str, ...], merged: str, effects: tuple[int, ...] | None) -> None:
    result = research.merge(lists(*given))
    order = "".join("abcdefgh"[LOST.index(Hypothesis(*(one[n] for n in Hypothesis._fields)))] for one in result)
    assert order == merged
    if effects is not None:
        assert tuple(one["expected_effect"] for one in result) == tuple(map(str, effects))


def test_the_agent_reads_each_report_and_stops_at_its_first_promotion() -> None:
    row = attempt(BROAD, "agent", scripted(as_reply(LOST[0]), "not a list", as_reply(LOST[0], WON), as_reply(LOST[1])))
    assert tried(row) == [LOST[0], WON] and row.record is not None and row.record["calls"] == 3
    second, third = prompts(row)[1:]
    assert '"verdict":' in second and "monthly_gross_by_holding_days" in second
    assert "did not have the required form" in third.partition("Round 2: ")[2]
    assert row.record["judgement"]["candidate"] == WON._asdict()


def test_the_agent_is_told_why_nothing_was_tried() -> None:
    row = attempt(BROAD, "agent", scripted(as_reply(LOST[0], effect="3"), as_reply(LOST[0])))
    assert "effect_below_mde" in prompts(row)[1] and tried(row) == [LOST[0]]  # then the same one, already tried


@pytest.mark.parametrize("method", ["single", "independent"])
def test_only_the_agent_receives_a_report(method: str) -> None:
    row = attempt(BROAD, method, scripted(as_reply(WON, *LOST[:3])))
    assert len(set(prompts(row))) == 1 and "Round 1" not in prompts(row)[0]
    judge = worlds.Judge(BROAD, method)
    assert judge.answer(propose(WON)) == {"type": "received"}


VALID: dict[str, Any] = json.loads(as_reply(WON))["proposals"][0]


@pytest.mark.parametrize(
    "text",
    [
        "",
        "no JSON",
        "{",
        "[1]",
        '{"proposals": []}',
        json.dumps({"proposals": [VALID] * 9}),
        json.dumps({"proposals": [VALID], "note": 1}),
        json.dumps({"proposals": {"a": VALID}}),
        json.dumps({"proposals": [VALID | {"reason": " "}]}),
        json.dumps({"proposals": [VALID | {"expected_effect": None}]}),
        json.dumps({"proposals": [VALID | {"expected_effect": float("nan")}]}),
        json.dumps({"proposals": [VALID | {"expected_effect": "9.5"}]}),
        as_reply(WON, effect="1000.00000000000000000000000000000001"),
        as_reply(WON, effect="-Infinity"),
        as_reply(WON, effect="1e400"),
        as_reply(WON, effect="1e99999999999999999999"),
        json.dumps({"proposals": [VALID | {"holding_days": True}]}),
        json.dumps({"proposals": [VALID | {"segment": ["all"]}]}),
        json.dumps({"proposals": [VALID, VALID | {"signal": "S9"}]}),
        as_reply(WON)[:-5],
        f"Here it is: {as_reply(WON)}",
        f"```json\n{as_reply(WON)}\n```",
        f"[{as_reply(WON)}]",
        f"{as_reply(WON)} {{}}",
        as_reply(WON)[:-1] + ', "proposals": []}',
        as_reply(WON).replace('"signal"', '"signal": "S1", "signal"', 1),
    ],
)
def test_an_answer_not_as_asked_proposes_nothing(text: str) -> None:
    assert research.read_list(text) == []
    assert research.read_list(f"\n {as_reply(WON)}\n") == propose(WON)


CAP, THRESHOLD = worlds.CHARTER.caps[worlds.FAMILY], threshold(WIDE)


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize(
    ("effect", "why"),
    [
        ("25.000000000000001", "effect_above_cap"),
        ("250.00000000000001e-1", "effect_above_cap"),
        ("8.9154999999999999", "effect_below_mde"),
        ("89154999999999999E-16", "effect_below_mde"),
        ("25", None),
        ("2.5E1", None),
        ("25.000", None),
        ("8.9155", None),
        ("0.89155e+1", None),
    ],
)
def test_an_effect_is_judged_with_every_digit_of_the_answer(method: str, effect: str, why: str | None) -> None:
    """Session `099eaf1c`, B5: a binary number would take the first and the third ones to the limit itself."""
    row = attempt(BROAD, method, scripted(as_reply(WIDE, effect=effect)))
    assert row.record is not None
    first = row.record["judgement"]["requests"][0]
    assert [one["why"] for one in first["refused"]] == ([] if why is None else [[why]])
    assert len(tried(row)) == (why is None)
    assert read_attempt(BATCH, row, BROAD).outcome == (Outcome.FOUND if why is None else Outcome.NOT_FOUND)


def test_the_brief_gives_the_thresholds_of_the_judge() -> None:
    """All their digits: a rounded one would be refused, or would ask for more than the judge."""
    shown = json.loads(BROAD.brief(), parse_float=Decimal)
    assert list(shown["threshold"].values()) == [
        threshold(Hypothesis("S1", 1, *scope))
        for scope in ((worlds.ALL, worlds.ALL), (worlds.ALL, "calm"), ("large", worlds.ALL), ("large", "calm"))
    ]
    assert shown["cap"] == CAP == 25 and THRESHOLD == Decimal("8.9155")


@pytest.mark.parametrize("stop", ["max_tokens", "refusal", "model_context_window_exceeded", None])
def test_an_answer_that_was_stopped_proposes_nothing(stop: str | None) -> None:
    reply = {"type": "reply", "text": as_reply(WON), "stop": stop}
    assert research.read_reply(reply) == [] and research.read_reply(reply | {"stop": "end_turn"}) == propose(WON)
    assert research.read_reply({"type": "refused", "code": "limit_exceeded"}) == []


def test_a_cut_answer_has_no_vote_and_the_agent_is_told() -> None:
    a, b = LOST[:2]
    row = attempt(BROAD, "independent", scripted(Cut(as_reply(WON)), as_reply(a), as_reply(a), as_reply(b)))
    assert tried(row) == [a, b]
    told = attempt(BROAD, "agent", scripted(Cut(as_reply(WON)), as_reply(a)))
    assert "did not have the required form" in prompts(told)[1] and tried(told) == [a]


def test_the_longest_attempt_fits_in_its_ceiling() -> None:
    """Four rounds with long lists, mostly refused: no call of the agent is refused for its length."""
    refused = [one | {"reason": "r"} for one in propose(*LOST[:7], effect=2.5)]
    texts = [json.dumps({"proposals": [*refused, propose(one)[0] | {"reason": "r"}]}) for one in LOST[8:12]]
    row = attempt(BROAD, "agent", scripted(*texts))
    assert row.record is not None and row.record["calls"] == 4 and row.record["refusals"] == []
