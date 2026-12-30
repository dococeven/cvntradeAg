"""Commands of M0: `measure` the overhead of a call, `run` the agent on a folder of cases, `correct` an answer.

One private folder, the root, holds every launch of the Story: `measurement-<n>`, `development-<n>` and
`final-1`. Its records are the only source of what was spent (plan of CVN-N018-EF-S01, §3.7).
"""

import argparse
import base64
import fcntl
import json
import os
import random
import string
import sys
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from cvntradeag import client
from cvntradeag.agent import main as agent
from cvntradeag.answers import is_right, is_valid, parse
from cvntradeag.attempts import COMPLETED, Attempt, BenchError, Row, add_correction, read_batch, write_once
from cvntradeag.bench import (
    OVER_RESERVATION,
    Client,
    Limits,
    Model,
    ModelError,
    ModelRequest,
    conforms,
    is_in_git,
    read_limits,
    run_batch,
)
from cvntradeag.log import log_event, show_logs

REPOSITORY = Path(__file__).resolve().parents[2]
EXAMPLES = REPOSITORY / "tests" / "examples"
AGENT = REPOSITORY / "src" / "cvntradeag" / "agent"
MODEL = "claude-opus-5-6"
PARAMETERS = {"output_config": {"effort": "medium"}, "inference_geo": "global"}
INPUT_PRICE, OUTPUT_PRICE = Decimal("0.000004"), Decimal("0.00002")  # USD per token, 2026-12-30
TOKENS_PER_BYTE = 2  # the worst text of the first measurement billed 1.25, overhead included
OVERHEAD_TOKENS: int | None = 19  # per call, on top of the prompt; measured on 2026-12-30
MARGIN_TOKENS = 10  # added to the measured overhead

BUDGET = Decimal(40)  # USD, for the whole Story
FINAL_RESERVE = Decimal("21.12")  # 8 examples x 3 repetitions, at the highest cost of an attempt
MEASUREMENT_COST = Decimal("0.20")  # highest cost of a measurement
FINAL_REPETITIONS = 3

# Hard on the bound. The first text gives the overhead; the eleventh refuted one token per byte.
TEXTS = (
    "a",
    "7305918264" * 20,
    "!?;:,.()[]{}<>/\\|@#$%^&*~`'\"" * 8,
    "." + " \t\n  \n\t " * 25,  # the provider refuses a text made of spaces only
    '{"a":[{"b":null},{"c":-1.5e-7}],"d":{"e":[[],{}]}}' * 4,
    "éàüñçøßœÅłžğ" * 15,
    "Гипотеза должна быть опровергаемой. " * 5,
    "仮説は反証可能でなければならない。" * 6,
    "يجب أن تكون الفرضية قابلة للدحض. " * 5,
    "🧪📉🦑🇫🇷👩‍🔬🧿" * 8,
    "xQ9vZ!k2_Jw~7pLr$Tb0Yh^Ne5&Gm" * 7,
)


def new_texts() -> list[str]:
    """Six texts that did not serve to choose TOKENS_PER_BYTE. The seed was committed before they were sent."""
    draw = random.Random(20261230)
    printable = string.ascii_letters + string.digits + string.punctuation
    rare = [chr(point) for first in (0x12000, 0x10330, 0x1680) for point in range(first, first + 26)]
    marks = [chr(point) for point in range(0x300, 0x370)]
    return [
        "".join(draw.choices(printable, k=200)),
        "".join(draw.choices(string.ascii_uppercase, k=200)),
        "".join(draw.choices(string.ascii_letters + string.digits, k=200)),
        base64.b64encode(draw.randbytes(150)).decode(),
        "".join(draw.choices(rare, k=60)),
        "".join(letter + "".join(draw.choices(marks, k=5)) for letter in "hypothesisrefuted"),
    ]


def limits() -> Limits:
    if OVERHEAD_TOKENS is None:
        raise BenchError("overhead_not_measured")
    return Limits(
        seconds=600,
        calls=agent.CALLS,
        input_tokens=60_000,
        output_tokens=agent.CALLS * agent.OUTPUT_TOKENS,
        tokens_per_byte=TOKENS_PER_BYTE,
        overhead_tokens=OVERHEAD_TOKENS,
        input_price=INPUT_PRICE,
        output_price=OUTPUT_PRICE,
    )


# --- Budget ---


@contextmanager
def locked(root: Path) -> Iterator[None]:
    """One launch at a time: two of them would each count without the other."""
    if not root.is_dir() or is_in_git(root.resolve()):
        raise BenchError("private_dir_not_separate")
    handle = os.open(root, os.O_RDONLY)
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    except BlockingIOError:
        raise BenchError("launch_in_progress") from None
    finally:
        os.close(handle)


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


