"""One opening, whatever happens during it, and the order between the reader and the end of a campaign.

The races use real processes, which share the two files and nothing else.
"""

import logging
import multiprocessing
import os
import shutil
import signal
import traceback
from collections.abc import Callable
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Barrier, Event
from pathlib import Path
from typing import Any
from unittest import mock

import pytest

from cvntradeag import journal, registry
from cvntradeag.admission import RequestError
from cvntradeag.journal import Line, RegistryError
from cvntradeag.reader import open_once
from cvntradeag.registry import (
    ACCESS_LOG,
    REGISTRY,
    close_campaign,
    open_campaign,
    record_confirmation,
    record_confirmation_failure,
    record_result,
)
from tests.campaigns import ID, PROMOTED, ask, authorized, kinds, lines, unreachable
from tests.conftest import CHARTER

PROCESSES = multiprocessing.get_context("spawn")
ROUNDS = 8
HIDDEN = (OSError, ValueError, RuntimeError, KeyError)


def outcome(action: Callable[[], object]) -> str:
    try:
        action()
    except RegistryError as error:
        return error.code
    return "done"


def only_a_failure_is_left() -> None:
    """After an interrupted opening."""
    assert outcome(lambda: open_once(ID, unreachable)) == "already_opened"
    assert outcome(lambda: record_confirmation(ID, 1, PROMOTED)) == "opening_incomplete"
    assert outcome(lambda: close_campaign(ID)) == "confirmation_pending"
    record_confirmation_failure(ID, "interrupted")
    assert outcome(lambda: open_once(ID, unreachable)) == "not_pending"
    assert outcome(lambda: record_confirmation(ID, 1, PROMOTED)) == "not_pending"
    close_campaign(ID)
    assert outcome(lambda: open_once(ID, unreachable)) == "not_pending"
    assert kinds(ACCESS_LOG) == ["opening"]


def test_a_complete_reading_allows_one_confirmation(approved: Path) -> None:
    number = authorized()
    assert open_once(ID, lambda: b"dummy") == b"dummy"
    assert outcome(lambda: open_once(ID, unreachable)) == "already_opened"
    assert record_confirmation(ID, number, PROMOTED) == "PROMOTE"
    assert outcome(lambda: open_once(ID, unreachable)) == "not_pending"
    close_campaign(ID)
    opening, read = lines(ACCESS_LOG)
    assert (opening["kind"], read["kind"], read["size"]) == ("opening", "read", 5)


def test_nothing_is_read_without_an_authorisation(approved: Path) -> None:
    open_campaign(CHARTER)
    assert outcome(lambda: open_once(ID, unreachable)) == "not_pending"
    assert kinds(ACCESS_LOG) == []


def test_the_opening_is_on_disk_before_the_source_is_called(approved: Path) -> None:
    authorized()
    seen: list[list[str]] = []

    def source() -> bytes:
        seen.append(kinds(ACCESS_LOG))
        return b""

    open_once(ID, source)
    assert seen == [["opening"]]


@pytest.mark.parametrize("error", [*(kind("SENTINEL") for kind in HIDDEN), KeyboardInterrupt(), None])
def test_a_source_that_fails_ends_the_confirmation_and_shows_nothing(
    approved: Path,
    error: BaseException | None,
    caplog: pytest.LogCaptureFixture,
    capfd: pytest.CaptureFixture[str],
) -> None:
    caplog.set_level(logging.DEBUG)
    authorized()

    def source() -> Any:
        if error:
            raise error

    expected = {type(None): RequestError, KeyboardInterrupt: KeyboardInterrupt}.get(type(error), RegistryError)
    with pytest.raises(expected) as caught:
        open_once(ID, source)
    only_a_failure_is_left()
    printed = capfd.readouterr()
    for text in ("".join(traceback.format_exception(caught.value)), caplog.text, printed.out, printed.err):
        assert "SENTINEL" not in text


# Processes. Each one receives the temporary root: nothing else is patched in it.


def reader(root: Path, reading: Event, resume: Event, calls: Queue[str]) -> None:
    registry.ROOT = root

    def source() -> bytes:
        calls.put("called")
        reading.set()
        resume.wait()
        return b"dummy"

    calls.put(outcome(lambda: open_once(ID, source)))


