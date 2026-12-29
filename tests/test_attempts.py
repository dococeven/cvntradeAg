"""The record keeps every assigned attempt in the denominator."""

import re
import tomllib
from pathlib import Path

import pytest

from cvntradeag.attempts import Attempt, BenchError, create_batch, end_attempt, read_batch, start_attempt

ROOT = Path(__file__).resolve().parents[1]
ATTEMPTS = [Attempt("case-1", "script", n) for n in range(1, 6)]


def outcomes(folder: Path) -> list[str]:
    return [row.outcome for row in read_batch(folder)]


def test_every_assigned_attempt_has_a_row(tmp_path: Path) -> None:
    create_batch(tmp_path, ATTEMPTS, {"commit": "c"})
    for attempt in ATTEMPTS[:3]:
        start_attempt(tmp_path, attempt, "t")
    end_attempt(tmp_path, ATTEMPTS[0], {"outcome": "completed", "cost": None})
    end_attempt(tmp_path, ATTEMPTS[1], {"outcome": "completed"})
    truncated = tmp_path / f"{ATTEMPTS[1].id}.end.json"
    truncated.write_text(truncated.read_text(encoding="utf-8")[:-5], encoding="utf-8")
    end_attempt(tmp_path, ATTEMPTS[4], {"outcome": "completed"})  # its start file is missing
    assert outcomes(tmp_path) == ["completed", "trace_lost", "interrupted", "not_started", "trace_lost"]
    record = read_batch(tmp_path)[0].record
    assert record is not None and record["cost"] is None
    # CI refuses to commit any file of a record: the names here and the policy's patterns agree.
    policy = tomllib.loads((ROOT / ".github/guardrails/policy.toml").read_text(encoding="utf-8"))
    patterns = policy["hygiene"]["private_file_patterns"]
    assert all(any(re.search(p, path.name) for p in patterns) for path in tmp_path.iterdir())


def test_an_unreadable_trace_stays_in_the_denominator(tmp_path: Path) -> None:
    create_batch(tmp_path, ATTEMPTS[:2], {})
    start_attempt(tmp_path, ATTEMPTS[0], "t")
    (tmp_path / f"{ATTEMPTS[0].id}.end.json").mkdir()  # reading it raises OSError
    assert outcomes(tmp_path) == ["trace_lost", "not_started"]


def test_nothing_is_replaced(tmp_path: Path) -> None:
    create_batch(tmp_path, ATTEMPTS, {})
    start_attempt(tmp_path, ATTEMPTS[0], "t")
    end_attempt(tmp_path, ATTEMPTS[0], {"outcome": "timeout"})
    with pytest.raises(BenchError, match="batch_exists"):
        create_batch(tmp_path, [], {})
    with pytest.raises(BenchError, match="attempt_exists"):
        start_attempt(tmp_path, ATTEMPTS[0], "t")
    with pytest.raises(BenchError, match="attempt_exists"):
        end_attempt(tmp_path, ATTEMPTS[0], {"outcome": "completed"})
    assert outcomes(tmp_path)[0] == "timeout"
