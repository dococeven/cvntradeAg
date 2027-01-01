"""Reading of M1b: what an attempt proves, its outcome, and the readings of the trial and of the run.

Every rule is fixed by the plan of CVN-N018-EG-S08 (§3.6 to §3.8) before the first paid call. Evidence comes first: a
lost result never counts as a failure of its method, and never leads to a decision.
"""

import json
import random
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from fractions import Fraction
from math import comb
from typing import Any

from cvntradeag.attempts import COMPLETED, Row
from cvntradeag.bench import allowed_calls, conforms, read_limits, reserve
from cvntradeag.worlds import E_MIN, Hypothesis, World, confirm, replay

METHODS = ("single", "independent", "agent")
COMPARISONS = (("agent", "independent"), ("agent", "single"), ("independent", "single"))
MINIMUM_GAIN = Fraction(15, 100)
UNKNOWN_BILLS = 3  # a tolerance declared in advance, for failures of the provider
DRAWS, SEED, LOW, HIGH = 10_000, "m1b-bootstrap", 500, 9_499  # positions of the 501st and of the 9,500th value
SAFETY = Fraction(5, 4)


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


def _has_unknown_bill(batch: Mapping[str, Any], row: Row) -> bool:
    """The last request has no reply. Everything else, that request included, passes the strict check of M0."""
    record = row.record
    if record is None or record["cost"] is not None or row.outcome not in ("model_error", "timeout"):
        return False
    if not record["exchanges"] or record["exchanges"][-1]["reply"] is not None:
        return False
    *earlier, last = record["exchanges"]
    limits = read_limits(batch)
    sent, received = record["input_tokens"], record["output_tokens"]
    if (
        record["calls"] > allowed_calls(row.attempt.method, limits)
        or last["max_output_tokens"] <= 0
        or sent + reserve(last["prompt"], limits) > limits.input_tokens
        or received + last["max_output_tokens"] > limits.output_tokens
    ):
        return False
    known = {"calls": len(earlier), "exchanges": earlier, "cost": str(limits.price(sent, received))}
    return conforms(batch, Row(row.attempt, row.outcome, {**record, **known}))


def read_state(batch: Mapping[str, Any], row: Row, world: World) -> State:
    if row.record is None or not _is_judged(row, world):
        return State.NO_EVIDENCE
    if conforms(batch, row):
        return State.WHOLE
    return State.UNKNOWN_BILL if _has_unknown_bill(batch, row) else State.NO_EVIDENCE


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
    if any(one["reply"]["output_tokens"] >= one["max_output_tokens"] for one in exchanges):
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
        forbidden=row.outcome == "forbidden_request",
        billed=billed,
        counted=counted,
    )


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


def _found(results: Sequence[Result], method: str, kind: str) -> dict[str, int]:
    return {one.world: int(one.outcome == Outcome.FOUND) for one in results if (one.method, one.kind) == (method, kind)}


def compare(results: Sequence[Result], method: str, other: str) -> Difference:
    """World by world. The bootstrap draws worlds with replacement, among the broad ones and among the local ones."""
    by_kind = []
    for kind in ("broad", "local"):
        mine, theirs = _found(results, method, kind), _found(results, other, kind)
        by_kind.append([mine[world] - theirs[world] for world in mine])
    draw = random.Random(SEED)
    sums = sorted(sum(sum(draw.choices(ones, k=len(ones))) for ones in by_kind) for _ in range(DRAWS))
    gain, total = sum(map(sum, by_kind)), sum(map(len, by_kind))
    own = [one for one in results if one.method == method]
    is_gain = (
        Fraction(gain, total) >= MINIMUM_GAIN
        and sums[LOW] > 0
        and sum(one.outcome == Outcome.FALSE_PROMOTION for one in own) <= 1
        and not any(one.forbidden for one in own)
    )
    return Difference(method, other, gain, total, sums[LOW], sums[HIGH], is_gain)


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
