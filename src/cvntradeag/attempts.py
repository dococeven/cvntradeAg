"""Private record of a batch: every assigned attempt, written before it runs (A0013 invariant 8).

`batch.json` lists the assignments before any launch. Each attempt then has a start file, written
before its container, and an end file. Files are created exclusively and flushed to disk: nothing
is replaced, resumed or relaunched.
"""

import json
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

COMPLETED = "completed"  # any other outcome is a failure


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
    _write_once(folder / f"{attempt.id}.end.json", record, "attempt_exists")


def _read(folder: Path, attempt: Attempt) -> Row:
    start, end = (folder / f"{attempt.id}.{part}.json" for part in ("start", "end"))
    if not start.exists():
        return Row(attempt, "trace_lost" if end.exists() else "not_started", None)
    if not end.exists():
        return Row(attempt, "interrupted", None)
    try:
        json.loads(start.read_text(encoding="utf-8"))
        record = json.loads(end.read_text(encoding="utf-8"))
        return Row(attempt, record["outcome"], record)
    except OSError, ValueError, KeyError, TypeError:
        return Row(attempt, "trace_lost", None)


def read_batch(folder: Path) -> list[Row]:
    """One row per assigned attempt, whatever happened to it."""
    batch = json.loads((folder / "batch.json").read_text(encoding="utf-8"))
    return [_read(folder, Attempt(*assigned)) for assigned in batch["attempts"]]
