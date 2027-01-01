"""Evidence, outcomes and readings of M1b (plan of CVN-N018-EG-S08, §3.6 to §3.8)."""

import copy
import json
from collections.abc import Callable, Sequence
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from itertools import product
from typing import Any

import pytest

from cvntradeag import contribution, m0, m1b
from cvntradeag.attempts import Row
from cvntradeag.bench import conforms
from cvntradeag.contribution import (
    COMPARISONS,
    METHODS,
    Outcome,
    Result,
    State,
    compare,
    describe,
    project_cost,
    read_attempt,
    read_run,
    read_trial,
    upper_limit,
)
from cvntradeag.worlds import HYPOTHESES, World
from tests.benchmark import BATCH, BROAD, Cut, as_reply, attempt, find_hypotheses, scripted

LOST = [one for one in HYPOTHESES if one.signal != BROAD.signal][:4]
WON = find_hypotheses(BROAD, "PROMOTE", True, True)[0]


def read(row: Row, world: World = BROAD) -> tuple[str, str]:
    result = read_attempt(BATCH, row, world)
    return result.state, result.outcome


# --- One attempt: the examples of the plan ---


def test_the_outcomes_of_whole_attempts() -> None:
    good, bad = as_reply(WON), as_reply(*LOST)
    assert read(attempt(BROAD, "single", scripted(good))) == ("whole", "found")
    assert read(attempt(BROAD, "independent", scripted(Cut(good), good, good, good))) == ("whole", "found")
    assert read(attempt(BROAD, "independent", scripted(Cut(good), bad))) == ("whole", "lost_call")
    assert read(attempt(BROAD, "single", scripted(Cut(good)))) == ("whole", "lost_call")  # whatever it holds
    # A whole answer may be as long as its ceiling.
    assert read(attempt(BROAD, "independent", scripted(good, output_tokens=8000))) == ("whole", "found")
    assert read(attempt(BROAD, "independent", scripted(bad, output_tokens=8000))) == ("whole", "not_found")
    assert read(attempt(BROAD, "independent", scripted("not a list", "nor this", bad))) == ("whole", "not_found")
    refused = json.dumps({"proposals": [json.loads(bad)["proposals"][0] | {"expected_effect": 1}]})
    row = attempt(BROAD, "independent", scripted(refused))
    assert read(row) == ("whole", "not_found") and row.record is not None
    assert row.record["judgement"]["requests"][0]["tried"] == []


def test_a_true_effect_that_is_not_confirmed_is_not_found() -> None:
    unlucky = find_hypotheses(BROAD, "PROMOTE", True, False)[0]
    row = attempt(BROAD, "single", scripted(as_reply(unlucky)))
    assert row.record is not None and row.record["judgement"]["candidate"] == unlucky._asdict()
    assert read(row) == ("whole", "not_found")


def test_a_false_effect_that_is_confirmed_is_counted_apart(monkeypatch: pytest.MonkeyPatch) -> None:
    """The same lucky observations, in a world where the effect would not be true."""
    world = World("broad", "test/1")
    row = attempt(world, "single", scripted(as_reply(WON)))
    assert read(row, world) == ("whole", "found")
    monkeypatch.setattr(world, "true_effect", lambda hypothesis: 2.0)  # `E_min` itself is not above `E_min`
    assert read(row, world) == ("whole", "false_promotion")


@pytest.mark.parametrize("before", [(), ("good",), ("good", "good")])
def test_a_provider_failure_leaves_an_unknown_bill(before: tuple[str, ...]) -> None:
    """Zero, whatever the earlier calls gave, and counted at the full allowance."""
    row = attempt(BROAD, "independent", scripted(*(as_reply(WON) for _ in before), None))
    assert row.outcome == "model_error" and read(row) == ("unknown_bill", "unfinished")
    result = read_attempt(BATCH, row, BROAD)
    assert (result.billed, result.counted) == (Decimal(0), Decimal("0.88"))
    assert not conforms(BATCH, row)  # the strict check of M0 still refuses every unknown cost


