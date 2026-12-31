"""The verdict rule of the judge: the registered intervals of a trial, turned into one of four verdicts (A0004).

It receives no observed return, expected effect, `MDE` or model output, and writes nothing, not even a log line (A0008).
A verdict is as good as its intervals: their level, and what they correct for, are not checked here.
"""

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from cvntradeag.admission import Reason, is_finite, require
from cvntradeag.charter import Charter


class Verdict(StrEnum):
    INFEASIBLE = "INFEASIBLE"
    KILL = "KILL"
    INCONCLUSIVE = "INCONCLUSIVE"
    PROMOTE = "PROMOTE"


@dataclass(frozen=True)
class Interval:
    """The registered bounds on a true effect, on the scale of the charter."""

    lower: Decimal
    upper: Decimal


@dataclass(frozen=True)
class Evidence:
    excess: Interval  # annual net return over the benchmark
    absolute: Interval | None  # annual net return; None if, and only if, the charter does not require it to be positive


def _check_interval(interval: Interval, field: str) -> None:
    require(type(interval) is Interval, field)
    require(is_finite(interval.lower), f"{field}.lower")
    require(is_finite(interval.upper), f"{field}.upper")
    require(interval.lower < interval.upper, field)


def _check_request(charter: Charter, reasons: tuple[Reason, ...], evidence: Evidence | None) -> None:
    require(type(charter) is Charter, "charter")
    require(type(reasons) is tuple and all(type(reason) is Reason for reason in reasons), "reasons")
    if evidence is None:
        require(bool(reasons), "evidence")
        return
    require(type(evidence) is Evidence and not reasons, "evidence")  # a refused hypothesis has no result to show
    _check_interval(evidence.excess, "excess")
    require((evidence.absolute is not None) == charter.absolute_return_required, "absolute")
    if evidence.absolute is not None:
        _check_interval(evidence.absolute, "absolute")


def _required(charter: Charter, evidence: Evidence) -> dict[str, tuple[Interval, Decimal]]:
    """Each required effect, with its threshold."""
    required = {"excess": (evidence.excess, charter.e_min)}
    if evidence.absolute is not None:
        required["absolute"] = (evidence.absolute, Decimal(0))
    return required


def excluded_effects(charter: Charter, evidence: Evidence) -> tuple[str, ...]:
    """The required effects that the evidence excludes. One is enough for `KILL`. The request is already checked."""
    required = _required(charter, evidence).items()
    return tuple(name for name, (interval, threshold) in required if interval.upper < threshold)


def verdict(charter: Charter, reasons: tuple[Reason, ...], evidence: Evidence | None) -> Verdict:
    """The verdict on a hypothesis, from the answer of the filter at admission and the evidence of its trial."""
    _check_request(charter, reasons, evidence)
    if evidence is None:
        return Verdict.INFEASIBLE
    if excluded_effects(charter, evidence):
        return Verdict.KILL
    if all(interval.lower > threshold for interval, threshold in _required(charter, evidence).values()):
        return Verdict.PROMOTE
    return Verdict.INCONCLUSIVE
