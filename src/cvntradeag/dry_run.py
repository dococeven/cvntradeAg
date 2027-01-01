"""The dry run: every part of the judge together, once, on the frozen dummy campaign (Need, M1).

It has no option, and opens its campaign like any other: no charter, root or repository can be chosen here. It is not a
module of the judge. Its trace holds counts, codes and hashes, never a verdict or a line of the registry (A0008).
"""

import argparse
import hashlib
import multiprocessing
import os
import signal
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from decimal import Decimal
from json import loads
from multiprocessing.synchronize import Barrier
from pathlib import Path
from typing import Any

from cvntradeag import registry
from cvntradeag.admission import Reason, Screening
from cvntradeag.anchors import REPOSITORY
from cvntradeag.charter import CharterError
from cvntradeag.journal import Line, RegistryError, locked
from cvntradeag.log import log_event, show_logs
from cvntradeag.reader import open_once
from cvntradeag.registry import (
    Answer,
    Hypothesis,
    State,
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
from cvntradeag.replay import replay
from cvntradeag.verdict import Evidence, Interval

CONTROLS = REPOSITORY / "tests" / "controls"
ID = "dry-run"
# The frozen cases give both the results and the expected answers: no other version of them may be used.
REFERENCE = "fd16505e2d365ecffdaa72f1f87696f6b7d6a211cdf0a37e69468dc62b307eca"  # pragma: allowlist secret
SOURCE = Path(__file__).read_bytes()
IS_CURRENT = sys._getframe().f_code == compile(SOURCE, __file__, "exec")  # not a stale bytecode of this file
MEASURE = hashlib.sha256(SOURCE).hexdigest()  # this file holds the dummy measure
PROCESSES = multiprocessing.get_context("spawn")
WAIT_SECONDS = 30.0

# The cases that must run, and their roles. Two contenders ask for the last one, which is the candidate to confirm.
REFUSED = "R01"
JUDGED = ("R07", "R06", "R08")
CANDIDATE = len(JUDGED)  # the number of the last trial
CONTENDERS = ("1", "2")
# The code of the failed confirmation. The first is the proof that the exercise is complete: one place writes it.
COMPLETE, INTERRUPTED = "planned_interruption", "interrupted"

EXPECTED: dict[str, dict[str, int]] = {
    "requests_counted": {"requests": 5, "refused": 1, "reserved": 3, "exhausted": 1},
    "trials_counted": {"judged": 3, "failed": 0, "replayed": 3},
    "confirmation_counted": {
        "authorized": 1,  # the candidate, and nothing else
        "openings": 1,
        "reads": 0,
        "confirmed": 0,
        "failed": 1,
        "planned": 1,
    },
    "requests_compared": {"expected": 5, "equal": 5},
    "verdicts_compared": {"expected": 4, "equal": 4},
}


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise RegistryError(code)


# --- The dummy cases ---


def _cases() -> dict[str, dict[str, Any]]:
    """As frozen before the judge was written (`CVN-N018-EA-S03`): each time, from the bytes that were checked."""
    content = (CONTROLS / "reference_verdicts.json").read_bytes()
    _require(hashlib.sha256(content).hexdigest() == REFERENCE, "reference_changed")
    return {case["id"]: case for case in loads(content, parse_float=Decimal)["cases"]}


def _case(name: str) -> dict[str, Any]:
    return _cases()[name]


def _hypothesis(case: str, contender: str) -> Hypothesis:
    effect, parameters = Decimal(_case(case)["expected_effect"]), {"case": case, "contender": contender}
    return Hypothesis("dummy-family", "Invented", MEASURE, parameters, effect, "Invented")


def _screening(case: str) -> Screening:
    return Screening(True, True, True, True, Decimal(_case(case)["mde"]))


def measure(hypothesis: Hypothesis) -> Evidence:
    """A dummy: the interval of the case that the parameters name."""
    lower, upper = _case(hypothesis.parameters["case"])["interval"]
    return Evidence(Interval(Decimal(lower), Decimal(upper)), None)


def _ask(case: str, contender: str = CONTENDERS[0]) -> Answer:
    return request_trial(ID, _hypothesis(case, contender), _screening(case))


# --- Processes ---


def _guarded(action: Callable[..., int | None], *arguments: Any) -> int:
    """The exit code. An error shows its code or its type, never its text: it may quote the record (A0008)."""
    show_logs()
    try:
        _require(IS_CURRENT, "command_stale")
        return action(*arguments) or 0
    except (RegistryError, CharterError) as error:
        code = error.code
    except Exception as error:  # noqa: BLE001 -- logged, and turned into an error state
        code = type(error).__name__
    log_event("dry_run_refused", code=code)
    return 2


def _child(action: Callable[..., int | None], *arguments: Any) -> None:
    sys.exit(_guarded(action, *arguments))


def _together(action: Callable[..., int | None], *calls: tuple[Any, ...]) -> list[int | None]:
    """The exit codes of one new process for each call."""
    processes = [PROCESSES.Process(target=_child, args=(action, *arguments), daemon=True) for arguments in calls]
    for process in processes:
        process.start()
    for process in processes:
        process.join(2 * WAIT_SECONDS)
    return [process.exitcode for process in processes]


def _contend(contender: str, start: Barrier) -> None:
    start.wait(WAIT_SECONDS)
    _ask(JUDGED[-1], contender)


def _killed_while_reading() -> None:
    def source() -> bytes:
        os.kill(os.getpid(), signal.SIGKILL)
        return b""

    open_once(ID, source)


# --- The record ---


@dataclass(frozen=True)
class Record:
    """A copy of the two files, checked by the registry."""

    state: State
    lines: tuple[Line, ...]
    accesses: tuple[str, ...]

    def of(self, kind: str) -> list[Any]:
        return [line.content for line in self.lines if line.content["kind"] == kind]


def _record() -> Record:
    with registry.held(ID) as campaign, locked(campaign.access_log) as log:
        accesses = tuple(line.content["kind"] for line in log.lines)
        return Record(campaign.state, tuple(campaign.journal.lines), accesses)


# --- The exercise ---


def _fetch() -> None:
    """The approval of the owner is on the remote branch. An old local copy is not enough."""
    branch = "+refs/heads/main:refs/remotes/origin/main"
    command = ["git", "-C", str(REPOSITORY), "fetch", "--quiet", "origin", branch]
    try:
        subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=2 * WAIT_SECONDS)
    except OSError, subprocess.SubprocessError:
        raise RegistryError("fetch_failed") from None


