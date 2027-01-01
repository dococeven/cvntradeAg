"""The dry run, as the owner will launch it, in a temporary clone of a temporary origin; then its report alone."""

import json
import os
import py_compile
import re
import shutil
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import dry_run, registry
from cvntradeag.charter import CharterError
from cvntradeag.dry_run import COMPLETE, EXPECTED, ID, INTERRUPTED, JUDGED, facts
from cvntradeag.journal import RegistryError
from cvntradeag.reader import open_once
from cvntradeag.replay import replay
from tests.campaigns import PROMOTED, kinds, lines
from tests.conftest import CHARTER, anchor, git
from tests.controls.test_reference import FROZEN

ROOT = Path(__file__).resolve().parents[2]
# The one change: the root of the campaigns, in every process, since each one starts by reading this file. The command
# may also be stopped at a point: killed, or held until the file `go` exists.
LAUNCHER = """
import os, signal, sys, time
from pathlib import Path
from cvntradeag import dry_run, registry

HERE = Path(__file__).resolve().parents[1]
registry.ROOT = HERE / "campaigns"

def stop(mode):
    if mode == "kill":
        os.kill(os.getpid(), signal.SIGKILL)
    (HERE / "held").touch()
    while not (HERE / "go").exists():
        time.sleep(0.01)

def stop_at(name, call, after, mode):
    action, calls = getattr(dry_run, name), []
    def stopped(*arguments, **fields):
        calls.append(name)
        if len(calls) == call and not after:
            stop(mode)
        result = action(*arguments, **fields)
        if len(calls) == call and after:
            stop(mode)
        return result
    setattr(dry_run, name, stopped)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        stop_at(sys.argv[1], int(sys.argv[2]), sys.argv[3] == "after", sys.argv[4])
    sys.exit(dry_run.main([]))
"""
# Function of the command, which call, before or after it; then the end of every later start. The marker is the line
# that `record_confirmation_failure` writes.
STOPS = [
    pytest.param(("record_result", 1, "before"), "fail", id="after a debit"),
    pytest.param(("record_result", 2, "after"), "fail", id="no trial open"),
    pytest.param(("authorize_opening", 1, "after"), "fail", id="after the authorisation"),
    pytest.param(("open_once", 1, "before"), "fail", id="after the opening"),
    pytest.param(("record_confirmation", 1, "before"), "fail", id="between the refusals"),
    pytest.param(("record_confirmation_failure", 1, "before"), "fail", id="just before the marker"),
    pytest.param(("record_confirmation_failure", 1, "after"), "pass", id="just after the marker"),
    pytest.param(("close_campaign", 1, "before"), "pass", id="before the closing"),
]
Stop = tuple[str, int, str]
HASH = "[0-9a-f]{64}"
EVENTS = {
    "requests_raced": r"requests=2 debits=\d",
    "reader_stopped": r"openings=\d reads=\d",
    "second_chance_refused": "code=[a-z_]+",
    "campaign_recovered": r"trials=\d confirmations=\d",
    "campaign_read": f"campaign=dry-run charter={HASH} judge={HASH} measure={HASH}",
    **{event: " ".join(rf"{name}=\d" for name in fields) for event, fields in EXPECTED.items()},
    "campaign_closed": f"sha256={HASH}",
    "dry_run_ended": "result=(pass|fail)",
    "dry_run_refused": "code=[a-z_]+",
}


@dataclass(frozen=True)
class Clone:
    """The repository of the owner, and the remote one where they merge."""

    here: Path
    origin: Path

    def start(self, *stop: object) -> subprocess.Popen[str]:
        command = [sys.executable, "launch.py", *map(str, stop)]
        environment = {**os.environ, "PYTHONPATH": "src", "PYTHONDONTWRITEBYTECODE": "1"}
        return subprocess.Popen(
            command, cwd=self.here / "clone", env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )

    def hold(self, *stop: object) -> subprocess.Popen[str]:
        """Returns once the command waits at the stop."""
        process, deadline = self.start(*stop, "hold"), time.monotonic() + 30
        while not (self.here / "held").exists():
            assert time.monotonic() < deadline
            time.sleep(0.01)
        return process

    def end(self, process: subprocess.Popen[str]) -> tuple[int, list[str]]:
        """The exit code and the trace, where nothing else than the listed events and fields may be."""
        printed, trace = process.communicate(timeout=60)
        assert printed == ""
        for line in trace.splitlines():
            event, _, fields = line.removeprefix("event=").partition(" ")
            assert re.fullmatch(EVENTS[event], fields), line
        return process.returncode, trace.splitlines()

    def run(self, *stop: object) -> tuple[int, list[str]]:
        return self.end(self.start(*stop))

    def files(self) -> list[bytes]:
        return [path.read_bytes() for path in sorted((self.here / "campaigns" / ID).iterdir())]