@pytest.mark.parametrize("killed", [False, True])
def test_nothing_ends_while_the_reader_works(approved: Path, monkeypatch: pytest.MonkeyPatch, killed: bool) -> None:
    authorized()
    monkeypatch.setattr(journal, "WAIT_SECONDS", 0.05)
    reading, resume, calls = PROCESSES.Event(), PROCESSES.Event(), PROCESSES.Queue()
    process = PROCESSES.Process(daemon=True, target=reader, args=(registry.ROOT, reading, resume, calls))
    process.start()
    assert reading.wait(30)
    for action in (
        lambda: record_confirmation_failure(ID, "cancelled"),
        lambda: close_campaign(ID),
        lambda: open_once(ID, unreachable),
        lambda: record_confirmation(ID, 1, PROMOTED),
    ):
        assert outcome(action) == "campaign_busy"
    if killed:
        assert process.pid is not None
        os.kill(process.pid, signal.SIGKILL)
    else:
        resume.set()
    process.join(30)
    assert process.exitcode == (-signal.SIGKILL if killed else 0)
    if killed:
        only_a_failure_is_left()
    else:
        record_confirmation(ID, 1, PROMOTED)
        close_campaign(ID)


def racer(roots: list[Path], action: str, name: str, start: Barrier, results: Queue[tuple[int, str]]) -> None:
    for number, root in enumerate(roots):
        registry.ROOT = root
        registry.require_anchored = lambda charter: None  # type: ignore[attr-defined]
        start.wait(30)
        if action == "request":
            results.put((number, ask(name).outcome))
        elif action == "read":
            results.put((number, outcome(lambda: open_once(ID, lambda: b"dummy"))))
        else:
            results.put((number, outcome(lambda: open_campaign(CHARTER))))


def race(roots: list[Path], action: str, names: tuple[str, str] = ("a", "a")) -> list[list[str]]:
    """The two results of each round, sorted."""
    start, results = PROCESSES.Barrier(2), PROCESSES.Queue()
    processes = [
        PROCESSES.Process(daemon=True, target=racer, args=(roots, action, name, start, results)) for name in names
    ]
    for process in processes:
        process.start()
    received = [results.get(timeout=60) for _ in range(2 * len(roots))]
    for process in processes:
        process.join(30)
    return [sorted(result for number, result in received if number == wanted) for wanted in range(len(roots))]


def rounds() -> list[Path]:
    return [registry.ROOT / str(number) for number in range(ROUNDS)]


def prepared(monkeypatch: pytest.MonkeyPatch, prepare: Callable[[], object]) -> list[Path]:
    """One campaign, copied for each round."""
    roots = rounds()
    monkeypatch.setattr(registry, "ROOT", roots[0])
    prepare()
    for root in roots[1:]:
        shutil.copytree(roots[0], root)
    return roots


@pytest.mark.parametrize(
    ("names", "expected"),
    [(("c", "d"), ["exhausted", "reserved"]), (("c", "c"), ["duplicate", "reserved"])],
    ids=["two claims", "one claim"],
)
def test_two_requests_for_the_last_trial_give_one_debit(
    approved: Path, monkeypatch: pytest.MonkeyPatch, names: tuple[str, str], expected: list[str]
) -> None:
    def two_debits() -> None:
        open_campaign(CHARTER)
        ask("a")
        ask("b")

    roots = prepared(monkeypatch, two_debits)
    assert race(roots, "request", names) == [expected] * ROUNDS
    for root in roots:
        monkeypatch.setattr(registry, "ROOT", root)
        assert [line["outcome"] for line in lines()[1:]].count("reserved") == 3


def test_two_readers_read_once(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    roots = prepared(monkeypatch, authorized)
    assert race(roots, "read") == [["already_opened", "done"]] * ROUNDS
    for root in roots:
        monkeypatch.setattr(registry, "ROOT", root)
        assert kinds(ACCESS_LOG) == ["opening", "read"]


def test_two_creations_give_one_campaign(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    roots = rounds()
    assert race(roots, "open") == [["campaign_exists", "done"]] * ROUNDS
    for root in roots:
        monkeypatch.setattr(registry, "ROOT", root)
        assert ask().outcome == "reserved"


def die_around_the_commit(root: Path, committed: bool) -> None:
    registry.ROOT = root
    write = registry.Campaign.write

    def written_not_committed(campaign: registry.Campaign, kind: str, **fields: Any) -> Line:
        write(campaign, kind, **fields)
        os.kill(os.getpid(), signal.SIGKILL)
        raise AssertionError

    if not committed:
        mock.patch.object(registry.Campaign, "write", written_not_committed).start()
    ask()
    os.kill(os.getpid(), signal.SIGKILL)


@pytest.mark.parametrize("committed", [False, True])
def test_a_debit_is_whole_or_absent_when_the_process_dies(approved: Path, committed: bool) -> None:
    open_campaign(CHARTER)
    process = PROCESSES.Process(daemon=True, target=die_around_the_commit, args=(registry.ROOT, committed))
    process.start()
    process.join(30)
    assert process.exitcode == -signal.SIGKILL
    assert kinds(REGISTRY) == ["opened", *(["requested"] if committed else [])]
    assert ask().outcome == ("duplicate" if committed else "reserved")
    assert record_result(ID, 1, PROMOTED) == "PROMOTE"
