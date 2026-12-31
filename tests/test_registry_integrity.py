"""Files that say something impossible: no operation goes on, whatever their hashes."""

import shutil
import sqlite3
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import registry
from cvntradeag.journal import EMPTY, RegistryError, locked
from cvntradeag.reader import open_once
from cvntradeag.registry import (
    ACCESS_LOG,
    REGISTRY,
    authorize_opening,
    close_campaign,
    open_campaign,
    record_confirmation,
    record_confirmation_failure,
    record_failure,
    record_result,
    request_trial,
)
from tests.campaigns import (
    ID,
    PROMOTED,
    READY,
    ask,
    authorized,
    file,
    forge,
    hypothesis,
    lines,
    promote,
    refused,
    unreachable,
)
from tests.conftest import CHARTER


def request_line(name: str, **changes: Any) -> dict[str, Any]:
    """The fields of an admitted request, as the registry writes them."""
    asked = hypothesis(name)
    return {
        "access": EMPTY,
        "hypothesis": {**vars(asked), "expected_annual_excess": "8"},
        "claim": asked.claim,
        "screening": {**vars(READY), "mde": "6"},
        "outcome": "reserved",
        "reasons": [],
        "verdict": None,
    } | changes


EVIDENCE = {"excess": ["3", "9"], "absolute": None}
DECIDED = {"access": EMPTY, "trial": 1, "evidence": EVIDENCE, "excluded": [], "verdict": "PROMOTE"}
READ = {"sha256": "0" * 64, "size": 0}


def without(line: dict[str, Any], field: str) -> dict[str, Any]:
    return {name: value for name, value in line.items() if name != field}


@pytest.mark.parametrize(
    ("kind", "fields"),
    [
        ("requested", request_line("d")),  # a fourth debit
        ("requested", request_line("d", outcome="exhausted", reasons=["coverage"])),
        ("requested", request_line("d", outcome="refused", reasons=["SENTINEL"], verdict="INFEASIBLE")),
        ("judged", DECIDED | {"trial": 4}),
        ("judged", DECIDED | {"verdict": "SENTINEL"}),
        ("opened", {"access": EMPTY, "charter": CHARTER.decode()}),
        ("SENTINEL", {"access": EMPTY}),
        ("closed", {}),
        ("closed", {"access": EMPTY}),
    ],
)
def test_right_hashes_do_not_make_a_line_acceptable(campaign: str, kind: str, fields: dict[str, Any]) -> None:
    for name in "abc":
        ask(name)
    forge(REGISTRY, kind, **fields)
    with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
        record_failure(ID, 1, "interrupted")


REFUSED = request_line(
    "b",
    screening=request_line("b")["screening"] | {"coverage": False},
    outcome="refused",
    reasons=["coverage"],
    verdict="INFEASIBLE",
)
INCOMPLETE = [
    *(("requested", without(request_line("b"), name)) for name in request_line("b")),
    *(
        ("requested", request_line("b") | {"hypothesis": given})
        for given in (
            None,
            without(request_line("b")["hypothesis"], "justification"),
            request_line("b")["hypothesis"] | {"justification": ""},
            request_line("b")["hypothesis"] | {"expected_annual_excess": 8},
            request_line("b")["hypothesis"] | {"expected_annual_excess": "NaN"},
            request_line("c")["hypothesis"],  # not the one of the claim
        )
    ),
    *(
        ("requested", request_line("b") | {"screening": given})
        for given in (
            None,
            without(request_line("b")["screening"], "coverage"),
            request_line("b")["screening"] | {"coverage": "yes"},
            request_line("b")["screening"] | {"mde": None},
            request_line("b")["screening"] | {"mde": 6},
            request_line("b")["screening"] | {"coverage": False},  # refused by the filter, and yet reserved
            request_line("b")["screening"] | {"mde": "9"},
        )
    ),
    ("requested", request_line("b", verdict="PROMOTE")),
    ("requested", REFUSED | {"verdict": None}),
    ("requested", REFUSED | {"reasons": ["causality"]}),
    ("requested", REFUSED | {"reasons": ["coverage", "causality"]}),
    *(("judged", without(DECIDED, name)) for name in DECIDED),
    *(
        ("judged", DECIDED | {"evidence": given})
        for given in (
            None,
            {"excess": ["3", "9"]},
            {"excess": None, "absolute": None},
            {"excess": ["3"], "absolute": None},
            {"excess": [3, 9], "absolute": None},
            {"excess": "39", "absolute": None},
            {"excess": ["3", "NaN"], "absolute": None},
            {"excess": ["3", "9"], "absolute": ["3", "9"]},  # not required by the charter
        )
    ),
    *(("judged", DECIDED | {"verdict": given}) for given in (None, "INFEASIBLE", "KILL")),
    *(("judged", DECIDED | {"excluded": given}) for given in (None, ["excess"])),
    ("failed", {"access": EMPTY, "trial": 1}),
    ("failed", {"access": EMPTY, "trial": 1, "code": None}),
]


def test_a_line_without_all_its_evidence_stops_everything(campaign: str) -> None:
    """Each line is right but for one thing. The first loop shows that the whole lines are accepted."""
    ask()
    shutil.copy(file(REGISTRY), file("copy"))
    for kind, fields in (("requested", request_line("b")), ("requested", REFUSED), ("judged", DECIDED)):
        forge(REGISTRY, kind, **fields)
        assert ask("z").outcome == "reserved"
        shutil.copy(file("copy"), file(REGISTRY))
    for kind, fields in INCOMPLETE:
        forge(REGISTRY, kind, **fields)
        before = lines()
        for action in (lambda: ask("z"), lambda: record_result(ID, 1, PROMOTED), lambda: authorize_opening(ID, (1,))):
            with pytest.raises(RegistryError) as caught:
                action()
            assert caught.value.code == "journal_corrupt", (kind, fields)
        assert lines() == before
        shutil.copy(file("copy"), file(REGISTRY))


