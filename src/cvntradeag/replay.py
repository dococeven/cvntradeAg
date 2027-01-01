"""The replay of a campaign: the recorded hypotheses are measured and judged again (Need, K3).

It shows that a decision is reproducible, not that it is right: the same measure is run twice. It only reads the
registry, and logs nothing. The sealed data is never measured again: a confirmation is judged from its record.
"""

from collections.abc import Callable
from copy import deepcopy
from decimal import ROUND_UP, Context, Decimal

from cvntradeag.journal import RegistryError
from cvntradeag.registry import Hypothesis, Trial, held
from cvntradeag.verdict import Evidence, verdict

TOLERANCE = Decimal("0.000001")  # percentage points, included, on each bound; the verdict has none
# Rounded away from zero, a difference above the tolerance never comes down to it. The context of the caller could.
AWAY = Context(prec=28, rounding=ROUND_UP, traps=[])


def _bounds(evidence: Evidence) -> list[Decimal]:
    intervals = (evidence.excess, evidence.absolute)
    return [bound for interval in intervals if interval is not None for bound in (interval.lower, interval.upper)]


def _is_near(recorded: Decimal, measured: Decimal) -> bool:
    return AWAY.subtract(max(recorded, measured), min(recorded, measured)) <= TOLERANCE


def replay(campaign: str, measure: Callable[[Hypothesis], Evidence]) -> tuple[Trial, ...]:
    """The trials that were measured again, or an error at the first one that differs. Empty: nothing was measured."""
    with held(campaign) as open_one:  # every line is checked here: refusals and confirmations are judged again
        charter = open_one.state.rules()
        judged = [(trial, trial.evidence) for trial in open_one.state.trials.values() if trial.evidence is not None]
    # The lock is free: a long measure does not stop the campaign.
    for trial, recorded in judged:
        try:
            measured = measure(deepcopy(trial.hypothesis))  # whatever the measure does to it, the record is returned
        except Exception:  # noqa: BLE001 -- any error of the measure may quote the data; a coded one replaces it
            raise RegistryError("measure_failed") from None
        if verdict(charter, trial.reasons, measured) is not trial.verdict:
            raise RegistryError("verdict_not_reproduced")
        if not all(map(_is_near, _bounds(recorded), _bounds(measured), strict=True)):
            raise RegistryError("metric_not_reproduced")
    return tuple(trial for trial, _ in judged)
