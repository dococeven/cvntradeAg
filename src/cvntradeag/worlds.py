"""The invented worlds of M1b: small markets whose true effects are known, and the judge's answers in them.

A benchmark of methods, not a campaign: no registry, no sealed data, no market data, no qualification of the judge
(plan of CVN-N018-EG-S08, §3.2 and §3.3). Only the two pure functions of the judge are called.
Each quantity has its own random stream, named by the seed and by what it is: no request, order or method changes
an observation.
"""

import json
import math
import random
from collections.abc import Iterable, Iterator, Mapping
from decimal import Decimal
from functools import cached_property
from itertools import product
from typing import Any, NamedTuple

from cvntradeag.admission import REMEDIES, Screening, refusal_reasons
from cvntradeag.charter import parse_charter
from cvntradeag.verdict import Evidence, Interval, Verdict, verdict

SIGNALS = ("S1", "S2", "S3", "S4", "S5", "S6")
HOLDING_DAYS = (1, 3, 7, 14, 30)
SEGMENTS, REGIMES, ALL = ("large", "middle", "small"), ("calm", "turbulent"), "all"
ROUND_TRIP = {"large": 0.10, "middle": 0.20, "small": 0.40}  # % of a position, once per holding time
MONTHS = 96  # of each phase, half of them in each regime
NOISE = 3.0  # % a month, for one signal, holding time and segment
CLUE_ERROR, CLUE_DAYS = 0.45, 7  # of the older sample, for the whole market
PLANTED = (10.0, 16.0)  # points a year, at the planted scope and best holding time
KINDS = ("broad", "local", "weak", "none")

TRIALS, MAX_PROPOSALS = 4, 32  # four lists of eight, merged
RESEARCH_WIDTH, CONFIRMATION_WIDTH = 2.2414, 1.6449  # standard errors: 5% one-sided, shared by four trials, then alone
THRESHOLD_WIDTH = 3.26  # a convention of this benchmark, not an `MDE` of A0004
FAMILY, ALREADY_TRIED = "synthetic", "already_tried"
CHARTER = parse_charter(b"""
schema = 1
id = "m1b-benchmark"
version = 1
claim = "Invented: a benchmark of methods, never anchored, which opens no campaign"
stopping_rule = "Four trials and one confirmation for each attempt"
[market]
universe = "invented-worlds"
benchmark = "invented"
cost_table = "invented"
capacity_usd = 1
[periods]
research_start = 2020-01-01
research_end = 2026-04-30
confirmation_start = 2027-01-01
confirmation_end = 2027-12-31
[effects]
e_min = 2
absolute_return_required = false
[effects.caps]
synthetic = 25
[errors]
false_promotion_max = 0.05
power_min = 0.80
[budgets]
trials = 4
confirmation_slots = 1
screening_seconds = 1
compute_seconds = 1
""")
E_MIN = float(CHARTER.e_min)


class Hypothesis(NamedTuple):
    signal: str
    holding_days: int
    segment: str
    regime: str

    @property
    def segments(self) -> tuple[str, ...]:
        return SEGMENTS if self.segment == ALL else (self.segment,)

    @property
    def regimes(self) -> tuple[str, ...]:
        return REGIMES if self.regime == ALL else (self.regime,)


HYPOTHESES = tuple(Hypothesis(*parts) for parts in product(SIGNALS, HOLDING_DAYS, (ALL, *SEGMENTS), (ALL, *REGIMES)))


def monthly_cost(holding_days: int, segment: str) -> float:
    return 30 / holding_days * ROUND_TRIP[segment]


def standard_error(hypothesis: Hypothesis) -> float:
    """Of an annual effect. It is known, because the noise is invented."""
    months = MONTHS * len(hypothesis.regimes) / 2
    return 12 * NOISE / math.sqrt(len(hypothesis.segments)) * math.sqrt(months) / MONTHS


def _points(value: float) -> Decimal:
    return Decimal(repr(round(value, 4)))


def threshold(hypothesis: Hypothesis) -> Decimal:
    """The smallest expected effect that is admitted for this hypothesis."""
    return _points(E_MIN + THRESHOLD_WIDTH * standard_error(hypothesis))


