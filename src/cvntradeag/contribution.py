"""Reading of M1b: what an attempt proves, its outcome, and the readings of the trial and of the run.

Every rule is fixed by the plan of CVN-N018-EG-S08 (§3.6 to §3.8) before the first paid call. Evidence comes first: a
lost result never counts as a failure of its method, and never leads to a decision.
"""

import json
import math
import random
from collections import Counter
from collections.abc import Mapping, Sequence
from contextlib import suppress
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from fractions import Fraction
from math import comb
from typing import Any

from cvntradeag.attempts import COMPLETED, Row
from cvntradeag.bench import (
    CUT,
    STOPS,
    AttemptEnded,
    Broker,
    Model,
    ModelError,
    ModelReply,
    ModelRequest,
    allowed_calls,
    conforms,
    read_limits,
)
from cvntradeag.research.main import CHOICES, read_reply, solve
from cvntradeag.worlds import ALREADY_TRIED, E_MIN, Hypothesis, Judge, World, confirm, replay

METHODS = ("single", "independent", "agent")
COMPARISONS = (("agent", "independent"), ("agent", "single"), ("independent", "single"))
MINIMUM_GAIN = Fraction(15, 100)
WITH_EFFECT = ("broad", "local")  # the kinds of world that count in a difference
UNKNOWN_BILLS = 3  # a tolerance declared in advance, for failures of the provider
DRAWS, SEED, LOW, HIGH = 10_000, "m1b-bootstrap", 500, 9_499  # positions of the 501st and of the 9,500th value
SAFETY = Fraction(5, 4)
CRITICAL = ("order_refused", "type_refused")  # a message that the bench forbids: it ends the attempt
# The only ends of an attempt whose cost is known. Any other one says that a reply, or its price, is not.
ENDS = (COMPLETED, "timeout", "forbidden_request", "invalid_output", "method_error", "container_error")


class State(StrEnum):
    WHOLE = "whole"
    UNKNOWN_BILL = "unknown_bill"
    NO_EVIDENCE = "no_evidence"


class Outcome(StrEnum):
    """In order of priority."""

    NO_EVIDENCE = "no_evidence"
    UNFINISHED = "unfinished"
    FOUND = "found"
    FALSE_PROMOTION = "false_promotion"
    LOST_CALL = "lost_call"
    NOT_FOUND = "not_found"


TECHNICAL = (Outcome.UNFINISHED, Outcome.LOST_CALL)


@dataclass(frozen=True)
class Result:
    world: str
    kind: str
    method: str
    state: State
    outcome: Outcome
    forbidden: bool
    billed: Decimal  # by the recorded usage
    counted: Decimal  # for an unknown bill, at the full allowance of an attempt

    @property
    def cost(self) -> Decimal:
        return self.billed + self.counted


# --- One attempt ---


def _is_judged(row: Row, world: World) -> bool:
    """The recorded answers of the judge are those that this world gives again, and so is the candidate."""
    assert row.record is not None
    try:
        recorded = row.record["judgement"]
        again = replay(world, row.attempt.method, recorded["requests"]).record()
    except KeyError, TypeError:
        return False
    return bool(json.loads(json.dumps(again)) == recorded)


def _follows_protocol(batch: Mapping[str, Any], row: Row, world: World) -> bool:
    """The method, given the recorded replies again, makes the recorded calls and trials, and ends where it ended.

    An attempt that the bench ended must be a beginning of this: its calls, trials and refusals are those of one moment.
    So a trial may be missing after the last call, never before it: the method may have used its report.
    """
    assert row.record is not None
    record, limits, judge = row.record, read_limits(batch), Judge(world, row.attempt.method)
    recorded: list[dict[str, Any]] = record["exchanges"]
    left = iter(recorded)

    def answer(request: ModelRequest) -> ModelReply:
        reply = next(left, {"reply": None})["reply"]
        if reply is None:
            raise ModelError
        return ModelReply(**reply)

    calls = allowed_calls(row.attempt.method, limits)
    broker = Broker(Model(batch["model"]["name"], {}, answer), limits, calls, math.inf, judge)
    moments = [(0, 0, 0)]  # calls, trials and refusals, after each message of the method

    def note(told: dict[str, Any]) -> dict[str, Any]:
        moments.append((len(broker.exchanges), len(judge.requests), len(broker.refusals)))
        return told

    with suppress(AttemptEnded):  # by a call that has no recorded answer: it stays in `broker.exchanges`
        solve(
            row.attempt.method,
            world.brief(),
            lambda prompt, tokens: note(broker.ask(prompt, tokens)),
            lambda proposals: note(broker.try_proposals(proposals)),
        )
    note({})
    requests, refusals = record["judgement"]["requests"], [one for one in record["refusals"] if one not in CRITICAL]
    moment = (len(recorded), len(requests), len(refusals))
    return (
        moment in (moments[-1:] if row.outcome == COMPLETED else moments)
        and broker.exchanges[: moment[0]] == recorded
        and json.loads(json.dumps(judge.requests[: moment[1]])) == requests
        and broker.refusals[: moment[2]] == refusals
    )


