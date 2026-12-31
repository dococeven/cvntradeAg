"""Files that say something impossible: no operation goes on, whatever their hashes."""

import shutil
import sqlite3
from decimal import Decimal, localcontext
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
from cvntradeag.verdict import Evidence, Interval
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
FAILED = {"access": EMPTY, "trial": 1, "code": "interrupted"}
NOT_LISTS: list[Any] = [{}, "", None, [None]]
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
    *(("requested", request_line("b", reasons=given)) for given in NOT_LISTS),
    *(
        (
            "requested",
            request_line("b") | {"hypothesis": request_line("b")["hypothesis"] | {"expected_annual_excess": x}},
        )
        for x in (" 8", "8 ", "+8", "08", "0_8", "\uff18", "", "eight")
    ),
    ("requested", request_line("b", verdict="PROMOTE")),
    ("requested", REFUSED | {"verdict": None}),
    ("requested", REFUSED | {"reasons": ["causality"]}),
    ("requested", REFUSED | {"reasons": ["coverage", "causality"]}),
    *(("judged", without(DECIDED, name)) for name in DECIDED),
    *(("judged", DECIDED | {"trial": given}) for given in (True, 1.0, "1", [1], None, 0)),
    *(("failed", {"access": EMPTY, "trial": given, "code": "interrupted"}) for given in (True, 1.0, "1", None)),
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
    for kind, fields in (
        ("requested", request_line("b")),
        ("requested", REFUSED),
        ("judged", DECIDED),
        ("failed", FAILED),
    ):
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
        *(("confirmed", DECIDED | {"trial": given}) for given in (True, 1.0, "1", None)),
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


@pytest.mark.parametrize(("written", "read"), [(0, 0), (0, 1), (1, 0), (1, 1)])
def test_a_number_is_read_back_whatever_the_decimal_context(approved: Path, written: int, read: int) -> None:
    """`capitals` decides between 1E+1 and 1e+1. A debited trial must receive its result under both."""
    exponents = Evidence(Interval(Decimal("3E+0"), Decimal("1E+1")), None)
    open_campaign(CHARTER)
    with localcontext(capitals=written):
        assert ask("a", expected_annual_excess=Decimal("1E-8")).outcome == "refused"
        assert ask("a", expected_annual_excess=Decimal("1E+1")).outcome == "reserved"
    with localcontext(capitals=read):
        assert record_result(ID, 1, exponents) == "PROMOTE"
        authorize_opening(ID, (1,))
        open_once(ID, lambda: b"dummy")
    with localcontext(capitals=written):
        assert record_confirmation(ID, 1, exponents) == "PROMOTE"
        close_campaign(ID)
    with localcontext(capitals=read), registry.held(ID) as campaign:
        assert campaign.state.closed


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


@pytest.mark.parametrize("closed", [False, True])
def test_an_access_after_a_final_line_is_seen(approved: Path, closed: bool) -> None:
    authorized()
    with locked(file(REGISTRY)) as journal:
        authorization = journal.head
    record_confirmation_failure(ID, "cancelled")
    if closed:
        close_campaign(ID)
    forge(ACCESS_LOG, "opening", authorization=authorization)
    refused(lambda: close_campaign(ID), "reconciliation_failed")
    with pytest.raises(RegistryError, match="^code=reconciliation_failed$"), registry.held(ID):
        raise AssertionError("the campaign was given")


@pytest.mark.parametrize("before", [0, 1])
def test_a_closing_does_not_hide_an_access_after_a_failure(approved: Path, before: int) -> None:
    """The closing line has seen the late access: only the failure shows that it came too late."""
    authorized()
    with locked(file(REGISTRY)) as journal:
        accesses: list[tuple[str, dict[str, Any]]] = [("opening", {"authorization": journal.head}), ("read", READ)]
    for kind, fields in accesses[:before]:
        forge(ACCESS_LOG, kind, **fields)
    record_confirmation_failure(ID, "cancelled")
    shutil.copy(file(REGISTRY), file("copy"))
    close_campaign(ID)  # without a late access, the same history is accepted
    with registry.held(ID) as campaign:
        assert campaign.state.closed
    shutil.copy(file("copy"), file(REGISTRY))
    for kind, fields in accesses[before:]:
        forge(ACCESS_LOG, kind, **fields)
        with locked(file(ACCESS_LOG)) as log:
            late = log.head
        forge(REGISTRY, "closed", access=late)
        with pytest.raises(RegistryError, match="^code=reconciliation_failed$"), registry.held(ID):
            raise AssertionError("the campaign was given")
        shutil.copy(file("copy"), file(REGISTRY))


@pytest.mark.parametrize("trials", [[True], [1.0], ["1"], "1", {"1": 1}, 1, None, [2], [1, 1], []])
def test_a_batch_that_is_not_a_list_of_promoted_trials_opens_nothing(campaign: str, trials: Any) -> None:
    promote()
    shutil.copy(file(REGISTRY), file("copy"))
    forge(REGISTRY, "opening_authorized", access=EMPTY, trials=trials)
    refused(lambda: open_once(ID, unreachable), "journal_corrupt")
    assert lines(ACCESS_LOG) == []
    shutil.copy(file("copy"), file(REGISTRY))
    forge(REGISTRY, "opening_authorized", access=EMPTY, trials=[1])
    assert open_once(ID, lambda: b"dummy") == b"dummy"


def test_an_access_log_put_back_to_an_older_state_is_seen(approved: Path, tmp_path: Path) -> None:
    authorized()
    shutil.copy(file(ACCESS_LOG), tmp_path / "older")
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 1, PROMOTED)
    shutil.copy(tmp_path / "older", file(ACCESS_LOG))
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)