def test_an_agent_that_fails_after_a_trial_keeps_its_evidence() -> None:
    row = attempt(BROAD, "agent", scripted(as_reply(LOST[0]), None))
    assert read(row) == ("unknown_bill", "unfinished") and row.record is not None
    assert len(row.record["judgement"]["requests"]) == 1


def spoil(row: Row, change: Callable[[dict[str, Any]], object], outcome: str | None = None) -> Row:
    record = copy.deepcopy(dict(row.record or {}))
    change(record)
    if outcome == "timeout":
        record["seconds"] = 600.1
    return Row(row.attempt, outcome or row.outcome, record | {"outcome": outcome or row.outcome})


@pytest.mark.parametrize("method", METHODS)
def test_a_judgement_is_that_of_the_recorded_answers(method: str) -> None:
    """The two substitutions of session `7d715502`: other answers, then another judgement."""
    won = attempt(BROAD, method, scripted(as_reply(WON)))
    assert read(won) == ("whole", "found")

    def answer_otherwise(record: dict[str, Any]) -> None:
        for one in record["exchanges"]:
            one["reply"]["text"] = as_reply(*LOST)

    assert read(spoil(won, answer_otherwise)) == ("no_evidence", "no_evidence")
    empty: dict[str, Any] = {"requests": [], "candidate": None}
    assert read(spoil(won, lambda record: record.update(judgement=empty))) == ("no_evidence", "no_evidence")


def drop_last_call(record: dict[str, Any]) -> None:
    reply = record["exchanges"].pop()["reply"]
    record["calls"] -= 1
    for name in ("input_tokens", "output_tokens"):
        record[name] -= reply[name]
    limits = m1b.limits()
    record["cost"] = str(limits.price(record["input_tokens"], record["output_tokens"]))


def test_a_completed_attempt_has_all_its_calls_and_no_other() -> None:
    calls = attempt(BROAD, "independent", scripted(as_reply(*LOST)))
    assert read(spoil(calls, drop_last_call)) == ("no_evidence", "no_evidence")
    lost = attempt(BROAD, "agent", scripted(*(as_reply(one) for one in LOST)))
    assert read(lost) == ("whole", "not_found")
    assert read(spoil(lost, drop_last_call)) == ("no_evidence", "no_evidence")
    stopped = attempt(BROAD, "agent", scripted(as_reply(LOST[0]), as_reply(WON)))  # two calls: it ends there
    assert read(stopped) == ("whole", "found") and stopped.record is not None and stopped.record["calls"] == 2
    for change in (
        lambda record: record["exchanges"][1].update(prompt="another"),
        lambda record: record["exchanges"][1].update(max_output_tokens=7999),
        lambda record: record["refusals"].append("limit_exceeded"),
        lambda record: record.update(output="something"),
        lambda record: [one["reply"].pop("stop") for one in record["exchanges"]],  # a record of before this rule
    ):
        assert read(spoil(stopped, change)) == ("no_evidence", "no_evidence")


def test_an_attempt_ended_by_the_bench_is_a_beginning_of_its_protocol() -> None:
    """Its deadline may fall before the last list is sent, not before an earlier one."""
    row = attempt(BROAD, "agent", scripted(*(as_reply(one) for one in LOST)))

    def drop_trials(count: int) -> Callable[[dict[str, Any]], object]:
        return lambda record: record["judgement"].update(requests=record["judgement"]["requests"][:-count])

    for outcome in ("timeout", "container_error"):
        assert read(spoil(row, drop_last_call, outcome))[0] == "no_evidence"  # a trial without its answer
        assert read(spoil(row, drop_trials(1), outcome)) == ("whole", "unfinished")
        assert read(spoil(row, drop_trials(2), outcome))[0] == "no_evidence"
    for change in (
        lambda record: record["exchanges"][0].update(prompt=record["exchanges"][0]["prompt"] + " "),
        lambda record: record["exchanges"][-1]["reply"].update(text=as_reply(WON)),
    ):
        assert read(spoil(row, change, "timeout"))[0] == "no_evidence"
    unanswered = attempt(BROAD, "agent", scripted(as_reply(LOST[0]), None))
    assert read(spoil(unanswered, drop_trials(1)))[0] == "no_evidence"  # the second call came after the trial
    calls = attempt(BROAD, "independent", scripted("not a list"))
    assert read(spoil(calls, drop_last_call, "timeout")) == ("whole", "unfinished")