@pytest.fixture
def clone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Clone:
    """Cloned before the approval: only the fetch of the command can bring it."""
    origin = tmp_path / "origin"
    shutil.copytree(ROOT / "src", origin / "src", ignore=shutil.ignore_patterns("__pycache__"))
    (origin / "tests" / "controls").mkdir(parents=True)
    for path in FROZEN:
        shutil.copy(path, origin / "tests" / "controls")
    git(origin, "init", "-q", "-b", "main")
    anchor(origin)
    git(tmp_path, "clone", "-q", str(origin), "clone")
    git(tmp_path / "clone", "config", "--unset", "remote.origin.fetch")  # the command names the branch that it needs
    (tmp_path / "clone" / "launch.py").write_text(LAUNCHER, encoding="utf-8")
    anchor(origin, CHARTER)
    monkeypatch.setattr(registry, "ROOT", tmp_path / "campaigns")  # for the eyes of the test
    return Clone(tmp_path, origin)


def test_the_whole_run(clone: Clone) -> None:
    code, trace = clone.run()
    counted = [f"event={name} " + " ".join(f"{k}={v}" for k, v in fields.items()) for name, fields in EXPECTED.items()]
    hashed = [line for line in trace if "event=campaign_" in line]
    assert code == 0
    assert trace == [
        "event=requests_raced requests=2 debits=1",
        "event=reader_stopped openings=1 reads=0",
        "event=second_chance_refused code=already_opened",
        "event=second_chance_refused code=opening_incomplete",
        hashed[0],
        *counted,
        hashed[1],
        "event=dry_run_ended result=pass",
    ]
    # The test reads the files by itself, and names the cases by itself.
    found, requests = lines(), [line for line in lines() if line["kind"] == "requested"]
    asked = [(line["hypothesis"]["parameters"]["case"], line["outcome"], line["verdict"]) for line in requests]
    assert asked == [
        ("R01", "refused", "INFEASIBLE"),
        ("R07", "reserved", None),
        ("R06", "reserved", None),
        ("R08", "reserved", None),
        ("R08", "exhausted", None),
    ]
    assert [line["verdict"] for line in found if line["kind"] == "judged"] == ["KILL", "INCONCLUSIVE", "PROMOTE"]
    assert kinds()[-3:] == ["opening_authorized", "confirmation_failed", "closed"]
    assert kinds(registry.ACCESS_LOG) == ["opening"]
    assert f"judge={found[0]['judge']} " in hashed[0]


def test_a_closed_campaign_is_only_reported(clone: Clone) -> None:
    _, trace = clone.run()
    before = clone.files()
    shutil.rmtree(clone.origin)  # nothing is opened: nothing is fetched
    assert clone.run("replay", 1, "before", "kill") == (0, trace[4:])  # the command itself measures nothing again
    with (clone.here / "clone" / "src" / "cvntradeag" / "dry_run.py").open("a") as command:
        command.write("# another version\n")
    code, trace = clone.run()
    assert (code, trace[1:]) == (2, ["event=dry_run_refused code=measure_changed"])
    assert clone.files() == before


def test_no_campaign_without_the_approval_of_the_remote_branch(clone: Clone) -> None:
    def refused(code: str) -> None:
        assert clone.run() == (2, [f"event=dry_run_refused code={code}"])
        assert not (clone.here / "campaigns").exists()

    anchor(clone.origin)
    refused("charter_not_anchored")
    anchor(clone.origin, CHARTER)
    git(
        clone.here / "clone", "fetch", "-q", "origin", "+main:refs/remotes/origin/main"
    )  # a local copy that approves, and is no longer true
    anchor(clone.origin, CHARTER, CHARTER + b"\n")
    refused("charter_not_anchored")
    clone.origin.rename(clone.here / "away")
    refused("fetch_failed")