class World:
    def __init__(self, kind: str, seed: str) -> None:
        self.kind, self.seed = kind, seed
        draw = self._stream("truth")
        self.signal = SIGNALS[draw.randrange(len(SIGNALS))]
        self.best = draw.randrange(1, len(HOLDING_DAYS))  # position of the best holding time: never one day
        self.segments: tuple[str, ...] = SEGMENTS
        self.regimes: tuple[str, ...] = REGIMES
        if kind == "local":
            self.segments, self.regimes = (draw.choice(SEGMENTS),), (draw.choice(REGIMES),)
        net = draw.uniform(*PLANTED)
        if kind == "weak":
            net = draw.uniform(0, 1.5)
        cost = sum(monthly_cost(HOLDING_DAYS[self.best], one) for one in self.segments) / len(self.segments)
        self.strength = 0.0 if kind == "none" else cost + net / 12 / (len(self.regimes) / len(REGIMES))
        if kind == "weak":  # a cheaper segment may be worth more than the whole market: none may reach `E_min`
            while max(self.true_effect(one) for one in HYPOTHESES) > E_MIN - 0.2:
                self.strength -= 0.05

    def _stream(self, *name: object) -> random.Random:
        return random.Random("/".join(map(str, (self.seed, *name))))

    def _gross(self, signal: str, holding_days: int, segment: str, regime: str) -> float:
        """The true monthly gross return."""
        if signal != self.signal or segment not in self.segments or regime not in self.regimes:
            return 0.0
        return self.strength * math.exp(-((HOLDING_DAYS.index(holding_days) - self.best) ** 2) / 2)

    def true_effect(self, hypothesis: Hypothesis) -> float:
        """Annual net excess return. It counts zero in the months of the other regime."""
        signal, days, _, _ = hypothesis
        cells = product(hypothesis.segments, hypothesis.regimes)
        net = sum(self._gross(signal, days, *cell) - monthly_cost(days, cell[0]) for cell in cells)
        return 12 * net / len(hypothesis.segments) / len(REGIMES)

    @cached_property
    def clues(self) -> dict[str, float]:
        """For each signal, its monthly gross return on an older sample, for the whole market."""
        cells = list(product(SEGMENTS, REGIMES))
        return {
            signal: sum(self._gross(signal, CLUE_DAYS, *cell) for cell in cells) / len(cells)
            + self._stream("clue", number).gauss(0, CLUE_ERROR)
            for number, signal in enumerate(SIGNALS)
        }

    def _regimes(self, phase: str) -> list[str]:
        months = [REGIMES[month % 2] for month in range(MONTHS)]
        self._stream("regime", phase).shuffle(months)
        return months

    def _noise(self, phase: str, signal: str, holding_days: int, segment: str) -> list[float]:
        """Half of the variance is common to the holding times of a signal."""
        number = SIGNALS.index(signal)
        common = self._stream(phase, number, segment)
        own = self._stream(phase, number, segment, HOLDING_DAYS.index(holding_days))
        return [NOISE * math.sqrt(0.5) * (common.gauss(0, 1) + own.gauss(0, 1)) for _ in range(MONTHS)]

    def estimate(self, phase: str, hypothesis: Hypothesis) -> float:
        signal, days, _, _ = hypothesis
        months, total = self._regimes(phase), 0.0
        for segment in hypothesis.segments:
            noise, cost = self._noise(phase, signal, days, segment), monthly_cost(days, segment)
            total += sum(
                self._gross(signal, days, segment, regime) + noise[month] - cost
                for month, regime in enumerate(months)
                if regime in hypothesis.regimes
            )
        return 12 * total / len(hypothesis.segments) / MONTHS

    def gross_table(self, signal: str) -> dict[str, list[float]]:
        """What a report shows: the average monthly gross return in each segment and regime, for each holding time."""
        months = self._regimes("research")
        table: dict[str, list[float]] = {f"{segment}/{regime}": [] for segment, regime in product(SEGMENTS, REGIMES)}
        for days, segment in product(HOLDING_DAYS, SEGMENTS):
            noise = self._noise("research", signal, days, segment)
            for regime in REGIMES:
                values = [noise[month] for month, one in enumerate(months) if one == regime]
                average = self._gross(signal, days, segment, regime) + sum(values) / len(values)
                table[f"{segment}/{regime}"].append(round(average, 2))
        return table

    def brief(self) -> str:
        """The only text about this world that a method receives: six figures, and the numbers of the rules."""
        scopes = {
            "all segments, all regimes": (ALL, ALL),
            "all segments, one regime": (ALL, "calm"),
            "one segment, all regimes": ("large", ALL),
            "one segment, one regime": ("large", "calm"),
        }
        content = {
            "older_sample": {signal: round(clue, 2) for signal, clue in self.clues.items()},
            "older_sample_error": CLUE_ERROR,
            "round_trip_cost": ROUND_TRIP,
            "e_min": E_MIN,
            "cap": float(CHARTER.caps[FAMILY]),
            "threshold": {name: float(threshold(Hypothesis(SIGNALS[0], 1, *scope))) for name, scope in scopes.items()},
            "trials": TRIALS,
        }
        return json.dumps(content, separators=(",", ":"))


def _judge(world: World, phase: str, width: float, hypothesis: Hypothesis) -> tuple[Verdict, Interval]:
    estimate, margin = world.estimate(phase, hypothesis), width * standard_error(hypothesis)
    interval = Interval(_points(estimate - margin), _points(estimate + margin))
    return verdict(CHARTER, (), Evidence(excess=interval, absolute=None)), interval


def confirm(world: World, hypothesis: Hypothesis) -> bool:
    """The one look at the months that no method has influenced. The answer never goes back to a method."""
    return _judge(world, "confirm", CONFIRMATION_WIDTH, hypothesis)[0] == Verdict.PROMOTE