@pytest.mark.parametrize("outcome", ["timeout", "container_error"])
def test_a_judgement_that_informed_a_later_call_cannot_be_missing(outcome: str) -> None:
    """Session `099eaf1c`, B1: three reports were read, and the fourth answer made no trial of its own."""

    def drop_trial(record: dict[str, Any]) -> None:
        record["judgement"]["requests"].pop()

    lost = [as_reply(one) for one in LOST]
    for last in ("no JSON", Cut(lost[3])):
        row = attempt(BROAD, "agent", scripted(*lost[:3], last))
        assert read(spoil(row, lambda record: None, outcome)) == ("whole", "unfinished")
        assert read(spoil(row, drop_trial, outcome)) == ("no_evidence", "no_evidence")
    row = attempt(BROAD, "agent", scripted(*lost))  # a fourth list: ended before it was sent, or after
    assert read(spoil(row, lambda record: None, outcome)) == ("whole", "unfinished")
    assert read(spoil(row, drop_trial, outcome)) == ("whole", "unfinished")
    row = attempt(BROAD, "agent", scripted(*lost[:3], None))
    assert read(row) == ("unknown_bill", "unfinished") and read(spoil(row, drop_trial)) == ("no_evidence",) * 2


STOP_REASONS = [None, "", "another", "tool_use", 1, ["end_turn"]]


@pytest.mark.parametrize("stop", STOP_REASONS)
def test_every_reply_says_why_it_ended(stop: Any) -> None:
    """Session `099eaf1c`, B4: 10 found, 7 not found and a cut answer, whose reason decides the reading."""

    def read_with(reason: Any) -> str:
        cut = attempt(BROAD, "independent", scripted(Cut(as_reply(WON)), as_reply(*LOST)))
        row = spoil(cut, lambda record: record["exchanges"][0]["reply"].update(stop=reason))
        return read_trial([read_attempt(BATCH, row, BROAD), *make_trial(10, 0)[:17], *make_trial(10, 0)[18:]])

    assert read_with("max_tokens") == "undetermined" == read_with(stop)
    won = attempt(BROAD, "single", scripted(as_reply(WON)))
    for outcome in ("completed", "timeout"):
        row = spoil(won, lambda record: record["exchanges"][0]["reply"].update(stop=stop), outcome)
        assert read(row) == ("no_evidence", "no_evidence")
    unanswered = attempt(BROAD, "agent", scripted(as_reply(LOST[0]), None))
    row = spoil(unanswered, lambda record: record["exchanges"][0]["reply"].update(stop=stop))
    assert read(row) == ("no_evidence", "no_evidence")


@pytest.mark.parametrize(
    "outcome", ["another", "", "model_error", "model_mismatch", "usage_over_reservation", "not_started", "interrupted"]
)
def test_an_end_that_its_own_record_contradicts_is_no_evidence(outcome: str) -> None:
    """Every reply came, at a known price: the attempt cannot have ended so."""
    won = attempt(BROAD, "single", scripted(as_reply(WON)))
    row = Row(won.attempt, outcome, {**(won.record or {}), "outcome": outcome})
    assert read(row) == ("no_evidence", "no_evidence")


ENDINGS = ["completed", "timeout", "model_error", "model_mismatch", "usage_over_reservation", "forbidden_request"]
ENDINGS += ["invalid_output", "method_error", "container_error", "interrupted", "another"]