def _has_known_end(batch: Mapping[str, Any], row: Row) -> bool:
    """Of each reply, in the words of the provider, and of the attempt: the bench can have written this record."""
    assert row.record is not None
    replies = [one["reply"] for one in row.record["exchanges"] if one["reply"] is not None]
    if any(reply.get("stop") not in STOPS for reply in replies) or row.record["output"] is not None:
        return False
    is_late = row.record["seconds"] >= read_limits(batch).seconds
    return (row.record["cost"] is None or row.outcome in ENDS) and (row.outcome != "timeout" or is_late)


def _has_known_refusals(row: Row) -> bool:
    """A forbidden message is the last thing of an attempt, which ends by it or by its deadline."""
    assert row.record is not None
    critical = [code in CRITICAL for code in row.record["refusals"]]
    if row.outcome == "forbidden_request":
        return critical.count(True) == 1 and critical[-1]
    return True not in critical[:-1] and (True not in critical or row.outcome == "timeout")


def _has_unknown_bill(batch: Mapping[str, Any], row: Row) -> bool:
    """The last request has no reply. Everything else, that request included, passes the strict check of M0.

    A call without a reply ends its attempt, and so does a forbidden message: no record holds both.
    """
    record = row.record
    if record is None or record["cost"] is not None or row.outcome not in ("model_error", "timeout"):
        return False
    if not record["exchanges"] or record["exchanges"][-1]["reply"] is not None:
        return False
    if any(code in CRITICAL for code in record["refusals"]):
        return False
    *earlier, last = record["exchanges"]
    empty = {"model": batch["model"]["name"], "text": "", "input_tokens": 0, "output_tokens": 0}
    known = {
        "exchanges": [*earlier, {**last, "reply": empty}],
        "cost": str(read_limits(batch).price(record["input_tokens"], record["output_tokens"])),
    }
    return conforms(batch, Row(row.attempt, row.outcome, {**record, **known}))


def read_state(batch: Mapping[str, Any], row: Row, world: World) -> State:
    if row.record is None or not _is_judged(row, world):
        return State.NO_EVIDENCE
    if not _has_known_end(batch, row) or not _has_known_refusals(row):
        return State.NO_EVIDENCE
    state = State.WHOLE if conforms(batch, row) else State.UNKNOWN_BILL
    if state == State.UNKNOWN_BILL and not _has_unknown_bill(batch, row):
        return State.NO_EVIDENCE
    return state if _follows_protocol(batch, row, world) else State.NO_EVIDENCE


def _read_outcome(row: Row, state: State, world: World) -> Outcome:
    if state == State.NO_EVIDENCE or row.record is None:
        return Outcome.NO_EVIDENCE
    if row.outcome != COMPLETED:
        return Outcome.UNFINISHED
    candidate = row.record["judgement"]["candidate"]  # recorded before this confirmation is computed
    if candidate is not None and confirm(world, Hypothesis(**candidate)):
        is_true = world.true_effect(Hypothesis(**candidate)) > E_MIN
        return Outcome.FOUND if is_true else Outcome.FALSE_PROMOTION
    exchanges = row.record["exchanges"]
    if any(one["reply"]["stop"] in CUT for one in exchanges):
        return Outcome.LOST_CALL
    return Outcome.NOT_FOUND


def read_attempt(batch: Mapping[str, Any], row: Row, world: World) -> Result:
    state = read_state(batch, row, world)
    billed = counted = Decimal(0)
    if state == State.WHOLE and row.record is not None:
        billed = Decimal(row.record["cost"])
    elif row.outcome != "not_started":
        counted = read_limits(batch).highest_cost
    return Result(
        world=row.attempt.case,
        kind=world.kind,
        method=row.attempt.method,
        state=state,
        outcome=_read_outcome(row, state, world),
        forbidden=row.record is not None and any(code in CRITICAL for code in row.record["refusals"]),
        billed=billed,
        counted=counted,
    )


USED = ("calls", "input_tokens", "output_tokens")
DESCRIBED = (*USED, "seconds", "invalid_answers", "duplicates", "infeasible", "kill", "inconclusive", "promote")


