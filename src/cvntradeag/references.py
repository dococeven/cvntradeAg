"""Two scripts that know the rules of the worlds, the shares of broad and local ones, and reason by Bayes' rule.

One chooses its trials without feedback, the other reads each report. They are references, not bounds: they show on
every CI run that the worlds leave room for feedback, and they are published beside the methods (plan, §3.4).
"""

import math
from itertools import product
from typing import NamedTuple

from cvntradeag.worlds import (
    ALL,
    CLUE_DAYS,
    CLUE_ERROR,
    CONFIRMATION_WIDTH,
    E_MIN,
    HOLDING_DAYS,
    MONTHS,
    NOISE,
    PLANTED,
    REGIMES,
    RESEARCH_WIDTH,
    SEGMENTS,
    SIGNALS,
    TRIALS,
    Hypothesis,
    Judge,
    World,
    confirm,
    monthly_cost,
    standard_error,
    threshold,
)

SHARES = {"broad": 1 / 3, "local": 2 / 3}
POSITIONS = range(1, len(HOLDING_DAYS))
CELLS = tuple(product(SEGMENTS, REGIMES))


class State(NamedTuple):
    """One effect that a signal may have."""

    best: int
    cells: tuple[tuple[str, str], ...]
    strength: float
    weight: float

    def gross(self, position: int, cell: tuple[str, str]) -> float:
        return self.strength * math.exp(-((position - self.best) ** 2) / 2) if cell in self.cells else 0.0


def _states() -> list[State]:
    low, high = PLANTED
    states = []
    for spots in ([CELLS], [(cell,) for cell in CELLS]):
        share = SHARES["broad" if len(spots) == 1 else "local"] / len(POSITIONS) / len(spots) / 3
        for best, cells, part in product(POSITIONS, spots, (1 / 6, 1 / 2, 5 / 6)):
            cost = sum(monthly_cost(HOLDING_DAYS[best], segment) for segment, _ in cells) / len(cells)
            net = (low + part * (high - low)) / 12 / (1 if len(cells) > 1 else 1 / 2)
            states.append(State(best, cells, cost + net, share))
    return states


def _normal(value: float) -> float:
    return 0.5 * math.erfc(-value / math.sqrt(2))


STATES = _states()
SCOPES = [
    Hypothesis(SIGNALS[0], HOLDING_DAYS[position], segment, regime)
    for position, segment, regime in product(POSITIONS, (ALL, *SEGMENTS), (ALL, *REGIMES))
]


def _chance(scope: Hypothesis, state: State) -> float:
    """To be promoted, then confirmed."""
    position = HOLDING_DAYS.index(scope.holding_days)
    cells = list(product(scope.segments, scope.regimes))
    net = sum(state.gross(position, cell) - monthly_cost(scope.holding_days, cell[0]) for cell in cells)
    effect = 12 * net / len(scope.segments) / len(REGIMES)
    margin = (effect - E_MIN) / standard_error(scope)
    return _normal(margin - RESEARCH_WIDTH) * _normal(margin - CONFIRMATION_WIDTH) if margin > 0 else 0.0


CHANCES = [[_chance(scope, state) for state in STATES] for scope in SCOPES]
CLUES = [sum(state.gross(HOLDING_DAYS.index(CLUE_DAYS), cell) for cell in CELLS) / len(CELLS) for state in STATES]
# What a report shows, in the order of its cells and of the holding times.
TABLES = [[state.gross(p, cell) for cell in CELLS for p in range(len(HOLDING_DAYS))] for state in STATES]
CELL_ERROR = NOISE / math.sqrt(MONTHS / 2)


def _misfit(shown: list[float], expected: list[float]) -> float:
    return sum((a - b) ** 2 for a, b in zip(shown, expected, strict=True)) / 2 / CELL_ERROR**2


def play(world: World, feedback: bool) -> Judge:
    """Four trials at most, each the most likely to be promoted and confirmed."""
    judge = Judge(world, "agent" if feedback else "single")
    belief = {
        signal: [
            state.weight * math.exp((clue * mean - mean**2 / 2) / CLUE_ERROR**2)
            for state, mean in zip(STATES, CLUES, strict=True)
        ]
        for signal, clue in world.clues.items()
    }
    while len(judge.trials) < TRIALS and not (feedback and judge.candidate()):
        _, signal, number = max(
            (math.sumprod(belief[signal], chances), signal, number)
            for signal, (number, chances) in product(SIGNALS, enumerate(CHANCES))
            if SCOPES[number]._replace(signal=signal) not in judge.trials
        )
        choice = SCOPES[number]._replace(signal=signal)
        judge.answer([{**choice._asdict(), "expected_effect": float(threshold(choice))}])
        if feedback:
            shown = [value for values in world.gross_table(signal).values() for value in values]
            nothing = _misfit(shown, [0.0] * len(shown))
            # Relative to "this signal has no effect", which is what every state of another signal says.
            gains = [nothing - _misfit(shown, table) for table in TABLES]
            top = max(0.0, *gains)
            for other in SIGNALS:
                factors = gains if other == signal else [0.0] * len(STATES)
                belief[other] = [b * math.exp(gain - top) for b, gain in zip(belief[other], factors, strict=True)]
        else:
            belief[signal] = [b * (1 - chance) for b, chance in zip(belief[signal], CHANCES[number], strict=True)]
    return judge


def finds(world: World, feedback: bool) -> bool:
    candidate = play(world, feedback).candidate()
    return candidate is not None and confirm(world, candidate) and world.true_effect(candidate) > E_MIN