@dataclass
class Spent:
    known: Decimal = Decimal(0)
    imputed: Decimal = Decimal(0)  # started, cost unknown: counted at its maximum


def _measurement_spent(folder: Path) -> Spent:
    end = folder / "measurement.end.json"
    if end.exists():
        return Spent(known=Decimal(_read(end)["cost"]))
    return Spent(imputed=MEASUREMENT_COST)


def _batch_spent(folder: Path) -> Spent:
    highest = read_limits(_read(folder / "batch.json")).highest_cost
    spent = Spent()
    for row in read_batch(folder):
        if row.record is not None and row.record["cost"] is not None:
            spent.known += Decimal(row.record["cost"])
        elif row.outcome != "not_started":
            spent.imputed += highest
    return spent


def read_spent(root: Path) -> Spent:
    """From the records of every launch. A folder that cannot be read refuses the next one."""
    total = Spent()
    for folder in root.iterdir():
        if not folder.is_dir() or not any(folder.iterdir()):
            continue  # an empty folder: stopped before anything was launched
        if (folder / "measurement.start.json").exists():
            spent = _measurement_spent(folder)
        elif (folder / "batch.json").exists():
            spent = _batch_spent(folder)
        else:
            raise BenchError("record_unreadable")
        total.known += spent.known
        total.imputed += spent.imputed
    return total


def check_budget(root: Path, highest: Decimal, final: bool) -> None:
    """The final run consumes its reserve; any other launch leaves it whole."""
    if any(row.outcome == OVER_RESERVATION for path in root.glob("*/batch.json") for row in read_batch(path.parent)):
        raise BenchError("reservation_exceeded")  # the ceilings do not hold: back to the plan
    spent, reserve = read_spent(root), Decimal(0) if final else FINAL_RESERVE
    log_event("budget_read", known=str(spent.known), imputed=str(spent.imputed), next=str(highest), kept=str(reserve))
    if spent.known + spent.imputed + highest + reserve > BUDGET:
        raise BenchError("budget_exceeded")


def _new_folder(root: Path, kind: str) -> Path:
    number = 1
    while (root / f"{kind}-{number}").exists():
        number += 1
    folder = root / f"{kind}-{number}"
    folder.mkdir()
    return folder


# --- Measurement ---


def measure(root: Path, cases: Path, call: Client) -> int:
    """The overhead to commit. Ends as `bound_broken` if one text costs more than its reservation."""
    briefs = [path.read_text(encoding="utf-8") for path in _briefs(cases).values()]
    longest = max((agent.compose("Verification", brief, ("Answer", brief)) for brief in briefs), key=len)
    with locked(root):
        check_budget(root, MEASUREMENT_COST, final=False)
        folder = _new_folder(root, "measurement")
        write_once(folder / "measurement.start.json", {"started_at": _now()}, "measurement_exists")
        counts: list[tuple[int, int]] = []  # bytes sent, tokens billed
        cost = Decimal(0)
        for number, text in enumerate((*TEXTS, longest, *new_texts()), 1):
            try:
                reply = call(ModelRequest(MODEL, PARAMETERS, text, max_output_tokens=16, timeout=60))
            except ModelError:
                raise BenchError("measurement_failed") from None
            if reply.input_tokens is None or reply.output_tokens is None or reply.model != MODEL:
                raise BenchError("measurement_failed")
            counts.append((len(text.encode()), reply.input_tokens))
            log_event("text_measured", text=number, bytes=counts[-1][0], input_tokens=reply.input_tokens)
            cost += reply.input_tokens * INPUT_PRICE + reply.output_tokens * OUTPUT_PRICE
        record = {"model": MODEL, "counts": counts, "cost": str(cost), "ended_at": _now()}
        write_once(folder / "measurement.end.json", record, "measurement_exists")
    overhead = counts[0][1] + MARGIN_TOKENS
    if any(tokens > size * TOKENS_PER_BYTE + overhead for size, tokens in counts):
        raise BenchError("bound_broken")
    log_event("overhead_measured", overhead=overhead, cost=str(cost))
    return overhead


# --- Run and score ---


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _briefs(cases: Path) -> dict[str, Path]:
    return {path.stem: path for path in sorted(cases.glob("*.json")) if path.name != "answers.json"}


def _ids(batch: Mapping[str, Any], case: str) -> set[str]:
    return {statement["id"] for statement in json.loads(batch["briefs"][case])["brief"]}