Change = tuple[str, dict[str, Any]]
CHANGES: list[Change] = [("R06", {"interval": [3, 9], "verdict": "PROMOTE"}), ("R08", {"interval": [2.5, 5]})]


def change_reference(folder: Path, change: Change) -> None:
    """The result and the expected answer change together: the run would agree with itself."""
    path = folder / "reference_verdicts.json"
    table = json.loads(path.read_text(encoding="utf-8"))
    next(case for case in table["cases"] if case["id"] == change[0]).update(change[1])
    path.write_text(json.dumps(table), encoding="utf-8")


@pytest.mark.parametrize("change", CHANGES, ids=["a verdict lost", "another interval"])
def test_a_changed_reference_is_refused_before_the_opening_and_after_the_end(clone: Clone, change: Change) -> None:
    controls = clone.here / "clone" / "tests" / "controls"
    reviewed = (controls / "reference_verdicts.json").read_bytes()
    change_reference(controls, change)
    assert clone.run() == (2, ["event=dry_run_refused code=reference_changed"])
    assert not (clone.here / "campaigns").exists()
    (controls / "reference_verdicts.json").write_bytes(reviewed)
    assert clone.run()[0] == 0
    before = clone.files()
    change_reference(controls, change)
    assert clone.run() == (2, ["event=dry_run_refused code=reference_changed"])
    assert clone.files() == before


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("change", CHANGES, ids=["a verdict lost", "another interval"])
def test_a_reference_that_changes_around_the_fetch_costs_no_campaign(clone: Clone, change: Change, side: str) -> None:
    controls = clone.here / "clone" / "tests" / "controls"
    reviewed = (controls / "reference_verdicts.json").read_bytes()
    command = clone.hold("_fetch", 1, side)
    change_reference(controls, change)
    (clone.here / "go").touch()
    assert clone.end(command) == (2, ["event=dry_run_refused code=reference_changed"])
    assert not (clone.here / "campaigns").exists()
    (controls / "reference_verdicts.json").write_bytes(reviewed)
    assert clone.run()[0] == 0


def test_a_changed_reference_leaves_an_interrupted_campaign_as_it_is(clone: Clone) -> None:
    assert clone.run("record_result", 1, "before", "kill")[0] < 0
    before = clone.files()
    change_reference(clone.here / "clone" / "tests" / "controls", CHANGES[0])
    assert clone.run() == (2, ["event=dry_run_refused code=reference_changed"])
    assert clone.files() == before


def test_a_stale_bytecode_does_not_run_under_the_hash_of_the_file(clone: Clone) -> None:
    """Python takes it for that of the file: same size, same date."""
    path = clone.here / "clone" / "src" / "cvntradeag" / "dry_run.py"
    source, date = path.read_bytes(), path.stat().st_mtime_ns
    other = source.replace(b'REFUSED = "R01"', b'REFUSED = "R04"')
    for content in (other, source):
        path.write_bytes(content)
        os.utime(path, ns=(date, date))
        if content is other:
            py_compile.compile(str(path), doraise=True)
    assert clone.run() == (2, ["event=dry_run_refused code=command_stale"])
    assert not (clone.here / "campaigns").exists()


def assert_ends(clone: Clone, result: str) -> None:
    """A start on a campaign that has begun: no second opening, read, confirmation or trial comes out of it."""
    asked = kinds().count("requested")
    code, trace = clone.run()
    assert (code, trace[-1]) == (0 if result == "pass" else 1, f"event=dry_run_ended result={result}")
    assert kinds(registry.ACCESS_LOG) in ([], ["opening"])
    assert kinds().count("requested") == asked and "confirmed" not in kinds() and kinds()[-1] == "closed"
    codes = [line["code"] for line in lines() if line["kind"] == "confirmation_failed"]
    assert (codes == [COMPLETE]) == (result == "pass")


