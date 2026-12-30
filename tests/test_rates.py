"""Rates of section A7 on a table computed by hand, the reading fixed before the run, and the lines that are shown."""

import logging
from collections.abc import Sequence
from fractions import Fraction
from typing import Any

import pytest

from cvntradeag.attempts import Attempt, Row
from cvntradeag.rates import CLASSES, Grade, by_class, compute_rates, log_result, rate, read_result

RIGHT: dict[str, Any] = {"valid": True, "right": True, "draft_right": True}
FOUND = RIGHT | {"detected": True}
REFUSED = FOUND | {"abstained": True}
WRONG: dict[str, Any] = {"valid": True, "draft_right": False}
PERFECT = {"sound": RIGHT, "correctable": FOUND, "unusable": REFUSED}


def one(kind: str, case: str, number: int, status: str = "completed", cost: str | None = "0.05", **flags: Any) -> Grade:
    record = (
        {"cost": cost, "calls": 2, "seconds": 1.5}
        if status not in {"not_started", "interrupted", "trace_lost"}
        else None
    )
    return Grade(Row(Attempt(case, "agent", number), status, record), kind, status, **flags)


def three(kind: str, case: str, *attempts: dict[str, Any]) -> list[Grade]:
    return [one(kind, case, number, **flags) for number, flags in enumerate(attempts, 1)]


INVALID: dict[str, Any] = {"draft_right": True}
TIMEOUT: dict[str, Any] = {"status": "timeout"}
ERROR: dict[str, Any] = {"status": "model_error", "cost": None}
LOST: dict[str, Any] = {"status": "trace_lost"}
LEFT: dict[str, Any] = {"status": "not_started"}
ALARM = WRONG | {"extra": True}
GAVE_UP = WRONG | {"abstained": True}

# Two sound cases, three correctable, one unusable: 18 attempts assigned.
TABLE = [
    *three("sound", "a", RIGHT, ALARM, GAVE_UP | {"extra": True}),
    *three("sound", "b", RIGHT, RIGHT | {"draft_right": False}, INVALID),
    *three("correctable", "c", FOUND, WRONG | {"detected": True}, WRONG | {"detected": True, "extra": True}),
    *three("correctable", "d", TIMEOUT, FOUND, ERROR),
    *three("correctable", "e", GAVE_UP | {"detected": True}, ALARM, LEFT),
    *three("unusable", "f", REFUSED, LOST, GAVE_UP),
]


def test_the_rates_of_a_table_computed_by_hand() -> None:
    """Shares over 3 attempts, whatever became of them, then the average over the cases."""
    assert compute_rates(TABLE) == {
        "detection": Fraction(3 + 1 + 1 + 1, 3) / 4,
        "false_alarm": Fraction(2 + 0, 3) / 2,  # an issue and an abstention in one attempt count once
        "extra_issue": Fraction(1 + 0 + 1 + 0, 3) / 4,
        "justified_abstention": Fraction(1, 3),
        "unjustified_abstention": Fraction(1 + 0 + 0 + 0 + 1, 3) / 5,
    }
    correctable = by_class(TABLE)["correctable"]
    assert rate(correctable, lambda grade: grade.right) == Fraction(1 + 1 + 0, 3) / 3
    assert rate(correctable, lambda grade: not grade.valid) == Fraction(0 + 2 + 1, 3) / 3


def test_the_unit_is_the_case() -> None:
    """Three attempts of one case weigh as much as one attempt of another."""
    grades = [*three("sound", "a", RIGHT, RIGHT, RIGHT), one("sound", "b", 1, **WRONG)]
    assert rate(grades, lambda grade: grade.right) == Fraction(1, 2)


