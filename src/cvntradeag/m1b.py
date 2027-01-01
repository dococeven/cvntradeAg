"""Commands of M1b: `trial` of the difficulty, `run` of the comparison, `score` of their records without any call.

Only the owner launches the first two: they call the real model and cost money. Two envelopes, one folder each under
`ROOT`; their records are the only source of what was spent (plan of CVN-N018-EG-S08, §3.6 to §3.8).
"""

import argparse
import hashlib
import json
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
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

from cvntradeag import client, contribution, m0, references, worlds
from cvntradeag.attempts import Attempt, BenchError, Row, read_batch
from cvntradeag.bench import Client, Limits, Model, run_attempts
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
# What may not change between the accepted trial and the run, with the limits and the model.
FROZEN = ("worlds.py", "admission.py", "verdict.py", "charter.py", "research/main.py", "research/instructions.md")


def limits() -> Limits:
    return Limits(
        seconds=600,
        calls=research.CALLS,
        input_tokens=60_000,
        output_tokens=research.OUTPUT_TOKENS,
        tokens_per_byte=m0.TOKENS_PER_BYTE,
        overhead_tokens=m0.OVERHEAD_TOKENS,
        input_price=m0.INPUT_PRICE,
        output_price=m0.OUTPUT_PRICE,
    )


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


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_folder(folder: Path) -> tuple[dict[str, worlds.World], dict[str, Any], list[Row]]:
    """A batch and its worlds, drawn again. Refused if they are not those that the methods received."""
    kind, batch = folder.name.partition("-")[0], _read_json(folder / "batch.json")
    drawn = make_worlds(kind, batch["commit"])
    assigned = [[one.case, one.method, one.repetition] for one in assign(kind, list(drawn))]
    if batch["briefs"] != {name: world.brief() for name, world in drawn.items()} or batch["attempts"] != assigned:
        raise BenchError("batch_changed")
    return drawn, batch, read_batch(folder)


def read_results(folder: Path) -> list[Result]:
    drawn, batch, rows = read_folder(folder)
    return [read_attempt(batch, row, drawn[row.attempt.case]) for row in rows]


def _read_spent(envelope: Path) -> Decimal:
    spent = m0.read_spent(envelope)
    return spent.known + spent.imputed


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
    states: dict[str, State] = {}

    def may_start() -> bool:
        if is_stopped():
            raise BenchError("stop_requested")
        batch = _read_json(folder / "batch.json")
        for row in read_batch(folder):
            if row.outcome != "not_started" and row.attempt.id not in states:
                states[row.attempt.id] = read_state(batch, row, drawn[row.attempt.case])
        check_evidence(list(states.values()), kind)
        return _read_spent(envelope) + highest <= BUDGETS[kind]

    if not (folder / "batch.json").exists():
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


def _find_trials() -> list[Path]:
    """Those that were assigned."""
    folders = (ROOT / "trial" / name for name in ("trial-1", "trial-2"))
    return [folder for folder in folders if (folder / "batch.json").exists()]


def _is_open(folder: Path) -> bool:
    return any(row.outcome == "not_started" for row in read_batch(folder))


def _choose_trial(envelope: Path) -> Path:
    """The trial to launch or to go on with, or the reason why there is none."""
    done = _find_trials()
    if not done:
        return envelope / "trial-1"
    last = done[-1]
    drawn, batch, rows = read_folder(last)
    states = [read_state(batch, row, drawn[row.attempt.case]) for row in rows if row.outcome != "not_started"]
    if batch["commit"] == _git("rev-parse", "HEAD") and _is_open(last) and State.NO_EVIDENCE not in states:
        return last
    reading = contribution.read_trial(read_results(last))
    if reading in ("too_easy", "too_hard"):
        raise BenchError(f"trial_{reading}")
    if reading == "accepted" and batch["frozen"] == frozen_hash():
        raise BenchError("trial_accepted")
    if len(done) == 2:
        raise BenchError("trials_exhausted")
    spent = _read_spent(envelope)
    if spent + max(TRIAL_COST, spent) > BUDGETS["trial"]:
        raise BenchError("budget_exceeded")
    return envelope / "trial-2"


def trial(call: Client) -> None:
    with _open_envelope("trial") as envelope:
        folder = _choose_trial(envelope)
        launch("trial", folder, call)
    score(folder)


def check_launch() -> None:
    """The run needs an accepted trial of the same worlds, prompts and limits, and a projection within its budget."""
    trials = _find_trials()
    results = read_results(trials[-1]) if trials else []
    if not trials or contribution.read_trial(results) != "accepted":
        raise BenchError("trial_not_accepted")
    if _read_json(trials[-1] / "batch.json")["frozen"] != frozen_hash():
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
        elif not _is_open(folder):
            raise BenchError("run_exists")
        launch("run", folder, call)
    score(folder)


# --- What is published ---


