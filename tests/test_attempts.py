"""The record keeps every assigned attempt in the denominator."""

import json
import re
import tomllib
from pathlib import Path
from typing import Any

import pytest

from cvntradeag.attempts import Attempt, BenchError, create_batch, end_attempt, read_batch, start_attempt

ROOT = Path(__file__).resolve().parents[1]
ATTEMPTS = [Attempt("case-1", "script", n) for n in range(1, 6)]
REPLY = {"model": "m", "text": "r", "input_tokens": 4, "output_tokens": 2}
EXCHANGE = {"prompt": "p", "max_output_tokens": 2, "reply": REPLY}
RECORD: dict[str, Any] = {
    "outcome": "completed",
    "seconds": 0.5,
    "calls": 1,
    "input_tokens": 4,
    "output_tokens": 2,
    "cost": "0.024",
    "refusals": [],
    "exchanges": [EXCHANGE],
    "output": None,
}


def outcomes(folder: Path) -> list[str]:
    return [row.outcome for row in read_batch(folder)]


def test_every_assigned_attempt_has_a_row(tmp_path: Path) -> None:
    create_batch(tmp_path, ATTEMPTS, {"commit": "c"})
    for attempt in ATTEMPTS[:3]:
        start_attempt(tmp_path, attempt, "t")
    end_attempt(tmp_path, ATTEMPTS[0], RECORD | {"cost": None})
    end_attempt(tmp_path, ATTEMPTS[1], RECORD)
    truncated = tmp_path / f"{ATTEMPTS[1].id}.end.json"
    truncated.write_text(truncated.read_text(encoding="utf-8")[:-5], encoding="utf-8")
    end_attempt(tmp_path, ATTEMPTS[4], RECORD)  # its start file is missing
    assert outcomes(tmp_path) == ["completed", "trace_lost", "interrupted", "not_started", "trace_lost"]
    record = read_batch(tmp_path)[0].record
    assert record is not None and record["cost"] is None  # unknown, and said to be
    # CI refuses to commit any file of a record: the names here and the policy's patterns agree.
    policy = tomllib.loads((ROOT / ".github/guardrails/policy.toml").read_text(encoding="utf-8"))
    patterns = policy["hygiene"]["private_file_patterns"]
    assert all(any(re.search(p, path.name) for p in patterns) for path in tmp_path.iterdir())


def test_an_unreadable_trace_stays_in_the_denominator(tmp_path: Path) -> None:
    create_batch(tmp_path, ATTEMPTS[:2], {})
    start_attempt(tmp_path, ATTEMPTS[0], "t")
    (tmp_path / f"{ATTEMPTS[0].id}.end.json").mkdir()  # reading it raises OSError
    assert outcomes(tmp_path) == ["trace_lost", "not_started"]


def exchanged(*exchanges: tuple[int, int, int]) -> dict[str, Any]:
    """The fields of a record for these reservations, input tokens and output tokens. Its totals are right."""
    return {
        "calls": len(exchanges),
        "input_tokens": sum(tokens for _, tokens, _ in exchanges),
        "output_tokens": sum(tokens for _, _, tokens in exchanges),
        "exchanges": [
            {"prompt": "p", "max_output_tokens": reserved, "reply": REPLY | {"input_tokens": i, "output_tokens": o}}
            for reserved, i, o in exchanges
        ],
    }


@pytest.mark.parametrize(
    ("outcome", "exchanges"),
    [("completed", [(2, 4, 2), (1, 0, 0)]), ("usage_over_reservation", [(1, 4, 2)])],
)
def test_a_whole_trace_keeps_its_outcome(tmp_path: Path, outcome: str, exchanges: list[tuple[int, int, int]]) -> None:
    create_batch(tmp_path, ATTEMPTS[:1], {})
    start_attempt(tmp_path, ATTEMPTS[0], "t")
    end_attempt(tmp_path, ATTEMPTS[0], RECORD | {"outcome": outcome} | exchanged(*exchanges))
    assert outcomes(tmp_path) == [outcome]


OTHER = ATTEMPTS[1].id
START = {"attempt": ATTEMPTS[0].id, "started_at": "t"}
END = {"attempt": ATTEMPTS[0].id, **RECORD}


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ({}, END),
        ([], END),
        (START | {"attempt": OTHER}, END),
        (START, END | {"attempt": OTHER}),
        (START, {"outcome": "completed"}),
        *((START, {k: v for k, v in END.items() if k != missing}) for missing in END),
        (START, END | {"calls": "1"}),
        (START, END | {"seconds": float("nan")}),
        (START, END | {"input_tokens": -1}),
        (START, END | {"cost": 0}),
        (START, END | {"cost": "unknown"}),
        (START, END | {"cost": "NaN"}),
        (START, END | {"exchanges": []}),
        (START, END | {"exchanges": [{}]}),
        *(
            (START, END | {"exchanges": [EXCHANGE | {"reply": lost}]})
            for lost in (None, {}, REPLY | {"input_tokens": None})
        ),
        *((START, END | {total: 1}) for total in ("input_tokens", "output_tokens")),  # not the sum of the replies
        # Sums that agree, over an exchange that the bench would have refused.
        (START, END | exchanged((1, 4, 2))),
        (START, END | exchanged((0, 4, 1))),
        (START, END | exchanged((0, 4, 0))),
        (START, END | exchanged((2, -1, 1), (2, 3, 1))),
        (START, END | exchanged((2, 4, -1), (2, 4, 2))),
    ],
)
def test_a_decodable_trace_without_its_evidence_is_lost(tmp_path: Path, start: object, end: object) -> None:
    create_batch(tmp_path, ATTEMPTS[:2], {})
    for part, content in (("start", start), ("end", end)):
        (tmp_path / f"{ATTEMPTS[0].id}.{part}.json").write_text(json.dumps(content), encoding="utf-8")
    rows = read_batch(tmp_path)
    assert [(row.attempt, row.outcome) for row in rows] == [(ATTEMPTS[0], "trace_lost"), (ATTEMPTS[1], "not_started")]


def test_nothing_is_replaced(tmp_path: Path) -> None:
    create_batch(tmp_path, ATTEMPTS, {})
    start_attempt(tmp_path, ATTEMPTS[0], "t")
    end_attempt(tmp_path, ATTEMPTS[0], RECORD | {"outcome": "timeout"})
    with pytest.raises(BenchError, match="batch_exists"):
        create_batch(tmp_path, [], {})
    with pytest.raises(BenchError, match="attempt_exists"):
        start_attempt(tmp_path, ATTEMPTS[0], "t")
    with pytest.raises(BenchError, match="attempt_exists"):
        end_attempt(tmp_path, ATTEMPTS[0], RECORD)
    assert outcomes(tmp_path)[0] == "timeout"
