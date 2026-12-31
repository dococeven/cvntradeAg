"""The rules and the answers of the dry run are those reviewed before the judge was written (`CVN-N018-EA-S03`)."""

import hashlib
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag.admission import PREREQUISITES, Screening, refusal_reasons
from cvntradeag.answers import parse
from cvntradeag.charter import load_charter
from cvntradeag.verdict import Evidence, Interval, verdict

HERE = Path(__file__).parent
CHARTER, REFERENCE = HERE / "dry_run_charter.toml", HERE / "reference_verdicts.json"
FROZEN = {
    CHARTER: "36e2aff78201d5433f48d53cee9288224869cf2700411d7c481e4cef731dff03",  # pragma: allowlist secret
    REFERENCE: "fd16505e2d365ecffdaa72f1f87696f6b7d6a211cdf0a37e69468dc62b307eca",  # pragma: allowlist secret
}


def reference() -> Any:
    return parse(REFERENCE.read_text(encoding="utf-8"))


def cases() -> dict[str, dict[str, Any]]:
    table = reference()["cases"]
    by_id = {case["id"]: case for case in table}
    assert len(by_id) == len(table) == 11
    return by_id


@pytest.mark.parametrize("path", FROZEN, ids=lambda path: path.name)
def test_the_file_is_the_reviewed_one(path: Path) -> None:
    """A change goes back to the committee with a new version of the charter, or a corrected case."""
    assert hashlib.sha256(path.read_bytes()).hexdigest() == FROZEN[path]


def test_the_table_uses_the_thresholds_of_the_charter() -> None:
    table = reference()
    charter = load_charter(CHARTER)
    assert (table["e_min"], [table["cap"]]) == (charter.e_min, list(charter.caps.values()))


def test_a_refusal_reveals_no_performance_and_every_verdict_is_covered() -> None:
    for case in cases().values():
        assert (case["interval"] is None) == (case["verdict"] == "INFEASIBLE")
        assert case["interval"] is None or case["interval"][0] < case["interval"][1]
    assert {case["verdict"] for case in cases().values()} == {"INFEASIBLE", "KILL", "INCONCLUSIVE", "PROMOTE"}


def test_the_four_cases_of_a0004_are_there() -> None:
    table = cases()
    assert (table["R01"]["expected_effect"], table["R01"]["verdict"]) == (4, "INFEASIBLE")
    given = {name: (table[name]["interval"], table[name]["verdict"]) for name in ("R06", "R07", "R08")}
    assert given == {"R06": ([-1, 5], "INCONCLUSIVE"), "R07": ([-3, 1], "KILL"), "R08": ([3, 9], "PROMOTE")}
    assert {table[name]["mde"] for name in ("R01", *given)} == {6}


def test_the_judge_gives_the_reviewed_reasons_and_verdicts() -> None:
    charter = load_charter(CHARTER)
    (family,) = charter.caps
    expected = {
        "R01": ("effect_below_mde",),
        "R03": ("mde_not_above_e_min",),
        "R04": ("effect_above_cap",),
        "R05": ("data_rights",),
    }
    for case_id, case in cases().items():
        holds = {name: name not in case["missing"] for name in PREREQUISITES}
        screening = Screening(**holds, mde=Decimal(case["mde"]))
        reasons = refusal_reasons(charter, family, Decimal(case["expected_effect"]), screening)
        assert reasons == expected.get(case_id, ())
        assert bool(reasons) == (case["verdict"] == "INFEASIBLE")
        bounds = case["interval"]
        evidence = Evidence(Interval(*map(Decimal, bounds)), None) if bounds else None
        assert verdict(charter, reasons, evidence) == case["verdict"]
