"""A recorded decision is found again from its hypothesis alone, or the replay says what differs."""

import logging
import multiprocessing
import os
import py_compile
import shutil
import subprocess
import sys
import traceback
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from decimal import ROUND_DOWN, Decimal, localcontext
from importlib.machinery import SourceFileLoader
from itertools import product
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import journal, registry
from cvntradeag.admission import PREREQUISITES, RequestError, Screening
from cvntradeag.journal import RegistryError
from cvntradeag.reader import open_once
from cvntradeag.registry import (
    ACCESS_LOG,
    REGISTRY,
    Hypothesis,
    Trial,
    authorize_opening,
    close_campaign,
    open_campaign,
    record_confirmation,
    record_confirmation_failure,
    record_failure,
    record_result,
    request_trial,
)
from cvntradeag.replay import TOLERANCE, replay
from cvntradeag.verdict import Evidence, Interval
from tests.campaigns import (
    ID,
    PROMOTED,
    ask,
    assert_silent,
    authorized,
    evidence,
    file,
    forge,
    hypothesis,
    lines,
    promote,
    refused,
    unreachable,
)
from tests.conftest import CHARTER, anchor
from tests.controls.test_reference import cases

TINY = Decimal("1e-30")
SOURCE = Path(registry.__file__).parents[1]


def measure(given: Hypothesis) -> Evidence:
    """A dummy measure: its last digits depend on the precision of the computation."""
    center, noise, size = (Decimal(given.parameters[name]) for name in ("center", "noise", "size"))
    margin = Decimal("1.96") * noise / size.sqrt()
    return Evidence(Interval(center - margin, center + margin), None)


def parameters(center: int) -> dict[str, str]:
    return {"center": str(center), "noise": "10", "size": "70"}  # a margin of about 2.34


def judge(center: int) -> str:
    trial = ask(parameters=parameters(center)).trial
    assert trial is not None
    return record_result(ID, trial.number, measure(trial.hypothesis))


def replayed(precision: int) -> tuple[Trial, ...]:
    with localcontext(prec=precision):
        return replay(ID, measure)


def at(root: Path, function: Callable[..., Any], *arguments: Any) -> Any:
    registry.ROOT = root
    return function(*arguments)


def in_another_process(function: Callable[..., Any], *arguments: Any) -> Any:
    with ProcessPoolExecutor(1, multiprocessing.get_context("spawn")) as pool:
        return pool.submit(at, registry.ROOT, function, *arguments).result(60)


def test_another_process_finds_the_same_verdicts(campaign: str) -> None:
    """With another precision: the bounds differ in their last digits, the verdicts do not."""
    assert ask("weak", 4).outcome == "refused"
    assert [judge(center) for center in (-2, 3, 6)] == ["KILL", "INCONCLUSIVE", "PROMOTE"]
    assert ask(parameters=parameters(6)).outcome == "duplicate"
    assert ask("one too many").outcome == "exhausted"
    for wrong in ("-2", "3", "6"):  # one trial that differs is enough, whichever it is

        def other(given: Hypothesis, wrong: str = wrong) -> Evidence:
            center = given.parameters["center"]
            return measure(hypothesis(parameters={**given.parameters, "center": center + ".1" * (center == wrong)}))

        refused(lambda other=other: replay(ID, other), "metric_not_reproduced")  # type: ignore[misc]
    again = in_another_process(replayed, 12)
    assert [(trial.number, trial.verdict) for trial in again] == [(1, "KILL"), (2, "INCONCLUSIVE"), (3, "PROMOTE")]
    with localcontext(prec=12):
        assert all(measure(trial.hypothesis) != trial.evidence for trial in again)
    authorize_opening(ID, (3,))
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 3, PROMOTED)
    close_campaign(ID)
    closed = lines()
    assert in_another_process(replayed, 12) == again
    assert lines() == closed