@pytest.mark.parametrize(("stop", "result"), STOPS)
def test_a_command_that_is_killed_is_not_resumed(clone: Clone, stop: Stop, result: str) -> None:
    assert clone.run(*stop, "kill")[0] < 0
    assert_ends(clone, result)
    assert_ends(clone, result)


@pytest.mark.parametrize(("stop", "result"), STOPS)
def test_a_second_command_never_makes_a_false_success(clone: Clone, stop: Stop, result: str) -> None:
    first = clone.hold(*stop)
    assert_ends(clone, result)
    (clone.here / "go").touch()
    assert clone.end(first)[0] == 2
    assert_ends(clone, result)


def test_a_recovery_that_is_killed_is_taken_up_again(clone: Clone) -> None:
    assert clone.run("record_result", 1, "before", "kill")[0] < 0
    assert clone.run("close_campaign", 1, "before", "kill")[0] < 0
    assert_ends(clone, "fail")


# --- The checks of the exercise, in this process: each step goes wrong once ---


def dies() -> bytes:
    raise OSError


def raises(code: str) -> Callable[..., bytes]:
    def refused(*_: object) -> bytes:
        raise RegistryError(code)

    return refused


def instead(action: Callable[[], object], *ends: int) -> Callable[..., list[int]]:
    """In place of the processes: what they did, and how they ended."""

    def together(*_: object) -> list[int]:
        try:
            action()
        except RegistryError:
            pass
        return list(ends)

    return together


@pytest.mark.parametrize(
    ("name", "fault", "code"),
    [
        ("measure", lambda _: PROMOTED, "verdict_unexpected"),
        ("_together", instead(lambda: None, 0, 0), "one_debit_expected"),
        ("_together", instead(lambda: dry_run._ask("R08"), 0, 2), "one_debit_expected"),
        ("_together", instead(lambda: dry_run._ask("R11"), 0, 0), "trial_unexpected"),
    ],
    ids=["verdict", "no debit", "a contender that failed", "another case"],
)
def test_research_stops_at_the_first_surprise(
    approved: Path, monkeypatch: pytest.MonkeyPatch, name: str, fault: object, code: str
) -> None:
    registry.open_campaign(CHARTER)
    monkeypatch.setattr(dry_run, name, fault)
    with pytest.raises(RegistryError, match=f"^code={code}$"):
        dry_run._research()
    assert "opening_authorized" not in kinds()


KILLED = instead(lambda: open_once(ID, dies), -signal.SIGKILL)


@pytest.mark.parametrize(
    ("reader", "name", "fault", "code"),
    [
        (instead(lambda: open_once(ID, dies), 2), None, None, "interruption_expected"),
        (instead(lambda: open_once(ID, lambda: b""), -signal.SIGKILL), None, None, "interruption_expected"),
        (instead(lambda: None, -signal.SIGKILL), None, None, "interruption_expected"),
        (KILLED, "open_once", raises("campaign_busy"), "refusal_unexpected"),
        (KILLED, "open_once", lambda *_: b"", "refusal_expected"),
        (KILLED, "record_confirmation", raises("campaign_busy"), "refusal_unexpected"),
        (KILLED, "record_confirmation", lambda *_: "PROMOTE", "refusal_expected"),
    ],
    ids=["not killed", "read", "not opened", "opening busy", "opened twice", "confirmation busy", "confirmed"],
)
def test_the_proof_needs_every_check(
    approved: Path, monkeypatch: pytest.MonkeyPatch, reader: object, name: str | None, fault: object, code: str
) -> None:
    registry.open_campaign(CHARTER)
    for case in JUDGED:
        dry_run._judge(case, dry_run._ask(case).trial)
    monkeypatch.setattr(dry_run, "_together", reader)
    if name:
        monkeypatch.setattr(dry_run, name, fault)
    with pytest.raises(RegistryError, match=f"^code={code}$"):
        dry_run._confirmation()
    assert kinds()[-1] == "opening_authorized"


class ForeignError(Exception):
    code = "SENTINEL"