def _judge(case: str, trial: Trial | None) -> None:
    if trial is None or trial.hypothesis.parameters["case"] != case:
        raise RegistryError("trial_unexpected")
    decision = record_result(ID, trial.number, measure(trial.hypothesis))
    _require(decision == _case(case)["verdict"], "verdict_unexpected")


def _research() -> None:
    _require(_ask(REFUSED).outcome == "refused", "refusal_expected")
    *first, last = JUDGED
    for case in first:
        _judge(case, _ask(case).trial)
    debits, start = len(_record().state.trials), PROCESSES.Barrier(len(CONTENDERS))
    ends = _together(_contend, *((contender, start) for contender in CONTENDERS))
    trials = _record().state.trials
    log_event("requests_raced", requests=len(CONTENDERS), debits=len(trials) - debits)
    _require(ends == [0, 0] and len(trials) == debits + 1, "one_debit_expected")
    _judge(last, trials.get(CANDIDATE))


def _refusal(action: Callable[[], object], expected: str) -> None:
    try:
        action()
    except RegistryError as error:
        log_event("second_chance_refused", code=error.code)
        _require(error.code == expected, "refusal_unexpected")
    else:
        raise RegistryError("refusal_expected")


def _confirmation() -> None:
    """The reader is killed, and nothing can replace what it did not read."""
    authorize_opening(ID, (CANDIDATE,))
    ends, record = _together(_killed_while_reading, ()), _record()
    log_event("reader_stopped", openings=record.accesses.count("opening"), reads=record.accesses.count("read"))
    _require(ends == [-signal.SIGKILL] and record.accesses == ("opening",), "interruption_expected")
    evidence = measure(record.state.trials[CANDIDATE].hypothesis)
    _refusal(lambda: open_once(ID, lambda: b""), "already_opened")
    _refusal(lambda: record_confirmation(ID, CANDIDATE, evidence), "opening_incomplete")
    record_confirmation_failure(ID, COMPLETE)  # the end of the exercise: only the closing remains


def _recover(state: State) -> None:
    """What was interrupted is recorded as failed, never resumed (A0007 invariant 4)."""
    trials, waiting = [trial.number for trial in state.trials.values() if trial.is_open], bool(state.unconfirmed)
    log_event("campaign_recovered", trials=len(trials), confirmations=int(waiting))
    for number in trials:
        record_failure(ID, number, INTERRUPTED)
    if waiting:
        record_confirmation_failure(ID, INTERRUPTED)