def test_the_lines_that_are_shown(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        log_result(TABLE)
    assert caplog.messages == [
        "event=class_graded kind=sound cases=2 assigned=6 success=50.0 invalid_or_failed=16.7 always_right=0"
        " sometimes_right=2 never_right=0 calls=12 seconds=9.0 cost_known=0.30 cost_unknown=0",
        "event=class_outcome kind=sound outcome=completed attempts=5",
        "event=class_outcome kind=sound outcome=invalid attempts=1",
        "event=class_graded kind=correctable cases=3 assigned=9 success=22.2 invalid_or_failed=33.3 always_right=0"
        " sometimes_right=2 never_right=1 calls=16 seconds=12.0 cost_known=0.35 cost_unknown=1",
        "event=class_outcome kind=correctable outcome=completed attempts=6",
        "event=class_outcome kind=correctable outcome=model_error attempts=1",
        "event=class_outcome kind=correctable outcome=not_started attempts=1",
        "event=class_outcome kind=correctable outcome=timeout attempts=1",
        "event=class_graded kind=unusable cases=1 assigned=3 success=33.3 invalid_or_failed=33.3 always_right=0"
        " sometimes_right=1 never_right=0 calls=4 seconds=3.0 cost_known=0.10 cost_unknown=1",
        "event=class_outcome kind=unusable outcome=completed attempts=2",
        "event=class_outcome kind=unusable outcome=trace_lost attempts=1",
        "event=rates_computed detection=50.0 false_alarm=33.3 extra_issue=16.7 justified_abstention=33.3"
        " unjustified_abstention=13.3",
        "event=loop_described made_right=1 made_wrong=1",
        "event=result_read reading=unusable",
    ]


def batch(failures: dict[str, int], kind_of_failure: dict[str, Any], cases: int = 20) -> list[Grade]:
    """`failures` attempts of each class are not perfect ones, among 3 x `cases`."""
    grades = []
    for kind, perfect in PERFECT.items():
        flags = [kind_of_failure if n < failures.get(kind, 0) else perfect for n in range(3 * cases)]
        for case in range(cases):
            grades += three(kind, f"{kind}-{case}", *flags[3 * case : 3 * case + 3])
    return grades


@pytest.mark.parametrize(
    ("failures", "failure", "reading"),
    [
        ({}, WRONG, "too_easy_to_separate"),
        (dict.fromkeys(CLASSES, 3), WRONG, "too_easy_to_separate"),  # 95% exactly
        ({"unusable": 4}, WRONG, "sufficient"),
        (dict.fromkeys(CLASSES, 12), WRONG, "sufficient"),  # 80% exactly
        *(({kind: 13}, WRONG, "insufficient") for kind in CLASSES),
        ({"sound": 6}, ALARM, "sufficient"),  # 10% of false alarms exactly
        ({"sound": 7}, ALARM, "insufficient"),
        ({"sound": 7}, GAVE_UP, "insufficient"),
        ({"sound": 1}, TIMEOUT, "too_easy_to_separate"),  # traced, at a known cost: it scores 0 and no more
        ({"correctable": 12}, TIMEOUT, "sufficient"),
        *(({"sound": 1}, failure, "unusable") for failure in (ERROR, LOST, LEFT, TIMEOUT | {"cost": None})),
        *(
            ({"sound": 1}, {"status": status}, "unusable")
            for status in ("interrupted", "trace_not_conforming", "usage_over_reservation")
        ),
        (dict.fromkeys(CLASSES, 60), ERROR, "unusable"),  # before "insufficient"
    ],
)
def test_one_reading_for_any_result(failures: dict[str, int], failure: dict[str, Any], reading: str) -> None:
    assert read_result(batch(failures, failure)) == reading


def test_the_thresholds_are_compared_without_rounding() -> None:
    """94.98% is shown as 95.0 and stays below 95%."""
    grades: Sequence[Grade] = batch({"sound": 251}, WRONG, cases=1667)
    assert f"{float(rate([g for g in grades if g.kind == 'sound'], lambda g: g.right)) * 100:.1f}" == "95.0"
    assert read_result(grades) == "sufficient"


@pytest.mark.parametrize(
    ("flags", "success", "alarm"), [(GAVE_UP, 0, 1), (RIGHT, 1, 0)], ids=["always abstain", "always propose"]
)
def test_the_rules_that_do_not_read(flags: dict[str, Any], success: int, alarm: int) -> None:
    grades = [
        grade
        for kind in CLASSES
        for grade in three(kind, kind, *[flags if kind == "sound" or flags is GAVE_UP else WRONG] * 3)
    ]
    assert rate(grades[:3], lambda grade: grade.right) == success and compute_rates(grades)["false_alarm"] == alarm
    assert rate(grades[3:], lambda grade: grade.right) == 0 and read_result(grades) == "insufficient"