@pytest.mark.parametrize(
    ("error", "shown"),
    [
        (TypeError("SENTINEL"), "TypeError"),
        (ForeignError("SENTINEL"), "ForeignError"),
        (RegistryError("coded"), "coded"),
        (CharterError("charter_schema", "SENTINEL"), "charter_schema"),
    ],
)
def test_an_error_shows_our_code_or_its_type(error: Exception, shown: str, caplog: pytest.LogCaptureFixture) -> None:
    def fails() -> None:
        raise error

    caplog.set_level("INFO")
    assert dry_run._guarded(fails) == 2
    assert caplog.messages == [f"event=dry_run_refused code={shown}"]


# --- The report alone, on campaigns that the test builds ---


def build(
    refused: str | None = "R01",
    judged: tuple[str, ...] = JUDGED,
    contenders: str = "111",
    code: str = COMPLETE,
    source: Callable[[], bytes] = dies,
    failed: int = 0,
) -> None:
    registry.open_campaign(CHARTER)
    if refused:
        dry_run._ask(refused)
    for number, (case, contender) in enumerate(zip(judged, contenders, strict=True), 1):
        trial = dry_run._ask(case, contender).trial
        assert trial is not None and trial.number == number
        if number == failed:
            registry.record_failure(ID, number, INTERRUPTED)
        else:
            registry.record_result(ID, number, dry_run.measure(trial.hypothesis))
    dry_run._ask("R08", "1" if contenders[-1] == "2" else "2")
    registry.authorize_opening(ID, (3,))
    try:
        open_once(ID, source)
    except RegistryError:
        pass
    registry.record_confirmation_failure(ID, code)
    registry.close_campaign(ID)


def unequal() -> dict[str, dict[str, int]]:
    """The facts that are not the expected ones."""
    found = facts(dry_run._record(), len(replay(ID, dry_run.measure)))
    return {
        event: wrong
        for event, fields in found.items()
        if (wrong := {name: value for name, value in fields.items() if value != EXPECTED[event][name]})
    }


@pytest.mark.parametrize("contenders", ["111", "112"])
def test_either_contender_may_win(approved: Path, contenders: str) -> None:
    build(contenders=contenders)
    assert unequal() == {}
    assert dry_run.report() == 0


SUBSTITUTIONS: dict[str, tuple[dict[str, Any], dict[str, dict[str, int]]]] = {
    "another case with the same verdict": ({"judged": ("R07", "R06", "R11")}, {"requests_compared": {"equal": 4}}),
    "a case twice, another missing": (
        {"judged": ("R07", "R07", "R08"), "contenders": "121"},
        {"requests_compared": {"equal": 4}, "verdicts_compared": {"equal": 3}},
    ),
    "two cases in the other order": (
        {"judged": ("R06", "R07", "R08")},
        {"requests_compared": {"equal": 3}, "verdicts_compared": {"equal": 2}},
    ),
    "another refused case": ({"refused": "R04"}, {"requests_compared": {"equal": 4}}),
    "no proof of the exercise": ({"code": INTERRUPTED}, {"confirmation_counted": {"planned": 0}}),
    "a read that ended": ({"source": lambda: b"dummy"}, {"confirmation_counted": {"reads": 1}}),
    "a failed trial": (
        {"failed": 2},
        {"trials_counted": {"judged": 2, "failed": 1, "replayed": 2}, "verdicts_compared": {"equal": 3}},
    ),
}


@pytest.mark.parametrize(("changes", "expected"), SUBSTITUTIONS.values(), ids=SUBSTITUTIONS)
def test_another_run_does_not_pass(
    approved: Path, changes: dict[str, Any], expected: dict[str, dict[str, int]]
) -> None:
    build(**changes)
    assert unequal() == expected
    assert dry_run.report() == 1