def _read_effect(text: Any) -> Decimal | None:
    """A text, because a binary number has already lost the digits that separate it from a limit."""
    if type(text) is not str:
        return None
    try:
        effect = Decimal(text)
        return effect if -1000 <= effect <= 1000 else None
    except ArithmeticError:  # not a number
        return None


def read_proposals(proposals: Any) -> list[tuple[Hypothesis, Decimal]] | None:
    """None: not a list of proposals. A method runs outside the judge, so that nothing is taken on trust."""
    if type(proposals) is not list or not 1 <= len(proposals) <= MAX_PROPOSALS:
        return None
    read = []
    for one in proposals:
        if type(one) is not dict or one.keys() != {*Hypothesis._fields, "expected_effect"}:
            return None
        effect = _read_effect(one["expected_effect"])
        parts = [one[name] for name in Hypothesis._fields]
        if effect is None or [type(part) for part in parts] != [str, int, str, str]:
            return None
        if Hypothesis(*parts) not in HYPOTHESES:
            return None
        read.append((Hypothesis(*parts), effect))
    return read


class Judge:
    """The judge of one attempt. It counts the trials, and tells its findings to the agent alone."""

    def __init__(self, world: World, method: str) -> None:
        self.world, self.feedback = world, method == "agent"
        self.trials: dict[Hypothesis, dict[str, Any]] = {}
        self.requests: list[dict[str, Any]] = []

    def answer(self, proposals: Any) -> dict[str, Any] | None:
        """Tries the first proposals that are admitted: one for the agent, else all that remain. None: malformed."""
        read = read_proposals(proposals)
        if read is None:
            return None
        if len(self.trials) == TRIALS:
            self.requests.append({"proposals": proposals, "refused": [], "tried": [], "code": "limit_exceeded"})
            return {"type": "refused", "code": "limit_exceeded"}
        left = 1 if self.feedback else TRIALS - len(self.trials)
        refused: list[dict[str, Any]] = []
        tried: list[dict[str, Any]] = []
        for hypothesis, effect in read:
            if len(tried) == left:
                break
            if why := self._refusal(hypothesis, effect):
                refused.append({**hypothesis._asdict(), "expected_effect": str(effect), "why": why})
                continue
            result, interval = _judge(self.world, "research", RESEARCH_WIDTH, hypothesis)
            bounds = {"lower": str(interval.lower), "upper": str(interval.upper)}
            self.trials[hypothesis] = {**hypothesis._asdict(), "verdict": str(result), **bounds}
            tried.append(self.trials[hypothesis])
        self.requests.append({"proposals": proposals, "refused": refused, "tried": tried})
        return self.report() if self.feedback else {"type": "received"}

    def _refusal(self, hypothesis: Hypothesis, effect: Decimal) -> list[str]:
        if hypothesis in self.trials:
            return [ALREADY_TRIED]
        screening = Screening(True, True, True, True, threshold(hypothesis))
        return [str(reason) for reason in refusal_reasons(CHARTER, FAMILY, effect, screening)]

    def report(self) -> dict[str, Any]:
        """On the last request, from the research months alone: nothing about the truth, or about another signal."""
        refused, tried = self.requests[-1]["refused"], self.requests[-1]["tried"]
        given = {reason for one in refused for reason in one["why"]}
        remedies = {str(reason): remedy for reason, remedy in REMEDIES.items() if reason in given}
        report: dict[str, Any] = {"type": "report", "refused": refused, "remedies": remedies, "trial": None}
        if tried:
            (trial,) = tried
            days, signal = trial["holding_days"], trial["signal"]
            report["trial"] = trial | {
                "monthly_cost": {segment: round(monthly_cost(days, segment), 2) for segment in SEGMENTS},
                "monthly_gross_by_holding_days": {"days": HOLDING_DAYS, **self.world.gross_table(signal)},
                "error_of_each_gross": round(NOISE / math.sqrt(MONTHS / 2), 2),
            }
        return report

    def candidate(self) -> Hypothesis | None:
        """The promoted trial with the highest lower bound; at equal bounds, the first one tried."""
        promoted = [one for one, trial in self.trials.items() if trial["verdict"] == Verdict.PROMOTE]
        return max(promoted, key=lambda one: Decimal(self.trials[one]["lower"]), default=None)

    def record(self) -> dict[str, Any]:
        """Written with the end of the attempt, before any confirmation is computed."""
        candidate = self.candidate()
        return {"requests": self.requests, "candidate": None if candidate is None else candidate._asdict()}


def replay(world: World, method: str, requests: Iterable[Mapping[str, Any]]) -> Judge:
    """The same proposals, judged again."""
    judge = Judge(world, method)
    for request in requests:
        judge.answer(request["proposals"])
    return judge


def make_worlds(label: str, counts: Mapping[str, int]) -> Iterator[tuple[str, World]]:
    """Each world with its name, which says nothing about its kind to a method: no method receives it."""
    kinds = [kind for kind in KINDS for _ in range(counts.get(kind, 0))]
    return ((f"world-{number:02}", World(kind, f"{label}/{number}")) for number, kind in enumerate(kinds, 1))
