"""The admission filter of the judge: whether a hypothesis may be tried at all, before any trial is spent (A0004).

It receives no budget, data or result, and writes nothing, not even a log line: a refusal is a verdict (A0008).
"""

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from cvntradeag.charter import Charter


class Reason(StrEnum):
    """In the order in which reasons are given. The first four are the prerequisites, named as in `Screening`."""

    DATA_RIGHTS = "data_rights"
    COVERAGE = "coverage"
    CAUSALITY = "causality"
    JUDGE_QUALIFIED = "judge_qualified"
    MDE_NOT_ABOVE_E_MIN = "mde_not_above_e_min"
    FAMILY_UNKNOWN = "family_unknown"
    EFFECT_ABOVE_CAP = "effect_above_cap"
    EFFECT_BELOW_MDE = "effect_below_mde"


PREREQUISITES = (Reason.DATA_RIGHTS, Reason.COVERAGE, Reason.CAUSALITY, Reason.JUDGE_QUALIFIED)
REMEDIES: Mapping[Reason, str] = MappingProxyType(
    {
        Reason.DATA_RIGHTS: "Establish the right to use the data, then apply again.",
        Reason.COVERAGE: "Establish that the data covers the universe and the periods, then apply again.",
        Reason.CAUSALITY: "Make the strategy pass the causal checks, then apply again.",
        Reason.JUDGE_QUALIFIED: "Qualify the release of the judge, then apply again.",
        Reason.MDE_NOT_ABOVE_E_MIN: "Correct and requalify the judge: its procedure does not test against E_min.",
        Reason.FAMILY_UNKNOWN: "Use a family of the charter, or wait for a charter that declares this one.",
        Reason.EFFECT_ABOVE_CAP: "Justify an effect within the cap, which does not change during the campaign.",
        Reason.EFFECT_BELOW_MDE: "Get more data or a less noisy design, so that the MDE falls. "
        "A larger expected effect needs a new independent justification.",
    }
)


class AdmissionError(ValueError):
    """A malformed request, which is not a refusal. It names the field, never its value (A0007 invariant 1)."""

    def __init__(self, field: str) -> None:
        super().__init__(f"code=admission_request field={field}")
        self.field = field


@dataclass(frozen=True)
class Screening:
    """What the judge established before the trial. Effects are on the scale and horizon of the charter."""

    data_rights: bool
    coverage: bool
    causality: bool
    judge_qualified: bool
    mde: Decimal | None  # for the family; None only if the judge is not qualified


def _require(condition: bool, field: str) -> None:
    if not condition:
        raise AdmissionError(field)


def _is_effect(value: Any) -> bool:
    return type(value) is Decimal and value.is_finite()


def _check_request(charter: Charter, family: str, expected_effect: Decimal, screening: Screening) -> None:
    """Before any comparison: that of a NaN raises or is false, depending on the decimal context."""
    _require(type(charter) is Charter, "charter")
    _require(type(screening) is Screening, "screening")
    _require(type(family) is str and bool(family.strip()), "family")
    _require(_is_effect(expected_effect), "expected_effect")
    for name in PREREQUISITES:
        _require(type(getattr(screening, name)) is bool, name)
    _require(_is_effect(screening.mde) or (screening.mde is None and not screening.judge_qualified), "mde")


def refusal_reasons(
    charter: Charter, family: str, expected_effect: Decimal, screening: Screening
) -> tuple[Reason, ...]:
    """Every reason to refuse, in the order of `Reason`. Empty: admitted. Otherwise the verdict is `INFEASIBLE`."""
    _check_request(charter, family, expected_effect, screening)
    mde, cap = screening.mde, charter.caps.get(family)
    mde_too_low = mde is not None and mde <= charter.e_min
    reasons = [name for name in PREREQUISITES if not getattr(screening, name)]
    if mde_too_low:
        reasons.append(Reason.MDE_NOT_ABOVE_E_MIN)
    if cap is None:
        reasons.append(Reason.FAMILY_UNKNOWN)
    elif expected_effect > cap:
        reasons.append(Reason.EFFECT_ABOVE_CAP)
    # An MDE that is not qualified, or not above E_min, means nothing: a comparison with it would be a false reason.
    if mde is not None and screening.judge_qualified and not mde_too_low and expected_effect < mde:
        reasons.append(Reason.EFFECT_BELOW_MDE)
    return tuple(reasons)
