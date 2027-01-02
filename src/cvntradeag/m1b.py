"""Commands of M1b: `trial` of the difficulty, `run` of the comparison, `score` of their records without any call.

Only the owner launches the first two: they call the real model and cost money. Two envelopes, one folder each under
`ROOT`; their records are the only source of what was spent (plan of CVN-N018-EG-S08, §3.6 to §3.8).
"""

import argparse
import hashlib
import math
import os
import pwd
import shutil
import signal
import subprocess
import sys
from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Any

from cvntradeag import client, contribution, m0, references, worlds
from cvntradeag.attempts import COMPLETED, Attempt, BenchError, Row, read_batch
from cvntradeag.bench import Client, Limits, Model, check_image, conforms, run_attempts
from cvntradeag.contribution import METHODS, Outcome, Result, State, read_attempt, read_state
from cvntradeag.log import log_event, show_logs
from cvntradeag.research import main as research

REPOSITORY = m0.REPOSITORY
ROOT = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".cvntradeag" / "m1b"  # denied to Claude Code
BUDGETS = {"trial": Decimal(10), "run": Decimal(50)}  # USD, measurements included
TRIAL_COST = Decimal(5)  # expected: a second trial that could not end within the envelope does not start
TRIAL_WORLDS = {"broad": 6, "local": 12}
RUN_WORLDS = {"broad": 16, "local": 32, "weak": 6, "none": 6}
# The worlds of the trial where each other method runs once, only to show that it works and what it costs.
SINGLE_ON, AGENT_ON = (1, 2, 7, 8, 9, 10), (3, 11, 12)
# The first trial, of 2027-01-01, has no journal: what it was and what it cost are written here.
FIRST_TRIAL = {
    "commit": "c8be3782688b13e176ff6f372f75a20cd86aa353",  # pragma: allowlist secret -- a public commit
    "measurement": "0.023632",
    "billed": {"single": "0.2008", "independent": "2.3730", "agent": "0.1721"},
}
# What may not change between the accepted trial and the run, with the limits and the model.
FROZEN = ("worlds.py", "admission.py", "verdict.py", "charter.py", "research/main.py", "research/instructions.md")


def limits() -> Limits:
    return replace(m0.limits(), calls=research.CALLS, output_tokens=research.OUTPUT_TOKENS)


# --- What is assigned ---


def _git(*arguments: str) -> str:
    command = ["git", "-C", str(REPOSITORY), *arguments]
    try:
        return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()
    except subprocess.CalledProcessError:
        raise BenchError("repository_unreadable") from None


def frozen_hash() -> str:
    source = REPOSITORY / "src" / "cvntradeag"
    content = [(name, (source / name).read_bytes()) for name in FROZEN]
    return hashlib.sha256(repr((content, limits(), m0.MODEL, m0.PARAMETERS)).encode()).hexdigest()


def make_worlds(kind: str, commit: str) -> dict[str, worlds.World]:
    """The worlds of the run come from the merged commit: nobody knows them before the freeze."""
    if kind == "trial":
        return dict(worlds.make_worlds("visible-trial", TRIAL_WORLDS))
    return dict(worlds.make_worlds(commit, RUN_WORLDS))


def assign(kind: str, names: Sequence[str]) -> list[Attempt]:
    if kind == "run":
        return [Attempt(name, method, 1) for name in names for method in METHODS]
    chosen = {"single": SINGLE_ON, "agent": AGENT_ON, "independent": range(1, len(names) + 1)}
    numbered = enumerate(names, 1)
    return [Attempt(name, method, 1) for number, name in numbered for method in METHODS if number in chosen[method]]


# --- Records ---


def read_folder(folder: Path) -> tuple[dict[str, worlds.World], dict[str, Any], list[Row]]:
    """A batch and its worlds, drawn again. Refused if they are not those that the methods received."""
    kind, batch = folder.name.partition("-")[0], m0.read_json(folder / "batch.json")
    drawn = make_worlds(kind, batch["commit"])
    assigned = [[one.case, one.method, one.repetition] for one in assign(kind, list(drawn))]
    if batch["briefs"] != {name: world.brief() for name, world in drawn.items()} or batch["attempts"] != assigned:
        raise BenchError("batch_changed")
    return drawn, batch, read_batch(folder)


def read_results(drawn: dict[str, worlds.World], batch: dict[str, Any], rows: Sequence[Row]) -> list[Result]:
    return [read_attempt(batch, row, drawn[row.attempt.case]) for row in rows]


def _read_states(drawn: dict[str, worlds.World], batch: dict[str, Any], rows: Sequence[Row]) -> list[State]:
    return [read_state(batch, row, drawn[row.attempt.case]) for row in rows if row.outcome != "not_started"]