def test_a_refusal_for_another_reason_or_none_does_not_pass(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    screening = dry_run._screening
    with monkeypatch.context() as patch:  # R01 is refused for its data rights too
        patch.setattr(dry_run, "_screening", lambda case: replace(screening(case), data_rights=case != "R01"))
        build()
    assert unequal() == {"requests_compared": {"equal": 4}}
    monkeypatch.setattr(registry, "ROOT", registry.ROOT / "other")
    build(refused=None)
    assert unequal()["requests_counted"] == {"requests": 4, "refused": 0}
    assert dry_run.report() == 1


def test_the_report_compares_each_field(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The registry refuses most of these lines, so they are changed just before the comparison."""
    build()
    record = dry_run._record()
    assert facts(record, 3) == EXPECTED
    for kind, change, event, wrong in (
        ("opening_authorized", {"trials": [1]}, "confirmation_counted", {"authorized": 0}),
        ("opening_authorized", {"trials": [1, 3]}, "confirmation_counted", {"authorized": 0}),
        ("confirmation_failed", {"kind": "confirmed"}, "confirmation_counted", {"confirmed": 1}),
        ("requested", {"reasons": ["coverage"]}, "requests_compared", {"equal": 0}),
        ("requested", {"outcome": "duplicate"}, "requests_compared", {"equal": 0}),
    ):
        changed = tuple(
            replace(line, content={**line.content, **change}) if line.content["kind"] == kind else line
            for line in record.lines
        )
        assert facts(replace(record, lines=changed), 3)[event].items() >= wrong.items()
    monkeypatch.setattr(dry_run, "measure", lambda _: PROMOTED)
    with pytest.raises(RegistryError, match="verdict_not_reproduced"):
        dry_run.report()


def test_each_use_of_the_reference_checks_it(approved: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Also when it changes after the first check: in the exercise, and in the process that reports."""
    build()
    hypothesis = dry_run._record().state.trials[1].hypothesis
    controls = shutil.copytree(dry_run.CONTROLS, tmp_path / "controls")
    monkeypatch.setattr(dry_run, "CONTROLS", controls)
    assert dry_run.report() == 0
    change_reference(controls, CHANGES[1])
    for use in (dry_run.report, lambda: dry_run._ask("R07"), lambda: dry_run.measure(hypothesis)):
        with pytest.raises(RegistryError, match="^code=reference_changed$"):
            use()


def test_the_cases_come_from_the_bytes_that_were_checked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The file changes just after it is read."""
    reviewed = (dry_run.CONTROLS / "reference_verdicts.json").read_bytes()
    (tmp_path / "reference_verdicts.json").write_bytes(reviewed)
    change_reference(tmp_path, CHANGES[1])
    reads = iter([reviewed, (tmp_path / "reference_verdicts.json").read_bytes()])
    monkeypatch.setattr(Path, "read_bytes", lambda _: next(reads))
    assert dry_run._case("R08")["interval"] == [3, 9]
    with pytest.raises(RegistryError, match="reference_changed"):
        dry_run._case("R08")


def test_another_detectable_effect_does_not_pass(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Same outcomes, reasons and verdicts."""
    screening = dry_run._screening
    with monkeypatch.context() as patch:
        patch.setattr(dry_run, "_screening", lambda case: replace(screening(case), mde=Decimal(7)))
        build()
    assert unequal() == {"requests_compared": {"equal": 0}}


def test_a_report_judges_neither_another_measure_nor_an_open_campaign(
    approved: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry.open_campaign(CHARTER)
    with pytest.raises(RegistryError, match="campaign_not_closed"):
        dry_run.report()
    registry.close_campaign(ID)
    assert dry_run.report() == 1
    monkeypatch.setattr(registry, "ROOT", registry.ROOT / "other")
    build()
    monkeypatch.setattr(dry_run, "MEASURE", "1" * 64)
    with pytest.raises(RegistryError, match="measure_changed"):
        dry_run.report()


@pytest.mark.parametrize("code", [0, 1, 2])
def test_make_tells_a_success_from_the_rest(tmp_path: Path, code: int) -> None:
    """The recipe only, with a stand-in for `uv run`: the real command would use the real root."""
    shutil.copy(ROOT / "Makefile", tmp_path)
    runner = tmp_path / "runner"
    runner.write_text(f'#!/bin/sh\necho "$PYTHONPATH $@"\nexit {code}\n', encoding="utf-8")
    runner.chmod(0o700)
    result = subprocess.run(
        ["make", "-s", "dry-run", f"UV_RUN={runner}"], cwd=tmp_path, capture_output=True, text=True, check=False
    )
    assert result.stdout == "src python -m cvntradeag.dry_run\n"
    assert (result.returncode == 0) == (code == 0)


def test_the_command_has_no_option() -> None:
    with pytest.raises(SystemExit):
        dry_run.main(["--root", "elsewhere"])