def expect_state(outcome: str, answered: bool, forbidden: bool, late: bool) -> str:
    """What the bench can write: one event ends an attempt, and only a deadline may take its name."""
    if late != (outcome == "timeout") or (forbidden and not answered):
        return "no_evidence"
    if not answered:
        return "unknown_bill" if outcome in ("timeout", "model_error") else "no_evidence"
    if forbidden:
        return "whole" if outcome in ("timeout", "forbidden_request") else "no_evidence"
    possible = ("completed", "timeout", "invalid_output", "method_error", "container_error")
    return "whole" if outcome in possible else "no_evidence"


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("code", ["order_refused", "type_refused"])
def test_every_combination_of_ends_is_read_as_the_bench_can_write_it(method: str, code: str) -> None:
    """Session `c9fc36e1`, B1: an unanswered call and a forbidden message were accepted together."""
    for outcome, (answered, forbidden, late) in product(ENDINGS, product((True, False), repeat=3)):
        row = attempt(BROAD, method, scripted(as_reply(LOST[0]) if answered else None))
        ended = {"outcome": outcome, "seconds": 600.1 if late else 1.0, "refusals": [code] if forbidden else []}
        result = read_attempt(BATCH, Row(row.attempt, outcome, {**(row.record or {}), **ended}), BROAD)
        assert result.state == expect_state(outcome, answered, forbidden, late), (outcome, answered, forbidden, late)
        assert (result.outcome == "no_evidence") == (result.state == "no_evidence")


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("code", ["order_refused", "type_refused"])
def test_an_unanswered_call_with_a_forbidden_message_decides_nothing(method: str, code: str) -> None:
    unanswered = attempt(BROAD, method, scripted(None))
    alone = read_attempt(BATCH, spoil(unanswered, lambda record: None, "timeout"), BROAD)
    assert (alone.state, alone.outcome, alone.counted) == ("unknown_bill", "unfinished", Decimal("0.88"))
    both = read_attempt(BATCH, spoil(unanswered, lambda record: record.update(refusals=[code]), "timeout"), BROAD)
    for results, read_results, reading in (
        (make_trial(5, 0), read_trial, "undetermined"),
        (make_run(**WINNING), read_all, "unusable"),
    ):
        place = next(n for n, one in enumerate(results) if one.method == method and one.outcome != "false_promotion")
        assert read_results(results) != reading
        assert read_results(change(results, place, state=both.state, outcome=both.outcome)) == reading


def test_a_deadline_is_reached_by_every_timeout_and_by_nothing_else() -> None:
    won = attempt(BROAD, "single", scripted(as_reply(WON)))
    for outcome, seconds, state in (
        ("timeout", 599.9, "no_evidence"),
        ("timeout", 600.0, "whole"),
        ("completed", 600.1, "no_evidence"),
    ):
        assert (
            read(Row(won.attempt, outcome, {**(won.record or {}), "outcome": outcome, "seconds": seconds}))[0] == state
        )


@pytest.mark.parametrize("code", ["order_refused", "type_refused"])
def test_a_deadline_does_not_hide_a_forbidden_message(code: str) -> None:
    row = attempt(BROAD, "agent", scripted(*(as_reply(one) for one in LOST)))

    def forbidden(record: dict[str, Any]) -> None:
        record.update(refusals=[code])

    for outcome in ("forbidden_request", "timeout"):
        result = read_attempt(BATCH, spoil(row, forbidden, outcome), BROAD)
        assert (result.state, result.outcome, result.forbidden) == (State.WHOLE, Outcome.UNFINISHED, True)
    assert read(spoil(row, forbidden))[0] == "no_evidence"  # it cannot have completed
    assert read(spoil(row, lambda record: None, "forbidden_request"))[0] == "no_evidence"  # by what message?
    assert read(spoil(row, lambda record: record.update(refusals=[code, "limit_exceeded"]), "timeout"))[0] == (
        "no_evidence"
    )
    late = read_attempt(BATCH, spoil(row, lambda record: None, "timeout"), BROAD)
    assert late.state == State.WHOLE and not late.forbidden
    run = make_run(**WINNING)
    assert read_all(change(run, 179, outcome=late.outcome, forbidden=late.forbidden)) == "agent"
    assert read_all(change(run, 179, outcome=result.outcome, forbidden=result.forbidden)) == "single_call"