def _journal(folder: Path) -> Path:
    """The attempts of a batch that were allowed to start, in order. Beside the folder: both are not lost together."""
    return folder.with_name(f"{folder.name}.started")


def _read_journal(folder: Path) -> list[str]:
    path = _journal(folder)
    return path.read_text(encoding="utf-8").split() if path.exists() else []


def _note_start(folder: Path, name: str) -> None:
    with _journal(folder).open("a", encoding="utf-8") as handle:
        handle.write(f"{name}\n")
        handle.flush()
        os.fsync(handle.fileno())


def _is_continuous(folder: Path, rows: Sequence[Row]) -> bool:
    """Each attempt that was allowed to start still has its files, and no other has any."""
    return [row.attempt.id for row in rows if row.outcome != "not_started"] == _read_journal(folder)


def check_first_trial() -> None:
    """Nothing more is paid unless all its files are there: it used one trial of two, and a part of their budget.

    Its bills are compared as they were published: for each method, rounded up to four decimals.
    Its format is that of its time, without the reason for the end of each reply. It proves nothing else.
    """
    envelope = ROOT / "trial"
    try:
        batch, rows = m0.read_json(envelope / "trial-1" / "batch.json"), read_batch(envelope / "trial-1")
        found = {
            "commit": batch["commit"],
            "measurement": m0.read_json(envelope / "measurement-1" / "measurement.end.json")["cost"],
            "billed": {
                method: _usd(
                    sum(
                        (Decimal(one.record["cost"]) for one in rows if one.attempt.method == method and one.record),
                        Decimal(0),
                    )
                )
                for method in METHODS
            },
        }
        is_whole = all(row.outcome == COMPLETED and conforms(batch, row) for row in rows)
    except OSError, ValueError, KeyError, TypeError, ArithmeticError:
        raise BenchError("first_trial_lost") from None
    if (
        not is_whole
        or found != FIRST_TRIAL
        or [row.attempt for row in rows] != assign("trial", list(make_worlds("trial", "")))
    ):
        raise BenchError("first_trial_lost")


def _read_spent(envelope: Path) -> Decimal:
    """From the records, with the full allowance of each attempt whose files are lost."""
    check_first_trial()
    lost = 0
    for path in envelope.glob("*.started"):
        folder = path.with_suffix("")
        rows = read_batch(folder) if (folder / "batch.json").exists() else []
        kept = {row.attempt.id for row in rows if row.outcome != "not_started"}
        lost += len(set(_read_journal(folder)) - kept)
    return m0.read_spent(envelope).total + lost * limits().highest_cost


def _is_open(rows: Sequence[Row]) -> bool:
    return any(row.outcome == "not_started" for row in rows)


def check_evidence(states: Sequence[State], kind: str) -> None:
    """Nothing more is spent once the reading can only be `undetermined` or `unusable`. It looks at no effect."""
    if State.NO_EVIDENCE in states:
        raise BenchError("evidence_lost")
    if kind == "run" and states.count(State.UNKNOWN_BILL) > contribution.UNKNOWN_BILLS:
        raise BenchError("too_many_unknown_bills")


# --- Launches ---


@contextmanager
def _stop_on_request() -> Iterator[Callable[[], bool]]:
    """Ctrl-C, or a closed terminal, stops the command after the attempt in progress."""
    asked: list[int] = []
    signals = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)
    previous = [signal.signal(one, lambda number, frame: asked.append(number)) for one in signals]
    try:
        yield lambda: bool(asked)
    finally:
        for one, handler in zip(signals, previous, strict=True):
            signal.signal(one, handler)


@contextmanager
def _awake() -> Iterator[None]:
    """A computer that sleeps could lose the attempt in progress. Elsewhere than on a Mac, this is for the owner."""
    command = shutil.which("caffeinate")
    log_event("sleep_prevented", active=int(command is not None))
    if command is None:
        yield
        return
    guard = subprocess.Popen([command, "-i", "-s", "-w", str(os.getpid())], start_new_session=True)
    try:
        yield
    finally:
        guard.terminate()
        guard.wait()


def longest_prompt(drawn: dict[str, worlds.World]) -> str:
    """Of the kind that the agent sends last, with three reports."""
    judge = references.play(next(iter(drawn.values())), feedback=True)
    report = {name: value for name, value in judge.report().items() if name != "type"}
    return max((research.compose("agent", world.brief(), [report] * 3) for world in drawn.values()), key=len)