@pytest.mark.parametrize("case_id", cases())
def test_the_reference_verdicts_are_replayed(campaign: str, case_id: str) -> None:
    case = cases()[case_id]
    holds = {name: name not in case["missing"] for name in PREREQUISITES}
    given = hypothesis(expected_annual_excess=Decimal(case["expected_effect"]))
    answer = request_trial(ID, given, Screening(**holds, mde=Decimal(case["mde"])))
    received = []

    def reference(asked: Hypothesis) -> Evidence:
        received.append(asked)
        return Evidence(Interval(*map(Decimal, case["interval"])), None)

    if case["verdict"] == "INFEASIBLE":  # no debit, and nothing to measure
        assert (answer.outcome, answer.trial) == ("refused", None)
        assert (replay(ID, reference), received) == ((), [])
        return
    assert record_result(ID, 1, reference(given)) == case["verdict"]
    received.clear()
    assert [trial.verdict for trial in replay(ID, reference)] == [case["verdict"]]
    assert received == [given]


def test_only_the_judged_trials_are_measured_again(approved: Path) -> None:
    """Neither a refusal, nor a failure, nor a confirmation."""
    open_campaign(CHARTER)
    ask("weak", 4)
    promote("a")
    ask("failed")
    record_failure(ID, 2, "interrupted")
    received: list[Hypothesis] = []

    def recorded(given: Hypothesis) -> Evidence:
        received.append(replace(given, parameters=dict(given.parameters)))
        given.parameters.clear()  # type: ignore[attr-defined]
        return PROMOTED

    ask("open")
    assert [trial.number for trial in replay(ID, recorded)] == [1]
    record_failure(ID, 3, "interrupted")
    authorize_opening(ID, (1,))
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 1, evidence(4, 5))
    assert [trial.number for trial in replay(ID, recorded)] == [1]
    assert received == [hypothesis("a")] * 2
    assert [trial.hypothesis for trial in replay(ID, recorded)] == [hypothesis("a")]


# What differs


ABSOLUTE = CHARTER.replace(b"absolute_return_required = false", b"absolute_return_required = true")


@pytest.fixture
def absolute(approved: Path) -> None:
    """A campaign whose charter requires a positive absolute return too, with one open trial."""
    anchor(approved, ABSOLUTE)
    open_campaign(ABSOLUTE)
    ask()


def four(bounds: Iterable[Decimal | str]) -> Evidence:
    values = list(map(Decimal, bounds))
    return Evidence(Interval(*values[:2]), Interval(*values[2:]))


def test_the_tolerance_is_included_and_exact(absolute: None) -> None:
    bounds = list(map(Decimal, (3, 9, 1, 7)))
    assert record_result(ID, 1, four(bounds)) == "PROMOTE"
    differences = ((TOLERANCE, True), (TOLERANCE + TINY, False), (TOLERANCE - TINY, True))
    for changed, sign, precision, (difference, near) in product(range(4), (-1, 1), (1, 28), differences):
        with localcontext(prec=60):
            moved = four(bound + sign * difference * (place == changed) for place, bound in enumerate(bounds))
        with localcontext(prec=precision, rounding=ROUND_DOWN):
            if near:
                assert len(replay(ID, lambda _, moved=moved: moved)) == 1, (changed, sign, precision)  # type: ignore[misc]
            else:
                refused(lambda moved=moved: replay(ID, lambda _: moved), "metric_not_reproduced")  # type: ignore[misc]


def test_extreme_numbers_are_compared(campaign: str) -> None:
    ask()
    lowest, highest = Decimal("-9E+999999999"), Decimal("9E+999999999")
    record_result(ID, 1, Evidence(Interval(Decimal("1E-999999999"), highest), None))
    assert replay(ID, lambda _: Evidence(Interval(Decimal(0), highest), None))
    refused(lambda: replay(ID, lambda _: Evidence(Interval(lowest, highest), None)), "metric_not_reproduced")


@pytest.mark.parametrize(
    ("recorded", "measured"),
    [
        (("2.0000004", "9", "1", "7"), ("2", "9", "1", "7")),  # E_min: PROMOTE, then INCONCLUSIVE
        (("-3", "1.9999999", "1", "7"), ("-3", "2", "1", "7")),  # KILL, then INCONCLUSIVE
        (("3", "9", "0.0000004", "7"), ("3", "9", "0", "7")),  # the absolute return, at zero
        (("3", "9", "-7", "-0.0000001"), ("3", "9", "-7", "0")),
        (("3", "9", "1", "7"), ("-3", "1", "1", "7")),  # far away: the verdict is what is reported
    ],
)
def test_a_verdict_has_no_tolerance(absolute: None, recorded: tuple[str, ...], measured: tuple[str, ...]) -> None:
    record_result(ID, 1, four(recorded))
    refused(lambda: replay(ID, lambda _: four(measured)), "verdict_not_reproduced")


