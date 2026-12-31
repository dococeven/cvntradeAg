"""The registry of a campaign: one place, one debit per admitted claim, and no way back."""

import os
import pwd
import shutil
from collections.abc import Callable
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import registry
from cvntradeag.admission import RequestError
from cvntradeag.charter import CharterError
from cvntradeag.journal import EMPTY, RegistryError, create, locked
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
    KILLED,
    PROMOTED,
    READY,
    UNDECIDED,
    ask,
    authorized,
    evidence,
    file,
    hypothesis,
    kinds,
    lines,
    promote,
)
from tests.conftest import CHARTER, anchor, git

Action = Callable[[], object]
BAD_PARAMETERS: list[Any] = [None, [], {"a": 1}, {1: "a"}]


@pytest.fixture
def campaign(approved: Path) -> str:
    return open_campaign(CHARTER)


# Opening a campaign


def test_a_campaign_has_one_place_whatever_the_caller_does(
    approved: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = registry.ROOT
    assert open_campaign(CHARTER) == ID
    for name in ("workspace-1", "workspace-2"):
        (tmp_path / name).mkdir()
        monkeypatch.chdir(tmp_path / name)
        monkeypatch.setenv("HOME", str(tmp_path / name))
        with pytest.raises(RegistryError, match="campaign_exists"):
            open_campaign(CHARTER)
        assert not list((tmp_path / name).iterdir())
    assert [path.name for path in root.iterdir()] == [ID]


def test_the_real_root_is_in_the_home_of_the_account_and_ignores_the_environment() -> None:
    home = Path(f"~{pwd.getpwuid(os.getuid()).pw_name}").expanduser()  # by name: from the account, not from HOME
    assert registry.ROOT == home / ".cvntradeag" / "campaigns"
    assert "environ" not in Path(registry.__file__).read_text(encoding="utf-8")


def test_a_new_version_of_the_charter_does_not_restart_a_campaign(campaign: str, approved: Path) -> None:
    second = CHARTER.replace(b"trials = 3", b"trials = 30")
    anchor(approved, CHARTER, second)
    with pytest.raises(RegistryError, match="campaign_exists"):
        open_campaign(second)
    assert ask().outcome == "reserved"


@pytest.mark.parametrize("present", [(), (REGISTRY,), (ACCESS_LOG,), (REGISTRY, ACCESS_LOG)])
def test_an_incomplete_campaign_is_neither_used_nor_completed(approved: Path, present: tuple[str, ...]) -> None:
    folder = registry.ROOT / ID
    folder.mkdir(parents=True)
    for name in present:
        create(folder / name)
    with pytest.raises(RegistryError, match="campaign_exists"):
        open_campaign(CHARTER)
    with pytest.raises(RegistryError, match="campaign_incomplete"):
        ask()
    assert {path.name for path in folder.iterdir()} == set(present)


@pytest.mark.parametrize("lost", [REGISTRY, ACCESS_LOG])
def test_a_lost_file_stops_everything_and_gives_no_new_trial(campaign: str, lost: str) -> None:
    ask()
    file(lost).unlink()
    with pytest.raises(RegistryError, match="campaign_incomplete"):
        ask("b")
    with pytest.raises(RegistryError, match="campaign_exists"):
        open_campaign(CHARTER)


def test_a_charter_that_is_not_approved_creates_nothing(approved: Path) -> None:
    with pytest.raises(RegistryError, match="charter_not_anchored"):
        open_campaign(CHARTER + b"# changed\n")
    with pytest.raises(RegistryError, match="campaign_id"):
        open_campaign(CHARTER.replace(b'id = "dry-run"', b'id = "../dry-run"'))
    with pytest.raises(CharterError):
        open_campaign(b"")
    assert not registry.ROOT.exists()


def test_a_root_in_a_git_working_tree_is_refused(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(registry, "ROOT", approved / "campaigns")
    with pytest.raises(RegistryError, match="root_in_git"):
        open_campaign(CHARTER)
    assert git(approved, "status", "--porcelain") == ""


def test_a_root_that_enters_a_git_working_tree_later_is_refused(campaign: str) -> None:
    (registry.ROOT.parent / ".git").mkdir()
    with pytest.raises(RegistryError, match="root_in_git"):
        ask()


@pytest.mark.parametrize("name", ["", "..", "../dry-run", "Dry-run", "dry-run/", None])
def test_a_campaign_is_named_never_located(campaign: str, name: Any) -> None:
    with pytest.raises(RequestError, match="field=campaign"):
        request_trial(name, hypothesis(), READY)


# Requests


def test_each_request_leaves_one_line_and_only_an_admission_is_debited(campaign: str) -> None:
    asked = [ask("a", 4), ask("a", 8), ask("a", 9), ask("b"), ask("c"), ask("d"), ask("d", 4), ask("c", 4)]
    assert [(answer.outcome, answer.trial and answer.trial.number) for answer in asked] == [
        ("refused", None),
        ("reserved", 1),
        ("duplicate", 1),
        ("reserved", 2),
        ("reserved", 3),
        ("exhausted", None),
        ("refused", None),
        ("duplicate", 3),
    ]
    assert asked[-1].reasons == ("effect_below_mde",)  # seen in the record of a repeated claim too
    recorded = lines()[1:]
    assert [line["outcome"] for line in recorded] == [answer.outcome for answer in asked]
    assert [line["reasons"] for line in recorded] == [list(answer.reasons) for answer in asked]
    assert [line["verdict"] for line in recorded] == [
        "INFEASIBLE" if answer.outcome == "refused" else None for answer in asked
    ]


def test_a_request_is_recorded_with_all_its_inputs(campaign: str) -> None:
    ask("a", 4, statement="Why", justification="Because")
    first, request = lines()
    assert first["charter"].encode() == CHARTER
    assert request["hypothesis"] == {
        "family": "dummy-family",
        "statement": "Why",
        "strategy_sha256": "0" * 64,
        "parameters": {"name": "a"},
        "expected_annual_excess": "4",
        "justification": "Because",
    }
    prerequisites = dict.fromkeys(("data_rights", "coverage", "causality", "judge_qualified"), True)
    assert request["screening"] == {**prerequisites, "mde": "6"}
    assert request["reasons"] == ["effect_below_mde"]


@pytest.mark.parametrize("end", ["none", "result", "failure"])
def test_a_repeated_request_returns_the_recorded_state(campaign: str, end: str) -> None:
    ask()
    if end == "result":
        record_result(ID, 1, KILLED)
    if end == "failure":
        record_failure(ID, 1, "interrupted")
    for again in (ask(), ask(effect=10, statement="Other", justification="Other"), ask(effect=4)):
        assert again.outcome == "duplicate" and again.trial is not None
        state = (again.trial.number, again.trial.verdict, again.trial.failure)
        assert state == (1, "KILL" if end == "result" else None, "interrupted" if end == "failure" else None)


@pytest.mark.parametrize("change", [{"parameters": {"name": "a", "x": "1"}}, {"strategy_sha256": "1" * 64}])
def test_another_claim_pays_its_own_trial(campaign: str, change: dict[str, Any]) -> None:
    assert [ask().outcome, ask(**change).outcome] == ["reserved", "reserved"]


def test_another_family_is_another_claim(campaign: str) -> None:
    assert [ask().outcome, ask(family="other").outcome] == ["reserved", "refused"]


def test_a_refused_claim_may_be_asked_again_once_the_prerequisite_is_met(campaign: str) -> None:
    assert ask(screening=replace(READY, data_rights=False)).reasons == ("data_rights",)
    assert ask().outcome == "reserved"


@pytest.mark.parametrize(
    ("field", "change"),
    [
        ("family", {"family": " "}),
        ("statement", {"statement": None}),
        ("justification", {"justification": ""}),
        *(("strategy_sha256", {"strategy_sha256": value}) for value in ("", "0" * 63, "A" * 64)),
        *(("parameters", {"parameters": given}) for given in BAD_PARAMETERS),
        *(("expected_annual_excess", {"expected_annual_excess": effect}) for effect in (8, "8", Decimal("NaN"))),
    ],
)
def test_a_malformed_hypothesis_leaves_no_line(campaign: str, field: str, change: dict[str, Any]) -> None:
    with pytest.raises(RequestError, match=f"^code=judge_request field={field}$"):
        ask(**change)
    assert kinds() == ["opened"]


def test_a_hypothesis_of_m0_or_a_malformed_screening_leaves_no_line(campaign: str) -> None:
    other: Any = {"hypothesis": "of M0", "horizon": "30 days"}
    with pytest.raises(RequestError, match="field=hypothesis"):
        request_trial(ID, other, READY)
    ask()
    for name in ("a", "b"):  # a duplicate does not skip the check
        with pytest.raises(RequestError, match="field=mde"):
            ask(name, screening=replace(READY, mde=None))
    assert kinds() == ["opened", "requested"]


# Results


@pytest.mark.parametrize(
    ("given", "verdict", "excluded"),
    [(PROMOTED, "PROMOTE", []), (KILLED, "KILL", ["excess"]), (UNDECIDED, "INCONCLUSIVE", [])],
)
def test_the_verdict_is_computed_from_the_recorded_reasons(
    campaign: str, monkeypatch: pytest.MonkeyPatch, given: Any, verdict: str, excluded: list[str]
) -> None:
    ask()
    monkeypatch.delattr(registry, "refusal_reasons")  # never computed again
    assert record_result(ID, 1, given) == verdict
    line = lines()[-1]
    assert (line["trial"], line["verdict"], line["excluded"]) == (1, verdict, excluded)
    assert line["evidence"] == {"excess": [str(given.excess.lower), str(given.excess.upper)], "absolute": None}


@pytest.mark.parametrize(
    ("given", "excluded"),
    [
        (evidence(3, 9, (-12, -4)), ["absolute"]),
        (evidence(-3, 1, (4, 9)), ["excess"]),
        (evidence(-3, 1, (-12, -4)), ["excess", "absolute"]),
    ],
)
def test_the_record_names_each_excluded_effect(approved: Path, given: Any, excluded: list[str]) -> None:
    charter = CHARTER.replace(b"absolute_return_required = false", b"absolute_return_required = true")
    anchor(approved, charter)
    open_campaign(charter)
    ask()
    assert record_result(ID, 1, given) == "KILL"
    assert lines()[-1]["excluded"] == excluded


@pytest.mark.parametrize("first", [lambda: record_result(ID, 1, KILLED), lambda: record_failure(ID, 1, "interrupted")])
def test_a_trial_ends_once_and_its_debit_remains(campaign: str, first: Action) -> None:
    for name in "abc":
        ask(name)
    first()
    before = lines()
    for late in (lambda: record_result(ID, 1, PROMOTED), lambda: record_failure(ID, 1, "interrupted")):
        with pytest.raises(RegistryError, match="trial_not_open"):
            late()
    assert lines() == before
    assert ask("d").outcome == "exhausted"


def test_a_result_needs_a_debit_and_evidence(campaign: str) -> None:
    ask("a", 4)
    with pytest.raises(RegistryError, match="trial_not_open"):
        record_result(ID, 1, PROMOTED)
    ask()
    nothing: Any = None
    with pytest.raises(RequestError, match="field=evidence"):
        record_result(ID, 1, nothing)
    with pytest.raises(RequestError, match="field=code"):
        record_failure(ID, 1, "The value was 87.5")
    assert kinds() == ["opened", "requested", "requested"]


# Confirmation and closing


def confirm() -> None:
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 1, PROMOTED)


def refused(action: Action, code: str) -> None:
    before = lines()
    with pytest.raises(RegistryError, match=f"^code={code}$"):
        action()
    assert lines() == before


def test_an_opening_is_authorised_once_for_promoted_trials(campaign: str) -> None:
    promote("a")
    promote("b")
    ask("c")
    refused(lambda: authorize_opening(ID, (1,)), "trial_open")
    record_result(ID, 3, UNDECIDED)
    for batch in ((), (1, 2), (3,), (4,)):
        refused(lambda batch=batch: authorize_opening(ID, batch), "batch")  # type: ignore[misc]
    authorize_opening(ID, (1,))
    refused(lambda: authorize_opening(ID, (1,)), "already_authorized")


def test_a_trial_is_not_confirmed_twice_in_one_batch(approved: Path) -> None:
    charter = CHARTER.replace(b"confirmation_slots = 1", b"confirmation_slots = 2")
    anchor(approved, charter)
    open_campaign(charter)
    promote("a")
    promote("b")
    refused(lambda: authorize_opening(ID, (1, 1)), "batch")
    authorize_opening(ID, (1, 2))
    confirm()
    refused(lambda: close_campaign(ID), "confirmation_pending")
    refused(lambda: record_confirmation(ID, 1, KILLED), "not_pending")
    assert record_confirmation(ID, 2, KILLED) == "KILL"
    close_campaign(ID)


def test_research_ends_with_the_authorisation(approved: Path) -> None:
    authorized()
    refused(lambda: ask("b"), "research_closed")
    refused(lambda: record_confirmation(ID, 1, PROMOTED), "opening_incomplete")
    refused(lambda: close_campaign(ID), "confirmation_pending")
    confirm()
    refused(lambda: record_confirmation(ID, 1, PROMOTED), "not_pending")
    refused(lambda: record_confirmation_failure(ID, "late"), "not_pending")


def test_a_failed_confirmation_is_final(approved: Path) -> None:
    authorized()
    record_confirmation_failure(ID, "cancelled")
    for action in (
        lambda: record_confirmation(ID, 1, PROMOTED),
        lambda: record_confirmation_failure(ID, "cancelled"),
        lambda: open_once(ID, lambda: b"dummy"),
    ):
        refused(action, "not_pending")
    refused(lambda: ask("b"), "research_closed")
    close_campaign(ID)


def test_a_failure_without_an_authorised_opening_is_refused(campaign: str) -> None:
    refused(lambda: record_confirmation_failure(ID, "cancelled"), "not_pending")
    refused(lambda: record_confirmation(ID, 1, PROMOTED), "not_pending")


def test_nothing_follows_a_closed_campaign(campaign: str) -> None:
    ask()
    refused(lambda: close_campaign(ID), "trial_open")
    record_failure(ID, 1, "interrupted")
    closing = close_campaign(ID)
    with locked(file(REGISTRY)) as journal:
        assert journal.head == closing
    for action in (
        lambda: ask("b"),
        lambda: record_failure(ID, 1, "interrupted"),
        lambda: authorize_opening(ID, (1,)),
        lambda: close_campaign(ID),
    ):
        with pytest.raises(RegistryError, match="campaign_closed|trial_not_open"):
            action()
    assert kinds()[-1] == "closed"


# Files that say something impossible


def forge(name: str, kind: str, **fields: Any) -> None:
    """A line with the right hashes, added without the checks of the registry."""
    with locked(file(name)) as journal:
        journal.append(kind, **fields)


REQUEST = {"access": EMPTY, "reasons": [], "outcome": "reserved"}


@pytest.mark.parametrize(
    ("kind", "fields"),
    [
        ("requested", REQUEST | {"claim": "d"}),  # a fourth debit
        ("requested", REQUEST | {"claim": "d", "outcome": "exhausted", "reasons": ["coverage"]}),
        ("requested", REQUEST | {"claim": "d", "outcome": "refused", "reasons": ["SENTINEL"]}),
        ("judged", {"access": EMPTY, "trial": 4, "verdict": "PROMOTE"}),
        ("judged", {"access": EMPTY, "trial": 1, "verdict": "SENTINEL"}),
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


def test_the_registry_of_another_campaign_is_refused(approved: Path) -> None:
    open_campaign(CHARTER)
    shutil.copytree(registry.ROOT / ID, registry.ROOT / "other")
    with pytest.raises(RegistryError, match="journal_corrupt"):
        request_trial("other", hypothesis(), READY)


@pytest.mark.parametrize(
    "log",
    [
        [("read", {})],
        [("opening", {"authorization": "0" * 64})],
        [("opening", {}), ("opening", {})],
        [("opening", {}), ("read", {}), ("read", {})],
        [("SENTINEL", {})],
    ],
    ids=["read alone", "other authorisation", "two openings", "two reads", "unknown"],
)
def test_an_abnormal_access_log_stops_everything(approved: Path, log: list[tuple[str, dict[str, str]]]) -> None:
    authorized()
    with locked(file(REGISTRY)) as journal:
        authorization = journal.head
    for kind, fields in log:
        forge(ACCESS_LOG, kind, **{"authorization": authorization, **fields})
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        record_confirmation_failure(ID, "cancelled")


def test_a_confirmation_outside_the_batch_or_an_access_seen_backwards_is_refused(approved: Path) -> None:
    open_campaign(CHARTER)
    promote("a")
    promote("b")
    authorize_opening(ID, (1,))
    open_once(ID, lambda: b"dummy")
    with locked(file(ACCESS_LOG)) as log:
        read = log.head
    shutil.copy(file(REGISTRY), file("copy"))
    for trial, verdict in ((2, "PROMOTE"), (1, "SENTINEL")):
        forge(REGISTRY, "confirmed", access=read, trial=trial, verdict=verdict)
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
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        record_result(ID, 1, PROMOTED)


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
    confirm()
    shutil.copy(tmp_path / "older", file(ACCESS_LOG))
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)