Change = Callable[[dict[str, Any]], object]
BROKEN: list[Change] = [
    lambda r: r["exchanges"][0]["reply"].update(model="another"),
    lambda r: r["exchanges"][0]["reply"].update(input_tokens=99_999),
    lambda r: r["exchanges"][0].update(reply=None),
    lambda r: r["exchanges"][-1].update(prompt="p" * 30_000),
    lambda r: r["exchanges"][-1].update(max_output_tokens=32_000),
    lambda r: r["exchanges"][-1].update(max_output_tokens=0),
    lambda r: r["exchanges"][-1].update(
        reply={"model": m0.MODEL, "text": "", "input_tokens": None, "output_tokens": 1}
    ),
    lambda r: r.update(input_tokens=1),
    lambda r: r.update(seconds=600.5),
    lambda r: r.update(calls=5, exchanges=[r["exchanges"][0]] * 4 + [r["exchanges"][-1]]),
    lambda r: r.update(exchanges=[], calls=0),
    lambda r: r.update(cost="0.01"),
    lambda r: r.pop("judgement"),
    lambda r: r["judgement"].update(candidate=WON._asdict()),
    lambda r: r["judgement"]["requests"][0]["tried"][0].update(verdict="PROMOTE"),
    lambda r: r["judgement"]["requests"][0]["tried"][0].update(lower="9.9"),
    lambda r: r["judgement"]["requests"][0].pop("proposals"),
]


@pytest.mark.parametrize("change", BROKEN)
def test_an_unknown_bill_excuses_nothing_else(change: Change) -> None:
    row = attempt(BROAD, "agent", scripted(as_reply(LOST[0]), None))
    assert read(spoil(row, change)) == ("no_evidence", "no_evidence")


@pytest.mark.parametrize("outcome", ["model_mismatch", "completed", "method_error", "usage_over_reservation"])
def test_only_a_failure_of_the_provider_may_hide_its_bill(outcome: str) -> None:
    row = attempt(BROAD, "agent", scripted(None))
    assert read(Row(row.attempt, outcome, {**(row.record or {}), "outcome": outcome})) == ("no_evidence",) * 2


def test_a_late_failure_is_a_timeout() -> None:
    row = attempt(BROAD, "agent", scripted(as_reply(LOST[0]), None))
    late = {**(row.record or {}), "outcome": "timeout", "seconds": 600.5}
    assert read(Row(row.attempt, "timeout", late)) == ("unknown_bill", "unfinished")


@pytest.mark.parametrize("outcome", ["not_started", "interrupted", "trace_lost"])
def test_without_a_record_there_is_no_evidence(outcome: str) -> None:
    row = Row(attempt(BROAD, "agent", scripted(None)).attempt, outcome, None)
    result = read_attempt(BATCH, row, BROAD)
    assert result.outcome == Outcome.NO_EVIDENCE and result.counted == (
        0 if outcome == "not_started" else Decimal("0.88")
    )


def test_a_reply_of_another_model_is_no_evidence() -> None:
    row = attempt(BROAD, "single", scripted(as_reply(WON), model="another"))
    assert row.outcome == "model_mismatch" and read(row) == ("no_evidence", "no_evidence")


# --- The trial ---


def make(outcome: str, method: str = "independent", world: int = 0, kind: str = "broad", cost: str = "0.1") -> Result:
    state = State.NO_EVIDENCE if outcome == "no_evidence" else State.WHOLE
    return Result(f"w{world}", kind, method, state, Outcome(outcome), False, Decimal(cost), Decimal(0))