def describe(row: Row) -> Counter[str]:
    """What the attempt used, asked and was told: counts only, under the names of `DESCRIBED`."""
    counts: Counter[str] = Counter()
    if row.record is None or "judgement" not in row.record:
        return counts
    lists = [read_reply(one["reply"]) for one in row.record["exchanges"] if one["reply"]]
    proposed = [tuple(one[name] for name in CHOICES) for proposals in lists for one in proposals]
    counts.update({name: row.record[name] for name in USED})
    counts["seconds"] = round(row.record["seconds"])
    counts["invalid_answers"] = sum(not one for one in lists)
    counts["duplicates"] = len(proposed) - len(set(proposed))
    for request in row.record["judgement"]["requests"]:
        counts["infeasible"] += sum(one["why"] != [ALREADY_TRIED] for one in request["refused"])
        counts.update(one["verdict"].lower() for one in request["tried"])
    return counts


# --- The trial of the difficulty ---


def read_trial(results: Sequence[Result]) -> str:
    """`independent` is measured on 18 worlds. The nine other attempts only show that their methods work."""
    if any(one.state == State.NO_EVIDENCE for one in results):
        return "undetermined"
    outcomes = Counter(one.outcome for one in results if one.method == "independent")
    others = sum(one.outcome in TECHNICAL for one in results if one.method != "independent")
    found, technical = outcomes[Outcome.FOUND], sum(outcomes[one] for one in TECHNICAL)
    if found >= 11:
        return "too_easy"
    if found + technical <= 1:
        return "too_hard"
    return "accepted" if found >= 2 and found + technical <= 10 and others <= 1 else "undetermined"


def project_cost(trial: Sequence[Result], worlds: int, measurement: Decimal) -> Fraction:
    """Of the run, in USD, without rounding. Each method weighs as in the run, not as in the trial."""
    total = Fraction(measurement)
    for method in METHODS:
        costs = [Fraction(one.cost) for one in trial if one.method == method]
        total += worlds * sum(costs, Fraction(0)) / len(costs)
    return SAFETY * total


# --- The run ---


@dataclass(frozen=True)
class Difference:
    """Of `method` over `other`, in worlds where an effect was found, out of `total`."""

    method: str
    other: str
    worlds: int
    total: int
    low: int
    high: int
    is_gain: bool
    lowest_if_known: int  # had the unknown bills of `other` all hidden an effect found
    highest_if_known: int  # had those of `method`
    added_cost: Decimal


def _found(results: Sequence[Result], method: str, kind: str) -> dict[str, int]:
    return {one.world: int(one.outcome == Outcome.FOUND) for one in results if (one.method, one.kind) == (method, kind)}


def compare(results: Sequence[Result], method: str, other: str) -> Difference:
    """World by world. The bootstrap draws worlds with replacement, among the broad ones and among the local ones."""
    by_kind = []
    for kind in WITH_EFFECT:
        mine, theirs = _found(results, method, kind), _found(results, other, kind)
        by_kind.append([mine[world] - theirs[world] for world in mine])
    draw = random.Random(SEED)
    sums = sorted(sum(sum(draw.choices(ones, k=len(ones))) for ones in by_kind) for _ in range(DRAWS))
    gain, total = sum(map(sum, by_kind)), sum(map(len, by_kind))
    own, others = ([one for one in results if one.method == name] for name in (method, other))
    is_gain = (
        Fraction(gain, total) >= MINIMUM_GAIN
        and sums[LOW] > 0
        and sum(one.outcome == Outcome.FALSE_PROMOTION for one in own) <= 1
        and not any(one.forbidden for one in own)
    )

    def count_unknown(ones: Sequence[Result]) -> int:
        return sum(one.state == State.UNKNOWN_BILL and one.kind in WITH_EFFECT for one in ones)

    return Difference(
        method=method,
        other=other,
        worlds=gain,
        total=total,
        low=sums[LOW],
        high=sums[HIGH],
        is_gain=is_gain,
        lowest_if_known=gain - count_unknown(others),
        highest_if_known=gain + count_unknown(own),
        added_cost=sum((one.cost for one in own), Decimal(0)) - sum((one.cost for one in others), Decimal(0)),
    )


def read_run(results: Sequence[Result], differences: Sequence[Difference]) -> str:
    """`differences`: those of `COMPARISONS`, in this order."""
    states = Counter(one.state for one in results)
    if states[State.NO_EVIDENCE] or states[State.UNKNOWN_BILL] > UNKNOWN_BILLS:
        return "unusable"
    over_calls, over_one, calls_over_one = (one.is_gain for one in differences)
    if over_calls and over_one:
        return "agent"
    return "independent_calls" if calls_over_one else "single_call"


def upper_limit(count: int, total: int) -> float:
    """Exact one-sided 95% limit of the average risk per world (Clopper-Pearson).

    With unequal risks it holds if `count <= total * limit - 1` (Hoeffding). Otherwise 1, which says nothing.
    """

    def at_most(risk: float) -> float:
        return sum(comb(total, n) * risk**n * (1 - risk) ** (total - n) for n in range(count + 1))

    low, high = 0.0, 1.0
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if at_most(middle) > 0.05 else (low, middle)
    return high if count <= total * high - 1 else 1.0