# --- The report ---


def _as_recorded(case: str, contender: str, outcome: str, *reasons: Reason) -> dict[str, Any]:
    hypothesis, screening = _hypothesis(case, contender), _screening(case)
    return {
        "hypothesis": {**vars(hypothesis), "expected_annual_excess": str(hypothesis.expected_annual_excess)},
        "screening": {**vars(screening), "mde": str(screening.mde)},
        "outcome": outcome,
        "reasons": list(reasons),
    }


def _compared(expected: Sequence[Any], found: Sequence[Any]) -> dict[str, int]:
    equal = sum(one == other for one, other in zip(expected, found, strict=False))
    return {"expected": len(expected), "equal": equal}


def _compared_requests(requests: Sequence[dict[str, Any]], winner: str, loser: str) -> dict[str, int]:
    only, (*first, last) = CONTENDERS[0], JUDGED
    expected = [
        _as_recorded(REFUSED, only, "refused", Reason.EFFECT_BELOW_MDE),
        *(_as_recorded(case, only, "reserved") for case in first),
        _as_recorded(last, winner, "reserved"),
        _as_recorded(last, loser, "exhausted"),
    ]
    return _compared(expected, [{name: request[name] for name in expected[0]} for request in requests])


def facts(record: Record, replayed: int) -> dict[str, dict[str, int]]:
    """What the files say, against the cases that had to run: a record does not choose its own reference."""
    requests, trials, failures = record.of("requested"), record.state.trials.values(), record.of("confirmation_failed")
    outcomes = [request["outcome"] for request in requests]
    verdicts = [request["verdict"] for request in requests[:1]] + [trial.verdict for trial in trials]
    orders = (CONTENDERS, CONTENDERS[::-1])  # either may win
    return {
        "requests_counted": {
            "requests": len(requests),
            **{outcome: outcomes.count(outcome) for outcome in ("refused", "reserved", "exhausted")},
        },
        "trials_counted": {
            "judged": sum(trial.verdict is not None for trial in trials),
            "failed": sum(trial.failure is not None for trial in trials),
            "replayed": replayed,
        },
        "confirmation_counted": {
            "authorized": sum(line["trials"] == [CANDIDATE] for line in record.of("opening_authorized")),
            "openings": record.accesses.count("opening"),
            "reads": record.accesses.count("read"),
            "confirmed": len(record.of("confirmed")),
            "failed": len(failures),
            "planned": sum(line["code"] == COMPLETE for line in failures),
        },
        "requests_compared": max(
            (_compared_requests(requests, *order) for order in orders), key=lambda fields: fields["equal"]
        ),
        "verdicts_compared": _compared([_case(case)["verdict"] for case in (REFUSED, *JUDGED)], verdicts),
    }


def report() -> int:
    """From the two files alone. It writes nothing in them."""
    _cases()  # before the replay, which hides the error of a measure
    record = _record()
    charter, requests = record.state.rules(), record.of("requested")
    judge = record.lines[0].content["judge"]
    log_event("campaign_read", campaign=ID, charter=charter.sha256, judge=judge, measure=MEASURE)
    _require(all(line["hypothesis"]["strategy_sha256"] == MEASURE for line in requests), "measure_changed")
    _require(record.state.closed, "campaign_not_closed")
    found = facts(record, len(replay(ID, measure)))
    for event, fields in found.items():
        log_event(event, **fields)
    log_event("campaign_closed", sha256=record.lines[-1].sha256)
    passed = found == EXPECTED
    log_event("dry_run_ended", result="pass" if passed else "fail")
    return 0 if passed else 1


def run() -> int:
    _cases()  # before any step, the recovery included
    if not (registry.ROOT / ID).exists():
        _fetch()
        charter = (CONTROLS / "dry_run_charter.toml").read_bytes()
        _cases()  # again: the fetch takes time, and the opening cannot be undone
        open_campaign(charter)
        _research()
        _confirmation()
        close_campaign(ID)
    elif not (state := _record().state).closed:
        _recover(state)
        close_campaign(ID)
    end = _together(report, ())[0]
    return end if end in (0, 1) else 2


def main(arguments: list[str]) -> int:
    argparse.ArgumentParser(prog="dry-run", description="The dry run of the laboratory, once").parse_args(arguments)
    return _guarded(run)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