def make_trial(found: int, technical: int, others: int = 0, lost: int = 0) -> list[Result]:
    mine = ["found"] * found + ["lost_call"] * (technical // 2) + ["unfinished"] * (technical - technical // 2)
    rest = ["lost_call"] * others + ["found"] * (9 - others)
    return [
        *(make(one) for one in [*mine, *["no_evidence"] * lost, *["not_found"] * (18 - found - technical - lost)]),
        *(make(one, "single" if n < 6 else "agent") for n, one in enumerate(rest)),
    ]


@pytest.mark.parametrize(
    ("found", "technical", "others", "reading"),
    [
        (11, 0, 0, "too_easy"),
        (11, 7, 9, "too_easy"),
        (10, 0, 0, "accepted"),
        (10, 1, 0, "undetermined"),
        (9, 1, 1, "accepted"),
        (2, 8, 0, "accepted"),
        (2, 9, 0, "undetermined"),
        (2, 0, 1, "accepted"),
        (2, 0, 2, "undetermined"),
        (1, 1, 0, "undetermined"),
        (1, 0, 0, "too_hard"),
        (0, 1, 9, "too_hard"),
        (0, 2, 0, "undetermined"),
        (0, 0, 0, "too_hard"),
    ],
)
def test_the_reading_of_the_trial(found: int, technical: int, others: int, reading: str) -> None:
    assert read_trial(make_trial(found, technical, others)) == reading


def test_a_lost_result_comes_before_any_other_reading() -> None:
    """10 found, 7 not found and one lost: it could have been the eleventh."""
    assert read_trial(make_trial(10, 0, lost=1)) == "undetermined"
    for found, technical in ((0, 0), (11, 0), (5, 5)):
        assert read_trial(make_trial(found, technical, lost=1)) == "undetermined"
    trial = make_trial(5, 0)
    assert read_trial([*trial[:-1], make("no_evidence", "agent")]) == "undetermined"


def with_costs(single: str, independent: str, agent: str) -> list[Result]:
    """Totals of the 6, 18 and 3 attempts of the trial, on the first one of each."""
    sizes = {"single": (6, single), "independent": (18, independent), "agent": (3, agent)}
    return [
        make("found", name, cost=total if n == 0 else "0")
        for name, (count, total) in sizes.items()
        for n in range(count)
    ]


@pytest.mark.parametrize(
    ("totals", "projection"),
    [
        (("0.48", "4.86", "0.75"), Fraction("45.25")),  # means of 0.08, 0.27 and 0.25
        (("0.48", "6.00", "0.75"), Fraction(50)),
        (("0.48", "6.0024", "0.75"), Fraction("50.01")),
    ],
)
def test_the_projection_weighs_the_methods_as_in_the_run(totals: tuple[str, str, str], projection: Fraction) -> None:
    assert project_cost(with_costs(*totals), 60, m0.MEASUREMENT_COST) == projection


# --- The run ---


def make_run(**found: tuple[int, int]) -> list[Result]:
    """For each method, its effects found among the 16 broad and the 32 local worlds: the first ones."""
    results = []
    for method in METHODS:
        broad, local = found[method]
        for n in range(60):
            kind, place, limit = ("broad", n, broad) if n < 16 else ("local", n - 16, local)
            if n >= 48:
                kind, limit = ("weak" if n < 54 else "none"), 0
            results.append(make("found" if place < limit else "not_found", method, n, kind))
    return results


def read_all(results: Sequence[Result]) -> str:
    return read_run(results, [compare(results, *pair) for pair in COMPARISONS])


@pytest.mark.parametrize(
    ("single", "independent", "agent", "reading"),
    [
        ((10, 4), (10, 4), (10, 12), "agent"),  # eight worlds: the first difference above 15 points
        ((10, 4), (10, 4), (10, 11), "single_call"),
        ((10, 4), (10, 12), (10, 19), "independent_calls"),  # the agent does not pass the independent calls
        ((10, 4), (10, 12), (10, 20), "agent"),
        ((10, 12), (10, 4), (10, 12), "single_call"),  # better than the independent calls, not than one call
        ((16, 20), (10, 4), (5, 2), "single_call"),
    ],
)
def test_the_reading_of_the_run(single: Any, independent: Any, agent: Any, reading: str) -> None:
    assert read_all(make_run(single=single, independent=independent, agent=agent)) == reading


WINNING = {"single": (10, 4), "independent": (10, 4), "agent": (12, 16)}


def change(results: list[Result], place: int, **fields: Any) -> list[Result]:
    return [replace(one, **fields) if n == place else one for n, one in enumerate(results)]


def lose_bill(results: list[Result], place: int) -> list[Result]:
    """As `read_attempt` gives it: unfinished, nothing billed, the full allowance counted."""
    lost = {"state": State.UNKNOWN_BILL, "outcome": Outcome.UNFINISHED, "billed": Decimal(0)}
    return change(results, place, **lost, counted=Decimal("0.88"))


def test_false_promotions_and_violations_block_a_gain() -> None:
    run = make_run(**WINNING)
    assert read_all(run) == "agent" and run[178].method == "agent" and run[178].kind == "none"
    one = change(run, 178, outcome=Outcome.FALSE_PROMOTION)
    assert read_all(one) == "agent"
    assert read_all(change(one, 179, outcome=Outcome.FALSE_PROMOTION)) == "single_call"
    assert read_all(change(run, 179, outcome=Outcome.UNFINISHED, forbidden=True)) == "single_call"


def test_the_run_is_unusable_before_anything_else() -> None:
    run = make_run(**WINNING)
    assert read_all(change(run, 0, state=State.NO_EVIDENCE, outcome=Outcome.NO_EVIDENCE)) == "unusable"
    for place in (1, 62, 178):
        run = lose_bill(run, place)
    assert read_all(run) == "agent"
    assert read_all(lose_bill(run, 179)) == "unusable"


def test_what_the_unknown_bills_could_have_changed() -> None:
    """Only in the 48 worlds that count. The added cost counts every world, at the full allowance if it is unknown."""
    run = lose_bill(make_run(**WINNING), 0)
    for place in (121, 122, 179):  # the agent, twice where an effect exists and once where there is none
        run = lose_bill(run, place)
    one = compare(run, "agent", "single")
    assert (one.worlds, one.lowest_if_known, one.highest_if_known) == (13, 12, 15)  # 28 found, less 2; 14, less 1
    assert one.added_cost == 2 * (Decimal("0.88") - Decimal("0.1"))


def test_an_attempt_is_described_by_counts() -> None:
    refused = json.dumps({"proposals": [json.loads(as_reply(LOST[1]))["proposals"][0] | {"expected_effect": 1}]})
    row = attempt(BROAD, "agent", scripted("not a list", refused, as_reply(LOST[0]), as_reply(LOST[0])))
    counts = describe(row)
    assert [counts[name] for name in ("calls", "input_tokens", "output_tokens", "seconds")] == [4, 400, 200, 1]
    assert [counts[name] for name in ("invalid_answers", "duplicates", "infeasible")] == [1, 1, 1]
    assert sum(counts[name] for name in ("kill", "inconclusive", "promote")) == 1
    assert not describe(Row(row.attempt, "interrupted", None))


def test_a_gain_needs_an_interval_above_zero() -> None:
    """Eight worlds more each time: won without a loss, then 20 worlds won and 12 others lost."""
    steady = compare(make_run(single=(0, 0), independent=(0, 0), agent=(0, 8)), "agent", "single")
    assert (steady.worlds, steady.total, steady.is_gain) == (8, 48, True) and steady.low > 0
    run = make_run(single=(0, 12), independent=(0, 0), agent=(0, 20))
    crossed = compare(
        [
            replace(one, world=f"w{63 - int(one.world[1:])}") if (one.method, one.kind) == ("single", "local") else one
            for one in run
        ],
        "agent",
        "single",
    )
    assert crossed.worlds == 8 and crossed.low <= 0 and not crossed.is_gain


def test_two_identical_methods_show_no_gain_and_the_interval_is_fixed() -> None:
    run = make_run(single=(10, 10), independent=(10, 10), agent=(13, 16))
    same = compare(run, "independent", "single")
    assert (same.worlds, same.low, same.high, same.is_gain) == (0, 0, 0, False)
    assert compare(run, "agent", "single") == compare(list(run), "agent", "single")


def test_the_limits_of_the_false_promotions() -> None:
    assert [f"{100 * upper_limit(n, 60):.1f}" for n in range(4)] == ["4.9", "7.7", "10.1", "12.4"]
    assert upper_limit(59, 60) == upper_limit(60, 60) == 1  # the condition on unequal risks fails
    assert contribution.UNKNOWN_BILLS == 3