def launch(kind: str, folder: Path, call: Client) -> None:
    """Assigns the batch of this folder and runs it, or goes on with the attempts that never started."""
    envelope, highest = folder.parent, limits().highest_cost
    drawn = make_worlds(kind, _git("rev-parse", "HEAD"))

    def may_start() -> bool:
        if is_stopped():
            raise BenchError("stop_requested")
        rows = read_batch(folder)
        if not _is_continuous(folder, rows):
            raise BenchError("evidence_lost")
        check_evidence(_read_states(drawn, m0.read_json(folder / "batch.json"), rows), kind)
        if _read_spent(envelope) + highest > BUDGETS[kind]:
            return False
        _note_start(folder, next(row.attempt.id for row in rows if row.outcome == "not_started"))
        return True

    check_image()  # before the measurement, which is paid
    if not (folder / "batch.json").exists():
        if _read_journal(folder):
            raise BenchError("evidence_lost")
        if _read_spent(envelope) + m0.MEASUREMENT_COST + highest > BUDGETS[kind]:
            raise BenchError("budget_exceeded")
        m0.measure(envelope, call, longest_prompt(drawn))
    folder.mkdir(exist_ok=True)
    with _stop_on_request() as is_stopped, _awake():
        run_attempts(
            REPOSITORY,
            dict.fromkeys(METHODS, REPOSITORY / "src" / "cvntradeag" / "research"),
            {name: world.brief() for name, world in drawn.items()},
            assign(kind, list(drawn)),
            Model(m0.MODEL, m0.PARAMETERS, call),
            limits(),
            folder,
            may_start,
            lambda attempt: worlds.Judge(drawn[attempt.case], attempt.method),
            {"frozen": frozen_hash()},
        )


@contextmanager
def _open_envelope(kind: str) -> Iterator[Path]:
    if _git("status", "--porcelain"):
        raise BenchError("repository_not_clean")
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    with m0.locked(ROOT):
        envelope = ROOT / kind
        envelope.mkdir(mode=0o700, exist_ok=True)
        yield envelope


def _choose_trial(envelope: Path) -> Path:
    """The second trial, which is the last one: to launch or to go on with. Otherwise, the reason why it cannot be."""
    folder = envelope / "trial-2"
    if not (folder / "batch.json").exists():
        spent = _read_spent(envelope)
        if spent + max(TRIAL_COST, spent) > BUDGETS["trial"]:
            raise BenchError("budget_exceeded")
        return folder
    drawn, batch, rows = read_folder(folder)
    is_whole = _is_continuous(folder, rows) and State.NO_EVIDENCE not in _read_states(drawn, batch, rows)
    if batch["commit"] == _git("rev-parse", "HEAD") and _is_open(rows) and is_whole:
        return folder
    raise BenchError(f"trial_{contribution.read_trial(read_results(drawn, batch, rows))}")


def trial(call: Client) -> None:
    with _open_envelope("trial") as envelope:
        folder = _choose_trial(envelope)
        launch("trial", folder, call)
    score(folder)


def check_launch() -> None:
    """The run needs an accepted trial of the same worlds, prompts and limits, and a projection within its budget."""
    folder = ROOT / "trial" / "trial-2"
    if not (folder / "batch.json").exists():
        raise BenchError("trial_not_accepted")
    drawn, batch, rows = read_folder(folder)
    results = read_results(drawn, batch, rows)
    if contribution.read_trial(results) != "accepted":
        raise BenchError("trial_not_accepted")
    if batch["frozen"] != frozen_hash():
        raise BenchError("frozen_content_changed")
    projection = contribution.project_cost(results, sum(RUN_WORLDS.values()), m0.MEASUREMENT_COST)
    log_event("run_projected", cost=_usd(projection), limit=str(BUDGETS["run"]))
    if projection > BUDGETS["run"]:
        raise BenchError("projection_over_budget")


def run(call: Client) -> None:
    """Once, from the merged commit. Started again, it only goes on with what never started."""
    with _open_envelope("run") as envelope:
        folder = envelope / "run-1"
        if not (folder / "batch.json").exists():
            _git("fetch", "--quiet", "origin", "main")
            if _git("rev-parse", "HEAD") != _git("rev-parse", "refs/remotes/origin/main"):
                raise BenchError("commit_not_merged")
            check_launch()
        elif not _is_open(read_batch(folder)):
            raise BenchError("run_exists")
        launch("run", folder, call)
    score(folder)


# --- What is published ---


def _usd(amount: Decimal | Fraction) -> str:
    """Rounded up: never below the amount that was compared."""
    return f"{math.ceil(Fraction(amount) * 10_000) / 10_000:.4f}"