# The measure


def test_a_measure_that_fails_or_gives_no_evidence_stops_the_replay(
    campaign: str, caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str]
) -> None:
    caplog.set_level(logging.DEBUG)
    marked = Decimal("87.654321")
    ask(statement="SENTINEL", justification="SENTINEL", parameters={"SENTINEL": "SENTINEL"})
    record_result(ID, 1, Evidence(Interval(marked, marked + 1), None))
    shown: list[str] = []

    def stops(result: Any, message: str) -> None:
        def given(_: Hypothesis) -> Any:
            if isinstance(result, BaseException):
                raise result
            return result

        with pytest.raises((RegistryError, RequestError)) as caught:
            replay(ID, given)
        assert str(caught.value) == message
        shown.extend(traceback.format_exception(caught.value))

    for error in (OSError("SENTINEL"), ValueError("SENTINEL"), KeyError("SENTINEL")):
        stops(error, "code=measure_failed")
    for result in (None, "SENTINEL", (marked, marked + 1)):
        stops(result, "code=judge_request field=evidence")
    stops(Evidence(Interval(marked, marked), None), "code=judge_request field=excess")
    stops(Evidence(PROMOTED.excess, PROMOTED.excess), "code=judge_request field=absolute")
    stops(Evidence(Interval(marked, marked + 2), None), "code=metric_not_reproduced")
    stops(Evidence(Interval(Decimal(1), marked), None), "code=verdict_not_reproduced")
    assert_silent(shown, caplog, capfd)


def test_a_measure_leaves_the_campaign_free_and_its_trials_are_those_of_the_start(campaign: str) -> None:
    promote("a")
    ask("b")

    def slow(_: Hypothesis) -> Evidence:
        if len(lines()) == 4:
            record_result(ID, 2, PROMOTED)
            assert in_another_process(ask, "late").outcome == "reserved"
        return PROMOTED

    assert [trial.number for trial in replay(ID, slow)] == [1]
    assert [trial.number for trial in replay(ID, slow)] == [1, 2]


# One judge per campaign


OPERATIONS: tuple[Callable[[], object], ...] = (
    lambda: ask("z"),
    lambda: record_result(ID, 1, PROMOTED),
    lambda: record_failure(ID, 1, "interrupted"),
    lambda: authorize_opening(ID, (1,)),
    lambda: open_once(ID, unreachable),
    lambda: record_confirmation(ID, 1, PROMOTED),
    lambda: record_confirmation_failure(ID, "interrupted"),
    lambda: close_campaign(ID),
    lambda: replay(ID, lambda _: unreachable()),
)