def _usd(amount: Decimal | Fraction) -> str:
    """Rounded up: never below the amount that was compared."""
    return f"{math.ceil(Fraction(amount) * 10_000) / 10_000:.4f}"


def score(folder: Path) -> None:
    """From the records alone, without any call."""
    results = read_results(folder)
    for method in METHODS:
        mine = [one for one in results if one.method == method]
        log_event(
            "costs_computed",
            method=method,
            attempts=len(mine),
            billed=_usd(sum((one.billed for one in mine), Decimal(0))),
            counted=_usd(sum((one.counted for one in mine), Decimal(0))),
            unknown_bills=sum(one.state == State.UNKNOWN_BILL for one in mine),
        )
    if folder.name.startswith("trial-"):
        _score_trial(results)
    else:
        _score_run(folder, results)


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


def _score_run(folder: Path, results: Sequence[Result]) -> None:
    drawn, _, rows = read_folder(folder)
    _describe(drawn, rows)
    for method in METHODS:
        for kind in worlds.KINDS:
            counted = Counter(one.outcome for one in results if (one.method, one.kind) == (method, kind))
            log_event("outcomes_counted", method=method, kind=kind, **{str(name): counted[name] for name in Outcome})
        false = sum(one.method == method and one.outcome == Outcome.FALSE_PROMOTION for one in results)
        limit = contribution.upper_limit(false, len(drawn))
        log_event("false_promotions_counted", method=method, count=false, upper_limit_percent=f"{100 * limit:.1f}")
    for feedback in (False, True):
        found = sum(references.finds(world, feedback) for world in drawn.values())
        log_event("script_counted", feedback=int(feedback), found=found)
    differences = [contribution.compare(results, *pair) for pair in contribution.COMPARISONS]
    for one in differences:
        _log_difference(one, results)
    log_event("run_read", reading=contribution.read_run(results, differences))


def _describe(drawn: dict[str, worlds.World], rows: Sequence[Row]) -> None:
    """Counts by method and kind of world: what was asked, judged and used."""
    counts: dict[tuple[str, str], Counter[str]] = {}
    for row in rows:
        mine = counts.setdefault((row.attempt.method, drawn[row.attempt.case].kind), Counter())
        if row.record is None or "judgement" not in row.record:
            continue
        lists = [research.read_list(one["reply"]["text"]) for one in row.record["exchanges"] if one["reply"]]
        proposed = [tuple(one[name] for name in research.CHOICES) for proposals in lists for one in proposals]
        mine.update({name: row.record[name] for name in ("calls", "input_tokens", "output_tokens")})
        mine["seconds"] += round(row.record["seconds"])
        mine["invalid_answers"] += sum(not one for one in lists)
        mine["duplicates"] += len(proposed) - len(set(proposed))
        for request in row.record["judgement"]["requests"]:
            if request["refused"] != "limit_exceeded":
                mine["infeasible"] += sum(one["why"] != [worlds.ALREADY_TRIED] for one in request["refused"])
                mine.update(one["verdict"].lower() for one in request["tried"])
    names = ("calls", "input_tokens", "output_tokens", "seconds", "invalid_answers", "duplicates", "infeasible")
    for (method, kind), mine in counts.items():
        fields = {name: mine[name] for name in (*names, "kill", "inconclusive", "promote")}
        log_event("attempts_described", method=method, kind=kind, **fields)


def _log_difference(one: contribution.Difference, results: Sequence[Result]) -> None:
    def count_unknown(method: str) -> int:
        """Unknown bills in the worlds that count in a difference: what they could have changed."""
        mine = [result for result in results if result.method == method and result.kind in ("broad", "local")]
        return sum(result.state == State.UNKNOWN_BILL for result in mine)

    def add_costs(method: str) -> Decimal:
        return sum((result.cost for result in results if result.method == method), Decimal(0))

    added = add_costs(one.method) - add_costs(one.other)
    log_event(
        "methods_compared",
        method=one.method,
        other=one.other,
        worlds=one.worlds,
        points=f"{100 * one.worlds / one.total:.1f}",
        low=f"{100 * one.low / one.total:.1f}",
        high=f"{100 * one.high / one.total:.1f}",
        gain=int(one.is_gain),
        lowest_if_known=one.worlds - count_unknown(one.other),
        highest_if_known=one.worlds + count_unknown(one.method),
        added_cost=f"{added:.4f}",
        added_cost_per_effect=f"{added / one.worlds:.4f}" if one.worlds > 0 else "none",
    )


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="m1b", description="Commands of M1b")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("trial", "try the difficulty on visible worlds"), ("run", "compare the methods, once")):
        command = commands.add_parser(name, help=f"{text}; calls the real model and costs money")
        command.add_argument("--key", type=Path, required=True, help="private file that holds the key")
    command = commands.add_parser("score", help="read the records again, without any call")
    command.add_argument("name", choices=("trial-1", "trial-2", "run-1"))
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
