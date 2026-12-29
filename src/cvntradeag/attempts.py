"""Private record of a batch: every assigned attempt, written before it runs (A0013 invariant 8).

`batch.json` lists the assignments before any launch. Each attempt then has a start file, written
before its container, and an end file. Files are created exclusively and flushed to disk: nothing
is replaced, resumed or relaunched.
"""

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
EXCHANGE = {"prompt": (str,), "max_output_tokens": (int,), "reply": (dict, type(None))}
REPLY = {"model": (str,), "text": (str,), "input_tokens": (int,), "output_tokens": (int,)}  # of a completed attempt


class BenchError(Exception):
    """A refusal before launch. The code is stable and quotes no input (A0008 invariant 3)."""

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


def _write_once(path: Path, content: Mapping[str, Any], code: str) -> None:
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


def create_batch(folder: Path, attempts: Sequence[Attempt], conditions: Mapping[str, Any]) -> None:
    assigned = [[a.case, a.method, a.repetition] for a in attempts]
    _write_once(folder / "batch.json", {**conditions, "attempts": assigned}, "batch_exists")


def start_attempt(folder: Path, attempt: Attempt, started_at: str) -> None:
    _write_once(
        folder / f"{attempt.id}.start.json", {"attempt": attempt.id, "started_at": started_at}, "attempt_exists"
    )


def end_attempt(folder: Path, attempt: Attempt, record: Mapping[str, Any]) -> None:
    _write_once(folder / f"{attempt.id}.end.json", {"attempt": attempt.id, **record}, "attempt_exists")


def _has_shape(data: Any, shape: Mapping[str, tuple[type, ...]]) -> bool:
    return type(data) is dict and data.keys() == shape.keys() and all(type(data[k]) in shape[k] for k in shape)


def _is_booked(exchange: Mapping[str, Any]) -> bool:
    """The bench accepts this reply for this reservation; otherwise it would have ended the attempt."""
    reply, reserved = exchange["reply"], exchange["max_output_tokens"]
    return (
        _has_shape(reply, REPLY)
        and reserved > 0
        and reply["input_tokens"] >= 0
        and 0 <= reply["output_tokens"] <= reserved
    )


def _is_whole(attempt: Attempt, start: Any, end: Any) -> bool:
    """Both files are those of this attempt, and hold all that judging it needs."""
    if not (_has_shape(start, START) and _has_shape(end, END) and start["attempt"] == end["attempt"] == attempt.id):
        return False
    exchanges = end["exchanges"]
    if len(exchanges) != end["calls"] or not all(_has_shape(exchange, EXCHANGE) for exchange in exchanges):
        return False
    if end["outcome"] == COMPLETED:
        if not all(_is_booked(exchange) for exchange in exchanges):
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