@pytest.mark.parametrize("name", [REGISTRY, ACCESS_LOG])
def test_no_operation_goes_on_with_the_lines_of_another_judge(
    approved: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    authorized()
    with monkeypatch.context() as patch:
        patch.setattr(journal, "JUDGE", "f" * 64)
        if name == ACCESS_LOG:
            open_once(ID, lambda: b"dummy")
        else:
            forge(REGISTRY, "judged", trial="a rule that this judge does not know")
    accesses = lines(ACCESS_LOG)
    for action in OPERATIONS:
        refused(action, "judge_changed")
    assert lines(ACCESS_LOG) == accesses


def test_a_version_changed_by_hand_is_a_corrupt_file(campaign: str) -> None:
    promote()
    with journal.locked(file(REGISTRY)) as opened:
        connection = opened._connection
        connection.execute("drop trigger no_update")
        connection.execute("update line set content = replace(content, ?, ?)", (journal.JUDGE, "f" * 64))
    with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
        replay(ID, lambda _: unreachable())


# The version is the one of the code that runs. In a copy of the real modules, only the tolerance is changed.


PROGRAM = """
import pathlib, sys
from decimal import Decimal
from cvntradeag import registry
root, late = sys.argv[1:]
registry.ROOT = pathlib.Path(root)
if late:
    assert "cvntradeag.replay" not in sys.modules
    path = pathlib.Path(registry.__file__).with_name("replay.py")
    path.write_text(path.read_text().replace("0.000001", "0.000002"))
from cvntradeag.replay import replay
from cvntradeag.verdict import Evidence, Interval

def measure(_):
    print("measured")
    return Evidence(Interval(Decimal("3.0000015"), Decimal(9)), None)  # recorded: 3 and 9

try:
    print(len(replay("dry-run", measure)))
except Exception as error:
    print(error)
"""


@pytest.fixture
def copied(campaign: str, tmp_path: Path) -> Path:
    """The module of the replay, in a copy of the source; the campaign has one trial, judged by the original."""
    promote()
    ignored = shutil.ignore_patterns("__pycache__")
    return shutil.copytree(SOURCE, tmp_path / "src", ignore=ignored) / "cvntradeag" / "replay.py"


def widen(module: Path, old: str = '"0.000001"', new: str = '"0.000002"') -> None:
    text = module.read_text(encoding="utf-8")
    assert text.count(old) == 1
    module.write_text(text.replace(old, new), encoding="utf-8")


def run(module: Path, late: str = "", program: str = PROGRAM) -> str:
    """What the program prints, then the last line of its error if it has one."""
    command = [sys.executable, "-c", program, str(registry.ROOT), late]
    environment = {name: value for name, value in os.environ.items() if not name.startswith("PYTHON")}
    environment["PYTHONPATH"] = str(module.parents[1])
    done = subprocess.run(command, env=environment, capture_output=True, text=True)
    return done.stdout + "".join(done.stderr.splitlines(keepends=True)[-1:])


BEYOND = "measured\ncode=metric_not_reproduced\n"


def test_another_tolerance_is_another_judge(copied: Path) -> None:
    assert run(copied) == BEYOND
    widen(copied)
    assert run(copied) == "code=judge_changed\n"


def test_a_module_changed_before_its_import_does_not_change_the_rules(copied: Path) -> None:
    assert run(copied, late="late") == BEYOND
    assert run(copied) == "code=judge_changed\n"  # the file has really changed


def make_stale(module: Path, old: str, new: str) -> None:
    """Python takes a bytecode for current if the size and the time of the file, in seconds, have not changed."""
    original, times = module.read_bytes(), (1_800_000_000, 1_800_000_000)
    widen(module, old, new)
    os.utime(module, times)
    py_compile.compile(str(module), doraise=True, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
    module.write_bytes(original)
    os.utime(module, times)
    # What Python alone would run is not the file.
    assert SourceFileLoader("x", str(module)).get_code("x") != compile(original, str(module), "exec")


def test_a_stale_bytecode_does_not_change_the_rules(copied: Path) -> None:
    make_stale(copied, '"0.000001"', '"0.000002"')
    assert run(copied) == BEYOND
    make_stale(copied.with_name("__init__.py"), "insert(0,", "insert(9,")  # the judge would run from its bytecodes
    assert run(copied) == "ImportError: code=judge_stale\n"


def test_the_version_covers_the_loader_and_the_limits_between_modules(copied: Path) -> None:
    def version() -> str:
        printed = run(copied, program="import cvntradeag; print(cvntradeag.JUDGE)").strip()
        assert journal.is_sha256(printed)  # an import that fails would be another text too
        return printed

    assert version() == journal.JUDGE
    verdict = copied.with_name("verdict.py")
    before = copied.read_bytes(), verdict.read_bytes()
    copied.write_bytes(before[0] + b"X = 1\n")
    moved = version()
    copied.write_bytes(before[0])
    verdict.write_bytes(b"X = 1\n" + before[1])  # the same bytes, end to end
    assert len({journal.JUDGE, moved, version()}) == 3
    verdict.write_bytes(before[1])
    assert version() == journal.JUDGE
    loader = copied.with_name("__init__.py")
    loader.write_bytes(loader.read_bytes() + b"# A comment\n")
    assert version() != journal.JUDGE
