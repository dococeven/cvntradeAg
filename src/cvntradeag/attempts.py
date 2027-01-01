"""Private record of a batch: every assigned attempt, written before it runs (A0013 invariant 8).

`batch.json` lists the assignments before any launch. Each attempt then has a start file, written
before its container, and an end file. Files are created exclusively and flushed to disk: nothing
is replaced or relaunched. In M1b alone, attempts that never started may still start.
A human correction is a file of its own, which holds the hash of the version it corrects.
"""

import hashlib
import json
import math
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

COMPLETED = "completed"  # any other outcome is a failure
# The exact shape of the two files of an attempt. The cost is null when unknown: a missing key is another matter.
START = {"attempt": (str,), "started_at": (str,)}
END = {
    "attempt": (str,),
    "outcome": (str,),
    "seconds": (float,),
    "calls": (int,),
    "input_tokens": (int,),
    "output_tokens": (int,),
    "cost": (str, type(None)),
    "refusals": (list,),
    "exchanges": (list,),
    "output": (dict, list, str, int, float, bool, type(None)),
}
JUDGED = END | {"judgement": (dict,)}  # M1b: what the judge answered during the attempt, and its candidate
EXCHANGE = {"prompt": (str,), "max_output_tokens": (int,), "reply": (dict, type(None))}
REPLY = {"model": (str,), "text": (str,), "input_tokens": (int,), "output_tokens": (int,)}  # of a completed attempt
STOPPED = REPLY | {"stop": (str, type(None))}  # since M1b, with the reason of its end; the older records have none