def _add_bills(results: Sequence[Result]) -> dict[str, str]:
    """Two sums, never one: what the usage says, and the allowance counted for each unknown bill."""
    billed = sum((one.billed for one in results), Decimal(0))
    counted = sum((one.counted for one in results), Decimal(0))
    return {"billed": _usd(billed), "counted": _usd(counted)}


def score(folder: Path) -> None:
    """From the records alone, without any call."""
    drawn, batch, rows = read_folder(folder)
    if _git("diff", "--name-only", batch["commit"], "--", "src/cvntradeag"):
        raise BenchError("reader_changed")  # a result is read by the version that gave it
    results = read_results(drawn, batch, rows)
    for method in METHODS:
        mine = [one for one in results if one.method == method]
        unknown = sum(one.state == State.UNKNOWN_BILL for one in mine)
        log_event("costs_computed", method=method, attempts=len(mine), **_add_bills(mine), unknown_bills=unknown)
    if folder.name.startswith("trial-"):
        _score_trial(results)
    else:
        _score_run(drawn, rows, results)


def _score_trial(results: Sequence[Result]) -> None:
    """The effects found by the two other methods stay unsaid: no choice may rest on an advantage of the agent."""
    counted = Counter(one.outcome for one in results if one.method == "independent")
    others = [one for one in results if one.method != "independent"]
    log_event("trial_counted", **{str(name): counted[name] for name in Outcome})
    log_event(
        "trial_others_counted",
        attempts=len(others),
        technical=sum(one.outcome in contribution.TECHNICAL for one in others),
        no_evidence=sum(one.state == State.NO_EVIDENCE for one in others),
    )
    log_event("trial_read", reading=contribution.read_trial(results))


def _score_run(drawn: dict[str, worlds.World], rows: Sequence[Row], results: Sequence[Result]) -> None:
    for method, kind in product(METHODS, worlds.KINDS):
        mine = [pair for pair in zip(rows, results, strict=True) if (pair[1].method, pair[1].kind) == (method, kind)]
        outcomes = Counter(result.outcome for _, result in mine)
        log_event("outcomes_counted", method=method, kind=kind, **{str(name): outcomes[name] for name in Outcome})
        counts = sum((contribution.describe(row) for row, _ in mine), Counter[str]())
        described = {name: counts[name] for name in contribution.DESCRIBED}
        bills = _add_bills([result for _, result in mine])
        log_event("attempts_described", method=method, kind=kind, **described, **bills)
    for method in METHODS:
        false = sum(one.method == method and one.outcome == Outcome.FALSE_PROMOTION for one in results)
        limit = contribution.upper_limit(false, len(drawn))
        log_event("false_promotions_counted", method=method, count=false, upper_limit_percent=f"{100 * limit:.1f}")
    for feedback in (False, True):
        found = sum(references.finds(world, feedback) for world in drawn.values())
        log_event("script_counted", feedback=int(feedback), found=found)
    differences = [contribution.compare(results, *pair) for pair in contribution.COMPARISONS]
    for one in differences:
        _log_difference(one)
    log_event("run_read", reading=contribution.read_run(results, differences))


def _log_difference(one: contribution.Difference) -> None:
    log_event(
        "methods_compared",
        method=one.method,
        other=one.other,
        worlds=one.worlds,
        points=f"{100 * one.worlds / one.total:.1f}",
        low=f"{100 * one.low / one.total:.1f}",
        high=f"{100 * one.high / one.total:.1f}",
        gain=int(one.is_gain),
        lowest_if_known=one.lowest_if_known,
        highest_if_known=one.highest_if_known,
        added_cost=f"{one.added_cost:.4f}",
        added_cost_per_effect=f"{one.added_cost / one.worlds:.4f}" if one.worlds > 0 else "none",
    )


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="m1b", description="Commands of M1b")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("trial", "try the difficulty on visible worlds"), ("run", "compare the methods, once")):
        command = commands.add_parser(name, help=f"{text}; calls the real model and costs money")
        command.add_argument("--key", type=Path, required=True, help="private file that holds the key")
    command = commands.add_parser("score", help="read the records again, without any call")
    command.add_argument("name", choices=("trial-2", "run-1"))
    options = parser.parse_args(arguments)
    show_logs()
    try:
        if options.command == "score":
            score(ROOT / options.name.partition("-")[0] / options.name)
        else:
            launched = trial if options.command == "trial" else run
            launched(client.connect(client.read_key(options.key)))
    except BenchError as error:
        log_event("m1b_refused", code=error.code)
        return 2
    except OSError as error:  # a missing file, for example: its path stays out of the log
        log_event("m1b_refused", code=type(error).__name__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
