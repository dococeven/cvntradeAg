"""The verdict rule, at each limit and beside it. The eleven reference cases are in `tests/controls/`."""

from dataclasses import replace
from decimal import Decimal, localcontext
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from cvntradeag.admission import Reason, RequestError
from cvntradeag.charter import Charter, load_charter
from cvntradeag.verdict import Evidence, Interval, verdict

CHARTER = load_charter(Path(__file__).parent / "controls" / "dry_run_charter.toml")  # E_min 2, no absolute return
WITH_ABSOLUTE = replace(CHARTER, absolute_return_required=True)
STEP = Decimal("1e-20")
Bounds = tuple[int | Decimal, int | Decimal]


def interval(bounds: Bounds) -> Interval:
    return Interval(*map(Decimal, bounds))


@pytest.mark.parametrize(
    ("excess", "absolute", "expected"),
    [
        pytest.param((3, 9), (1, 7), "PROMOTE", id="A01"),
        pytest.param((3, 9), (-12, -4), "KILL", id="A02"),
        pytest.param((3, 9), (-2, 6), "INCONCLUSIVE", id="A03"),
        pytest.param((3, 9), (0, 6), "INCONCLUSIVE", id="A04"),
        pytest.param((3, 9), (-6, 0), "INCONCLUSIVE", id="A05"),
        pytest.param((-3, 1), (4, 9), "KILL", id="A06"),
        pytest.param((-1, 5), (-12, -4), "KILL", id="A07"),
        pytest.param((-1, 5), (1, 7), "INCONCLUSIVE", id="A08"),
        pytest.param((-3, 1), (-12, -4), "KILL", id="A09"),
        pytest.param((2, 8), (1, 7), "INCONCLUSIVE", id="A10"),
        pytest.param((-3, 1), (-2, 6), "KILL", id="A11"),
        pytest.param((-1, 5), (-2, 6), "INCONCLUSIVE", id="A12"),
        pytest.param((3, 9), (STEP, 6), "PROMOTE", id="just above zero"),
        pytest.param((3, 9), (-STEP, 6), "INCONCLUSIVE", id="just below zero"),
        pytest.param((3, 9), (-6, -STEP), "KILL", id="all just below zero"),
        pytest.param((3, 9), (-6, STEP), "INCONCLUSIVE", id="not all below zero"),
        pytest.param((-3, 1), (-6, 0), "KILL", id="equality is local to one effect"),
    ],
)
def test_a_required_absolute_return(excess: Bounds, absolute: Bounds, expected: str) -> None:
    assert verdict(WITH_ABSOLUTE, (), Evidence(interval(excess), interval(absolute))) == expected


@pytest.mark.parametrize(
    ("excess", "expected"),
    [
        ((2, 8), "INCONCLUSIVE"),
        ((2 + STEP, 8), "PROMOTE"),
        ((2 - STEP, 8), "INCONCLUSIVE"),
        ((-3, 2), "INCONCLUSIVE"),
        ((-3, 2 - STEP), "KILL"),
        ((-3, 2 + STEP), "INCONCLUSIVE"),
    ],
)
def test_the_limits_of_the_excess_alone(excess: Bounds, expected: str) -> None:
    assert verdict(CHARTER, (), Evidence(interval(excess), None)) == expected


@pytest.mark.parametrize("charter", [CHARTER, WITH_ABSOLUTE], ids=["excess", "both"])
@pytest.mark.parametrize("reason", list(Reason))
def test_any_reason_of_the_filter_is_infeasible(reason: Reason, charter: Charter) -> None:
    assert verdict(charter, (reason,), None) == "INFEASIBLE"


GOOD = interval((3, 9))
EVIDENCE = Evidence(GOOD, GOOD)
BAD_BOUNDS: list[Any] = [
    Decimal("NaN"),
    Decimal("sNaN"),
    Decimal("Infinity"),
    Decimal("-Infinity"),
    87.5,
    87,
    True,
    "87",
    None,
]
BAD_INTERVALS: list[Any] = [
    None,
    vars(GOOD),
    SimpleNamespace(**vars(GOOD)),
    (Decimal(3), Decimal(9)),
    interval((9, 3)),
    interval((3, 3)),
]


@pytest.mark.parametrize(
    ("field", "change"),
    [
        *(("charter", {"charter": value}) for value in (None, SimpleNamespace(**vars(WITH_ABSOLUTE)))),
        *(("reasons", {"reasons": value, "evidence": None}) for value in (None, [Reason.COVERAGE], ("coverage",))),
        ("reasons", {"reasons": []}),
        *(("evidence", {"evidence": value}) for value in (None, vars(EVIDENCE), SimpleNamespace(**vars(EVIDENCE)))),
        ("evidence", {"reasons": (Reason.COVERAGE,)}),  # a refusal with a result
        *(("excess", {"evidence": replace(EVIDENCE, excess=value)}) for value in BAD_INTERVALS),
        *(("absolute", {"evidence": replace(EVIDENCE, absolute=value)}) for value in BAD_INTERVALS),
        ("absolute", {"charter": CHARTER}),  # given, and not required: it would be ignored in silence
        *(
            (f"{effect}.{bound}", {"evidence": replace(EVIDENCE, **{effect: replace(GOOD, **{bound: value})})})
            for effect in ("excess", "absolute")
            for bound in ("lower", "upper")
            for value in BAD_BOUNDS
        ),
    ],
)
def test_a_malformed_request_is_an_error_and_not_a_verdict(field: str, change: dict[str, Any]) -> None:
    request: dict[str, Any] = {"charter": WITH_ABSOLUTE, "reasons": (), "evidence": EVIDENCE} | change
    with localcontext() as context, pytest.raises(RequestError) as caught:
        context.clear_traps()  # a comparison with NaN is then false instead of an exception
        verdict(**request)
    assert str(caught.value) == f"code=judge_request field={field}"