class BenchError(Exception):
    """A refusal, or a command that stops. The code is stable and quotes no input (A0008 invariant 3)."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Attempt:
    case: str
    method: str
    repetition: int

    @property
    def id(self) -> str:
        return f"{self.case}.{self.method}.{self.repetition}"


@dataclass(frozen=True)
class Row:
    attempt: Attempt
    outcome: str
    record: Mapping[str, Any] | None


def write_once(path: Path, content: Mapping[str, Any], code: str) -> None:
    try:
        with path.open("x", encoding="utf-8") as handle:
            json.dump(content, handle, indent=1)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError:
        raise BenchError(code) from None
    folder = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(folder)  # the name of the file survives a crash too
    finally:
        os.close(folder)


def _assignment(attempts: Sequence[Attempt], conditions: Mapping[str, Any]) -> dict[str, Any]:
    return {**conditions, "attempts": [[a.case, a.method, a.repetition] for a in attempts]}


def create_batch(folder: Path, attempts: Sequence[Attempt], conditions: Mapping[str, Any]) -> None:
    write_once(folder / "batch.json", _assignment(attempts, conditions), "batch_exists")


def check_same_batch(folder: Path, attempts: Sequence[Attempt], conditions: Mapping[str, Any]) -> None:
    """M1b: a stopped batch goes on only as it was assigned, from the same commit."""
    if json.loads((folder / "batch.json").read_text(encoding="utf-8")) != _assignment(attempts, conditions):
        raise BenchError("batch_changed")


def start_attempt(folder: Path, attempt: Attempt, started_at: str) -> None:
    write_once(folder / f"{attempt.id}.start.json", {"attempt": attempt.id, "started_at": started_at}, "attempt_exists")


def end_attempt(folder: Path, attempt: Attempt, record: Mapping[str, Any]) -> None:
    write_once(folder / f"{attempt.id}.end.json", {"attempt": attempt.id, **record}, "attempt_exists")


def _has_shape(data: Any, shape: Mapping[str, tuple[type, ...]]) -> bool:
    return type(data) is dict and data.keys() == shape.keys() and all(type(data[k]) in shape[k] for k in shape)


def is_booked(exchange: Mapping[str, Any]) -> bool:
    """The bench accepts this reply for this reservation; otherwise it would have ended the attempt."""
    reply, reserved = exchange["reply"], exchange["max_output_tokens"]
    return (
        (_has_shape(reply, REPLY) or _has_shape(reply, STOPPED))
        and reserved > 0
        and reply["input_tokens"] >= 0
        and 0 <= reply["output_tokens"] <= reserved
    )


def _is_whole(attempt: Attempt, start: Any, end: Any) -> bool:
    """Both files are those of this attempt, and hold all that judging it needs."""
    if not (_has_shape(start, START) and (_has_shape(end, END) or _has_shape(end, JUDGED))):
        return False
    if not start["attempt"] == end["attempt"] == attempt.id:
        return False
    exchanges = end["exchanges"]
    if len(exchanges) != end["calls"] or not all(_has_shape(exchange, EXCHANGE) for exchange in exchanges):
        return False
    if end["outcome"] == COMPLETED:
        if not all(is_booked(exchange) for exchange in exchanges):
            return False
        replies = [exchange["reply"] for exchange in exchanges]
        if any(end[total] != sum(reply[total] for reply in replies) for total in ("input_tokens", "output_tokens")):
            return False
    numbers = [end["seconds"], end["input_tokens"], end["output_tokens"]]
    if end["cost"] is not None:
        numbers.append(Decimal(end["cost"]))
    return all(0 <= number < math.inf for number in numbers)


def _read(folder: Path, attempt: Attempt) -> Row:
    start, end = (folder / f"{attempt.id}.{part}.json" for part in ("start", "end"))
    if not start.exists():
        return Row(attempt, "trace_lost" if end.exists() else "not_started", None)
    if not end.exists():
        return Row(attempt, "interrupted", None)
    try:
        started, record = (json.loads(path.read_text(encoding="utf-8")) for path in (start, end))
        whole = _is_whole(attempt, started, record)
    except OSError, ValueError, ArithmeticError:  # the last one: a cost that is not a number
        whole = False
    return Row(attempt, record["outcome"], record) if whole else Row(attempt, "trace_lost", None)


def read_batch(folder: Path) -> list[Row]:
    """One row per assigned attempt, whatever happened to it."""
    batch = json.loads((folder / "batch.json").read_text(encoding="utf-8"))
    return [_read(folder, Attempt(*assigned)) for assigned in batch["attempts"]]


def _version(folder: Path, attempt: Attempt, number: int) -> Path:
    """Version 0 is the record of the automatic attempt, which holds the first output."""
    return folder / (f"{attempt.id}.correction-{number}.json" if number else f"{attempt.id}.end.json")


def read_corrections(folder: Path, attempt: Attempt) -> list[dict[str, Any]]:
    """In order. Refuses a chain with a missing or unreadable version, or one that the next does not name."""
    corrections: list[dict[str, Any]] = []
    while (path := _version(folder, attempt, len(corrections) + 1)).exists():
        corrected = _version(folder, attempt, len(corrections)).read_bytes()
        try:
            correction = json.loads(path.read_text(encoding="utf-8"))
            linked = "answer" in correction and correction["corrects"] == hashlib.sha256(corrected).hexdigest()
        except ValueError, KeyError, TypeError:
            linked = False
        if not linked:
            raise BenchError("correction_chain_broken")
        corrections.append(correction)
    if len(list(folder.glob(f"{attempt.id}.correction-*.json"))) != len(corrections):
        raise BenchError("correction_chain_broken")
    return corrections


def add_correction(folder: Path, attempt: Attempt, answer: Any, reason: str, corrected_at: str) -> None:
    """The caller has checked the first output and `answer`."""
    corrections = read_corrections(folder, attempt)
    corrected = _version(folder, attempt, len(corrections)).read_bytes()
    latest = corrections[-1]["answer"] if corrections else json.loads(corrected)["output"]
    if not reason.strip():
        raise BenchError("correction_without_reason")
    if answer == latest:
        raise BenchError("correction_without_change")
    content = {
        "attempt": attempt.id,
        "corrects": hashlib.sha256(corrected).hexdigest(),
        "reason": reason,
        "corrected_at": corrected_at,
        "answer": answer,
    }
    write_once(_version(folder, attempt, len(corrections) + 1), content, "correction_exists")
