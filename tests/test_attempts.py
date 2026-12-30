"""The record keeps every assigned attempt in the denominator."""

import json
import re
import tomllib
from pathlib import Path
from typing import Any

import pytest

from cvntradeag.attempts import (
    Attempt,
    BenchError,
    add_correction,
    create_batch,
    end_attempt,
    read_batch,
    read_corrections,
    start_attempt,
)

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


def assert_never_committed(folder: Path) -> None:
    """CI refuses to commit any file of a record: the names here and the policy's patterns agree."""
    policy = tomllib.loads((ROOT / ".github/guardrails/policy.toml").read_text(encoding="utf-8"))
    patterns = policy["hygiene"]["private_file_patterns"]
    assert all(any(re.search(p, path.name) for p in patterns) for path in folder.iterdir())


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
    assert_never_committed(tmp_path)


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


def test_corrections_are_linked_and_replace_nothing(tmp_path: Path) -> None:
    attempt = ATTEMPTS[0]
    create_batch(tmp_path, ATTEMPTS[:1], {})
    start_attempt(tmp_path, attempt, "t")
    end_attempt(tmp_path, attempt, RECORD | {"output": "first"})
    first = (tmp_path / f"{attempt.id}.end.json").read_bytes()
    add_correction(tmp_path, attempt, "second", "why", "t1")
    add_correction(tmp_path, attempt, "third", "why again", "t2")
    corrections = read_corrections(tmp_path, attempt)
    assert [(c["answer"], c["reason"], c["corrected_at"]) for c in corrections] == [
        ("second", "why", "t1"),
        ("third", "why again", "t2"),
    ]
    assert (tmp_path / f"{attempt.id}.end.json").read_bytes() == first
    for answer, reason, code in (("third", "why", "without_change"), ("fourth", " ", "without_reason")):
        with pytest.raises(BenchError, match=code):
            add_correction(tmp_path, attempt, answer, reason, "t3")
    assert_never_committed(tmp_path)


@pytest.mark.parametrize("changed", ["end", "correction-1"])
def test_a_changed_version_is_detected(tmp_path: Path, changed: str) -> None:
    attempt = ATTEMPTS[0]
    end_attempt(tmp_path, attempt, RECORD | {"output": "first"})
    add_correction(tmp_path, attempt, "second", "why", "t1")
    add_correction(tmp_path, attempt, "third", "why", "t2")
    path = tmp_path / f"{attempt.id}.{changed}.json"
    path.write_text(path.read_text(encoding="utf-8") + " ", encoding="utf-8")
    with pytest.raises(BenchError, match="correction_chain_broken"):
        read_corrections(tmp_path, attempt)


@pytest.mark.parametrize("content", [None, "{", "[]", "{}"])
def test_a_missing_or_unreadable_correction_breaks_the_chain(tmp_path: Path, content: str | None) -> None:
    attempt = ATTEMPTS[0]
    end_attempt(tmp_path, attempt, RECORD | {"output": "first"})
    add_correction(tmp_path, attempt, "second", "why", "t1")
    add_correction(tmp_path, attempt, "third", "why", "t2")
    path = tmp_path / f"{attempt.id}.correction-1.json"
    path.unlink()
    if content is not None:
        path.write_text(content, encoding="utf-8")
    files = set(tmp_path.iterdir())
    with pytest.raises(BenchError, match="correction_chain_broken"):
        add_correction(tmp_path, attempt, "fourth", "why", "t3")
    assert set(tmp_path.iterdir()) == files


def test_a_correction_without_its_answer_breaks_the_chain(tmp_path: Path) -> None:
    attempt = ATTEMPTS[0]
    end_attempt(tmp_path, attempt, RECORD | {"output": "first"})
    add_correction(tmp_path, attempt, "second", "why", "t1")
    path = tmp_path / f"{attempt.id}.correction-1.json"
    correction = json.loads(path.read_text(encoding="utf-8"))
    del correction["answer"]
    path.write_text(json.dumps(correction), encoding="utf-8")
    with pytest.raises(BenchError, match="correction_chain_broken"):
        add_correction(tmp_path, attempt, "third", "why", "t2")
