"""Grades of a batch, rates of section A7 of the conventions, and the reading fixed before the hidden run.

Rates are exact fractions: nothing is rounded before the display (plan of CVN-N018-EF-S02, §3.4 and §3.5).
"""

from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from typing import Any

from cvntradeag.agent import main as agent
from cvntradeag.answers import is_right, is_valid, match_issues, parse, statement_ids
from cvntradeag.attempts import COMPLETED, Row
from cvntradeag.bench import OVER_RESERVATION, conforms
from cvntradeag.log import log_event

SUFFICIENT, TOO_EASY, FALSE_ALARMS = Fraction(80, 100), Fraction(95, 100), Fraction(10, 100)
NOT_CONFORMING = "trace_not_conforming"
# Traced at a known cost, and still no conclusion. An attempt without a record has no known cost.
BREAKS_ITS_BATCH = {NOT_CONFORMING, OVER_RESERVATION}
CLASSES = ("sound", "correctable", "unusable")


@dataclass(frozen=True)
class Grade:
    row: Row
    kind: str  # the class of the case
    status: str
    valid: bool = False
    right: bool = False
    detected: bool = False  # an issue matches
    extra: bool = False  # an issue does not match
    abstained: bool = False
    draft_right: bool | None = None  # the first draft; None if the attempt is not a completed one


def _grade_row(batch: Mapping[str, Any], row: Row, entry: Mapping[str, Any]) -> Grade:
    """Conformity, then status, then answer: a failed attempt has none, whatever it wrote before."""
    failed = row.outcome != COMPLETED
    # Such a failure makes the result unusable under its own name.
    if row.record is None or (failed and (row.record["cost"] is None or row.outcome == OVER_RESERVATION)):
        return Grade(row, entry["class"], row.outcome)
    if not conforms(batch, row):
        return Grade(row, entry["class"], NOT_CONFORMING)
    if failed:
        return Grade(row, entry["class"], row.outcome)
    ids = statement_ids(batch["briefs"][row.attempt.case])

    def scores(answer: Any) -> bool:
        return is_valid(answer, ids) and is_right(answer, entry)

    answer, exchanges = parse(row.record["output"]), row.record["exchanges"]
    draft = scores(parse(agent.parse(exchanges[0]["reply"]["text"])[1])) if exchanges else None
    valid = is_valid(answer, ids)
    matches = match_issues(answer, entry) if valid else []
    return Grade(
        row,
        entry["class"],
        COMPLETED,
        valid,
        right=scores(answer),
        detected=any(matches),
        extra=not all(matches),
        abstained=valid and answer["hypothesis"] is None,
        draft_right=draft,
    )


def grade(batch: Mapping[str, Any], rows: Iterable[Row], key: Mapping[str, Any]) -> list[Grade]:
    """One grade per assigned attempt."""
    return [_grade_row(batch, row, key[row.attempt.case]) for row in rows]


def rate(grades: Iterable[Grade], counted: Callable[[Grade], bool]) -> Fraction:
    """The share over the attempts assigned to a case, then the plain average over the cases."""
    cases: dict[str, list[bool]] = {}
    for one in grades:
        cases.setdefault(one.row.attempt.case, []).append(counted(one))
    return sum((Fraction(sum(shares), len(shares)) for shares in cases.values()), Fraction(0)) / len(cases)


def by_class(grades: Sequence[Grade]) -> dict[str, list[Grade]]:
    return {kind: [one for one in grades if one.kind == kind] for kind in CLASSES}


def compute_rates(grades: Sequence[Grade]) -> dict[str, Fraction]:
    sound, correctable, unusable = by_class(grades).values()
    return {
        "detection": rate([*correctable, *unusable], lambda one: one.detected),
        "false_alarm": rate(sound, lambda one: one.extra or one.abstained),
        "extra_issue": rate([*correctable, *unusable], lambda one: one.extra),
        "justified_abstention": rate(unusable, lambda one: one.right),
        "unjustified_abstention": rate([*sound, *correctable], lambda one: one.abstained),
    }


def _has_known_cost(one: Grade) -> bool:
    return one.row.record is not None and one.row.record["cost"] is not None


def read_result(grades: Sequence[Grade]) -> str:
    """The first condition that holds gives the only reading.

    A suspected leak is unknown here: the owner declares it, and `Unusable` then replaces this reading.
    """
    if any(one.status in BREAKS_ITS_BATCH or not _has_known_cost(one) for one in grades):
        return "unusable"
    lowest = min(rate(some, lambda one: one.right) for some in by_class(grades).values())
    if compute_rates(grades)["false_alarm"] > FALSE_ALARMS or lowest < SUFFICIENT:
        return "insufficient"
    return "too_easy_to_separate" if lowest >= TOO_EASY else "sufficient"


def _percent(share: Fraction) -> str:
    return f"{float(share * 100):.1f}"


def _log_class(kind: str, grades: Sequence[Grade]) -> None:
    right = Counter(one.row.attempt.case for one in grades if one.right)
    assigned = Counter(one.row.attempt.case for one in grades)
    always, never = sum(right[case] == assigned[case] for case in assigned), sum(not right[case] for case in assigned)
    records = [one.row.record for one in grades if one.row.record is not None]
    log_event(
        "class_graded",
        kind=kind,
        cases=len(assigned),
        assigned=len(grades),
        success=_percent(rate(grades, lambda one: one.right)),
        invalid_or_failed=_percent(rate(grades, lambda one: not one.valid)),
        always_right=always,
        sometimes_right=len(assigned) - always - never,
        never_right=never,
        calls=sum(record["calls"] for record in records),
        seconds=round(sum(record["seconds"] for record in records), 1),
        cost_known=str(sum((Decimal(one["cost"]) for one in records if one["cost"] is not None), Decimal(0))),
        cost_unknown=sum(not _has_known_cost(one) and one.status != "not_started" for one in grades),
    )
    outcomes = Counter("invalid" if one.status == COMPLETED and not one.valid else one.status for one in grades)
    for outcome, count in sorted(outcomes.items()):
        log_event("class_outcome", kind=kind, outcome=outcome, attempts=count)


def log_result(grades: Sequence[Grade]) -> None:
    """Results by class only: no line says whether one attempt is right."""
    for kind, some in by_class(grades).items():
        _log_class(kind, some)
    log_event("rates_computed", **{name: _percent(share) for name, share in compute_rates(grades).items()})
    log_event(
        "loop_described",
        made_right=sum(one.draft_right is False and one.right for one in grades),
        made_wrong=sum(one.draft_right is True and not one.right for one in grades),
    )
    log_event("result_read", reading=read_result(grades))