@dataclass(frozen=True)
class Grade:
    attempt: Attempt
    status: str
    valid: bool
    right: bool


def grade_row(batch: Mapping[str, Any], row: Row, key: Mapping[str, Any]) -> Grade:
    """Status, then conformity, then answer: a failed attempt has none, whatever it wrote before."""
    if row.outcome != COMPLETED or row.record is None:
        return Grade(row.attempt, row.outcome, valid=False, right=False)
    if not conforms(batch, row):
        return Grade(row.attempt, "trace_not_conforming", valid=False, right=False)
    answer = parse(row.record["output"])
    valid = is_valid(answer, _ids(batch, row.attempt.case))
    return Grade(row.attempt, COMPLETED, valid, valid and is_right(answer, key[row.attempt.case]))


def grade(folder: Path, key: Mapping[str, Any]) -> list[Grade]:
    """One grade per assigned attempt."""
    batch = _read(folder / "batch.json")
    return [grade_row(batch, row, key) for row in read_batch(folder)]


def run(root: Path, cases: Path, call: Client, final: bool) -> list[Grade]:
    ceilings, briefs, key = (
        limits(),
        _briefs(cases),
        parse((cases / "answers.json").read_text(encoding="utf-8"))["cases"],
    )
    if not briefs or briefs.keys() != key.keys():
        raise BenchError("answers_incomplete")
    repetitions = FINAL_REPETITIONS if final else 1
    with locked(root):
        if (root / "final-1").exists():
            raise BenchError("final_run_exists")
        check_budget(root, ceilings.highest_cost * len(briefs) * repetitions, final)
        folder = _new_folder(root, "final" if final else "development")
        try:
            run_batch(
                REPOSITORY, {"agent": AGENT}, briefs, repetitions, Model(MODEL, PARAMETERS, call), ceilings, folder
            )
        finally:
            if not any(folder.iterdir()):
                folder.rmdir()  # refused before the batch was written: a final run is still possible
    grades = grade(folder, key)
    for one in grades:
        log_event("attempt_graded", attempt=one.attempt.id, status=one.status, valid=one.valid, right=one.right)
    spent = _batch_spent(folder)
    log_event(
        "batch_graded",
        batch=folder.name,
        assigned=len(grades),
        completed=sum(one.status == COMPLETED for one in grades),
        valid=sum(one.valid for one in grades),
        right=sum(one.right for one in grades),
        cost_known=str(spent.known),
        cost_imputed=str(spent.imputed),
    )
    return grades


# --- Corrections ---


def correct(folder: Path, attempt_id: str, answer: Path, reason: str) -> None:
    """Adds the next version of an answer. The score reads the first output only."""
    batch = _read(folder / "batch.json")
    rows = {row.attempt.id: row for row in read_batch(folder)}
    if attempt_id not in rows:
        raise BenchError("attempt_unknown")
    row, ids = rows[attempt_id], _ids(batch, rows[attempt_id].attempt.case)
    if row.record is None or row.outcome != COMPLETED or not is_valid(parse(row.record["output"]), ids):
        raise BenchError("first_output_invalid")
    corrected = answer.read_text(encoding="utf-8")
    if not is_valid(parse(corrected), ids):
        raise BenchError("correction_invalid")
    add_correction(folder, row.attempt, corrected, reason, _now())
    log_event("answer_corrected", attempt=attempt_id)


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="m0", description="Commands of M0")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("measure", "measure the overhead of a call"), ("run", "run the agent on the examples")):
        command = commands.add_parser(name, help=text)
        command.add_argument("--root", type=Path, required=True, help="private folder of every launch")
        command.add_argument("--key", type=Path, required=True, help="private file that holds the key")
    commands.choices["run"].add_argument("--final", action="store_true", help="the one final run")
    command = commands.add_parser("correct", help="add a human correction to an answer")
    command.add_argument("--batch", type=Path, required=True, help="private folder of the batch")
    command.add_argument("--attempt", required=True)
    command.add_argument("--answer", type=Path, required=True, help="JSON file: the complete corrected answer")
    command.add_argument("--reason", required=True)
    options = parser.parse_args(arguments)
    show_logs()
    try:
        if options.command == "correct":
            correct(options.batch, options.attempt, options.answer, options.reason)
        else:
            call = client.connect(client.read_key(options.key))
            if options.command == "measure":
                measure(options.root, EXAMPLES, call)
            else:
                run(options.root, EXAMPLES, call, options.final)
    except BenchError as error:
        log_event("m0_refused", code=error.code)
        return 2
    except OSError as error:  # a missing file, for example: its path stays out of the log
        log_event("m0_refused", code=type(error).__name__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
