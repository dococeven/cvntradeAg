"""The rules of the admission filter, at each limit and beside it. The reference cases are in `tests/controls/`."""

from dataclasses import replace
from decimal import Decimal, localcontext
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from cvntradeag.admission import REMEDIES, AdmissionError, Reason, Screening, refusal_reasons
from cvntradeag.charter import load_charter

CHARTER = load_charter(Path(__file__).parent / "controls" / "dry_run_charter.toml")  # E_min 2, cap 10
FAMILY = "dummy-family"
NAMES = ("data_rights", "coverage", "causality", "judge_qualified")
STEP = Decimal("1e-20")
READY = Screening(data_rights=True, coverage=True, causality=True, judge_qualified=True, mde=Decimal(6))
UNQUALIFIED = replace(READY, judge_qualified=False)


def reasons(effect: str | Decimal, screening: Screening = READY, family: str = FAMILY) -> tuple[str, ...]:
    return refusal_reasons(CHARTER, family, Decimal(effect), screening)


def with_mde(mde: str | Decimal) -> Screening:
    return replace(READY, mde=Decimal(mde))


@pytest.mark.parametrize(
    ("effect", "mde", "expected"),
    [
        (Decimal(6), "6", ()),
        (6 - STEP, "6", ("effect_below_mde",)),
        (Decimal(10), "6", ()),
        (10 + STEP, "6", ("effect_above_cap",)),
        (Decimal(10), "10", ()),
        (Decimal(8), 2 + STEP, ()),
        (Decimal(8), "2", ("mde_not_above_e_min",)),
        (Decimal(0), "6", ("effect_below_mde",)),
        (Decimal(-1), "6", ("effect_below_mde",)),
    ],
)
def test_each_limit(effect: Decimal, mde: str | Decimal, expected: tuple[str, ...]) -> None:
    assert reasons(effect, with_mde(mde)) == expected


@pytest.mark.parametrize("holds", list(product([True, False], repeat=4)))
def test_the_prerequisites_that_do_not_hold_are_the_reasons(holds: tuple[bool, ...]) -> None:
    given = dict(zip(NAMES, holds, strict=True))
    screening = Screening(**given, mde=Decimal(6))
    assert reasons("8", screening) == tuple(name for name, value in given.items() if not value)


@pytest.mark.parametrize(
    ("effect", "screening", "family", "expected"),
    [
        ("11", with_mde("12"), FAMILY, ("effect_above_cap", "effect_below_mde")),  # no effect of this family can pass
        ("5", replace(READY, coverage=False), "other", ("coverage", "family_unknown", "effect_below_mde")),
        ("8", READY, "other", ("family_unknown",)),
        ("0", with_mde("2"), FAMILY, ("mde_not_above_e_min",)),
        ("0", UNQUALIFIED, FAMILY, ("judge_qualified",)),
        ("0", replace(UNQUALIFIED, mde=None), FAMILY, ("judge_qualified",)),
        (
            "11",
            replace(UNQUALIFIED, mde=Decimal(1)),
            FAMILY,
            ("judge_qualified", "mde_not_above_e_min", "effect_above_cap"),
        ),
    ],
)
def test_all_the_reasons_that_apply_and_no_false_one(
    effect: str, screening: Screening, family: str, expected: tuple[str, ...]
) -> None:
    assert reasons(effect, screening, family) == expected


BAD_EFFECTS = [Decimal("NaN"), Decimal("sNaN"), Decimal("Infinity"), Decimal("-Infinity"), 87.5, 87, True, "87", None]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        *(("expected_effect", value) for value in BAD_EFFECTS),
        *(("mde", value) for value in BAD_EFFECTS),  # None: the judge is qualified here
        *(("family", value) for value in ("", "  ", None, 87)),
        *((name, value) for name in NAMES for value in (None, 1, "87")),
        *(("charter", value) for value in (None, vars(CHARTER), SimpleNamespace(**vars(CHARTER)))),
        *(("screening", value) for value in (None, vars(READY), SimpleNamespace(**vars(READY)))),
        ("screening", SimpleNamespace(**vars(READY) | {"coverage": False})),  # would otherwise be a refusal
    ],
)
def test_a_malformed_request_is_an_error_and_not_a_refusal(field: str, value: Any) -> None:
    request: dict[str, Any] = {"charter": CHARTER, "family": FAMILY, "expected_effect": Decimal(8), "screening": READY}
    if field in request:
        request[field] = value
    else:
        request["screening"] = replace(READY, **{field: value})
    with localcontext() as context, pytest.raises(AdmissionError) as caught:
        context.clear_traps()  # a comparison with NaN is then false instead of an exception
        refusal_reasons(**request)
    assert caught.value.field == field
    assert str(caught.value) == f"code=admission_request field={field}"


def test_a_malformed_request_comes_before_any_refusal() -> None:
    with pytest.raises(AdmissionError):
        reasons("8", replace(READY, data_rights=False, mde=None), "other")


def test_each_reason_has_a_remedy_without_a_figure() -> None:
    assert list(REMEDIES) == list(Reason)
    assert not any(character.isdigit() for remedy in REMEDIES.values() for character in remedy)