@pytest.mark.parametrize(
    ("kind", "fields"),
    [
        ("confirmed", without(DECIDED, "evidence")),
        ("confirmed", without(DECIDED, "excluded")),
        ("confirmed", DECIDED | {"verdict": "INFEASIBLE"}),
        ("confirmation_failed", {}),
        ("confirmation_failed", {"code": "The value was 87.5"}),
    ],
)
def test_an_end_of_confirmation_without_its_evidence_closes_nothing(
    approved: Path, kind: str, fields: dict[str, Any]
) -> None:
    authorized()
    open_once(ID, lambda: b"dummy")
    with locked(file(ACCESS_LOG)) as log:
        read = log.head
    forge(REGISTRY, kind, **fields | {"access": read})
    refused(lambda: close_campaign(ID), "journal_corrupt")


@pytest.mark.parametrize("name", [REGISTRY, ACCESS_LOG])
def test_a_line_that_changed_its_number_stops_everything(approved: Path, name: str) -> None:
    authorized()
    open_once(ID, lambda: b"dummy")
    connection = sqlite3.connect(file(name), autocommit=True)
    trigger = connection.execute("select sql from sqlite_master where name = 'no_update'").fetchone()[0]
    for statement in (
        "drop trigger no_update",
        "update line set number = 9 where number = (select max(number) from line)",
        trigger,
    ):
        connection.execute(statement)
    connection.close()
    for action in (lambda: record_confirmation(ID, 1, PROMOTED), lambda: open_once(ID, lambda: b"dummy")):
        with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
            action()


def test_the_registry_of_another_campaign_is_refused(approved: Path) -> None:
    open_campaign(CHARTER)
    shutil.copytree(registry.ROOT / ID, registry.ROOT / "other")
    with pytest.raises(RegistryError, match="journal_corrupt"):
        request_trial("other", hypothesis(), READY)


@pytest.mark.parametrize(
    "log",
    [
        [("read", READ)],
        [("opening", {"authorization": "0" * 64})],
        [("opening", {}), ("opening", {})],
        [("opening", {}), ("read", READ), ("read", READ)],
        [("SENTINEL", {})],
        [("opening", {}), ("read", {})],
        [("opening", {}), ("read", {"sha256": "0" * 64})],
        [("opening", {}), ("read", {"size": 5})],
        *([("opening", {}), ("read", READ | {"size": size})] for size in (-1, "5", 5.0, True, None)),
        *([("opening", {}), ("read", READ | {"sha256": sha256})] for sha256 in (None, "", "A" * 64)),
    ],
)
def test_an_abnormal_access_log_stops_everything(approved: Path, log: list[tuple[str, dict[str, Any]]]) -> None:
    authorized()
    with locked(file(REGISTRY)) as journal:
        authorization = journal.head
    for kind, fields in log:
        forge(ACCESS_LOG, kind, **{"authorization": authorization, **fields})
    for action in (
        lambda: record_confirmation_failure(ID, "cancelled"),
        lambda: record_confirmation(ID, 1, PROMOTED),
        lambda: open_once(ID, unreachable),
    ):
        refused(action, "reconciliation_failed")


def test_an_empty_read_is_a_whole_read(approved: Path) -> None:
    authorized()
    open_once(ID, lambda: b"")
    assert record_confirmation(ID, 1, PROMOTED) == "PROMOTE"


def test_a_confirmation_outside_the_batch_or_an_access_seen_backwards_is_refused(approved: Path) -> None:
    open_campaign(CHARTER)
    promote("a")
    promote("b")
    authorize_opening(ID, (1,))
    open_once(ID, lambda: b"dummy")
    with locked(file(ACCESS_LOG)) as log:
        read = log.head
    shutil.copy(file(REGISTRY), file("copy"))
    for changes in ({"trial": 2}, {"verdict": "SENTINEL"}):
        forge(REGISTRY, "confirmed", **DECIDED | {"access": read} | changes)
        with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
            record_confirmation(ID, 1, PROMOTED)
        shutil.copy(file("copy"), file(REGISTRY))
    record_confirmation(ID, 1, PROMOTED)
    forge(REGISTRY, "closed", access=EMPTY)
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)


def test_an_opening_that_nobody_authorised_stops_everything(campaign: str) -> None:
    ask()
    forge(ACCESS_LOG, "opening", authorization=None)
    with pytest.raises(RegistryError, match="reconciliation_failed"), registry.held(ID):
        raise AssertionError("the campaign was given")


def test_an_access_after_a_final_line_is_seen(approved: Path) -> None:
    authorized()
    with locked(file(REGISTRY)) as journal:
        authorization = journal.head
    record_confirmation_failure(ID, "cancelled")
    forge(ACCESS_LOG, "opening", authorization=authorization)
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)


def test_an_access_log_put_back_to_an_older_state_is_seen(approved: Path, tmp_path: Path) -> None:
    authorized()
    shutil.copy(file(ACCESS_LOG), tmp_path / "older")
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 1, PROMOTED)
    shutil.copy(tmp_path / "older", file(ACCESS_LOG))
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)
