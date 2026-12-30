"""Score of a batch, budget of the Story, measurement and corrections."""

import logging
import shutil
from collections.abc import Callable
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import m0
from cvntradeag.attempts import (
    Attempt,
    BenchError,
    create_batch,
    end_attempt,
    read_batch,
    read_corrections,
    start_attempt,
)
from cvntradeag.bench import Client, ModelError, ModelReply, ModelRequest
from tests.conftest import KEY, Laboratory, as_text, perfect_answer

BRIEFS = {path.stem: path.read_text(encoding="utf-8") for path in m0.EXAMPLES.glob("example-*.json")}
CASE = "example-1"
ANSWER = perfect_answer(KEY[CASE])
GOOD = as_text(ANSWER)


@pytest.fixture(autouse=True)
def measured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(m0, "OVERHEAD_TOKENS", 20)


def exchange(text: str = "", prompt: str = "p", reserved: int = 8000, sent: int = 10, model: str = m0.MODEL) -> Any:
    reply = {"model": model, "text": text, "input_tokens": sent, "output_tokens": 100}
    return {"prompt": prompt, "max_output_tokens": reserved, "reply": reply}


def record(*exchanges: Any, **changes: Any) -> dict[str, Any]:
    """The end of an attempt whose totals and cost are those of its exchanges."""
    sent, received = (sum(e["reply"][name] for e in exchanges) for name in ("input_tokens", "output_tokens"))
    return {
        "outcome": "completed",
        "seconds": 1.0,
        "calls": len(exchanges),
        "input_tokens": sent,
        "output_tokens": received,
        "cost": str(sent * m0.INPUT_PRICE + received * m0.OUTPUT_PRICE),
        "refusals": [],
        "exchanges": list(exchanges),
        "output": GOOD,
        **changes,
    }


def write_batch(folder: Path, *records: dict[str, Any] | None, method: str = "agent") -> None:
    """One attempt per record; None: started and never ended."""
    folder.mkdir(exist_ok=True)
    attempts = [Attempt(CASE, method, number) for number in range(1, len(records) + 1)]
    conditions = {
        "briefs": BRIEFS,
        "model": {"name": m0.MODEL, "parameters": {}},
        "limits": {name: str(value) for name, value in asdict(m0.limits()).items()},
    }
    create_batch(folder, attempts, conditions)
    for attempt, end in zip(attempts, records, strict=True):
        start_attempt(folder, attempt, "t")
        if end is not None:
            end_attempt(folder, attempt, end)


TWO = (exchange(), exchange())


@pytest.mark.parametrize(
    "end",
    [record(*TWO), record(*[exchange()] * 4), record(*TWO, refusals=["limit_exceeded"]), record(exchange(sent=22))],
)
def test_a_conforming_answer_scores(tmp_path: Path, end: dict[str, Any]) -> None:
    write_batch(tmp_path, end)
    assert m0.grade(tmp_path, KEY) == [m0.Grade(Attempt(CASE, "agent", 1), "completed", valid=True, right=True)]


@pytest.mark.parametrize("outcome", ["model_error", "timeout", "usage_over_reservation"])
@pytest.mark.parametrize("output", [None, GOOD])
def test_a_failure_scores_nothing_whatever_came_before(tmp_path: Path, outcome: str, output: Any) -> None:
    draft = exchange(text=GOOD)
    write_batch(tmp_path, record(*TWO), record(draft, outcome=outcome, output=output, cost=None), None)
    grades = [(one.status, one.valid, one.right) for one in m0.grade(tmp_path, KEY)]
    assert grades == [("completed", True, True), (outcome, False, False), ("interrupted", False, False)]


@pytest.mark.parametrize(
    ("end", "method"),
    [
        (record(exchange(model="another")), "agent"),
        (record(*[exchange()] * 5), "agent"),
        (record(*TWO), "single"),
        (record(exchange()), "script"),
        (record(exchange(sent=23)), "agent"),  # 2 for one byte + 20 of overhead reserved
        (record(exchange(prompt="p" * 29_991)), "agent"),
        (record(exchange(), exchange(reserved=31_901)), "agent"),
        (record(*TWO, seconds=600.001), "agent"),
        (record(*TWO, cost="0.004"), "agent"),
        (record(*TWO, cost=None), "agent"),
    ],
)
def test_a_trace_that_breaks_its_batch_scores_nothing(tmp_path: Path, end: dict[str, Any], method: str) -> None:
    write_batch(tmp_path, end, method=method)
    assert [row.outcome for row in read_batch(tmp_path)] == ["completed"]  # coherent in itself
    assert [(g.status, g.valid, g.right) for g in m0.grade(tmp_path, KEY)] == [("trace_not_conforming", False, False)]


def test_an_invalid_answer_is_completed_and_scores_nothing(tmp_path: Path) -> None:
    write_batch(
        tmp_path,
        record(*TWO, output=as_text(ANSWER | {"admission": "admitted"})),
        record(*TWO, output="text"),
        record(*TWO, output={}),
    )
    assert [(g.status, g.valid, g.right) for g in m0.grade(tmp_path, KEY)] == [("completed", False, False)] * 3


@pytest.mark.parametrize(
    ("effect", "right"),
    [
        ("5.4500", True),
        ("5.4499999999999999", True),
        ("5.4500000000000001", False),
        ("5.45000000000000000000000000000000000000001", False),
        ("5.3500000000000001", True),
        ("5.3499999999999999", False),
        ("1e999", False),
        ("1e-9999999999999999999999", False),
    ],
)
def test_no_number_is_rounded_before_its_comparison(tmp_path: Path, effect: str, right: bool) -> None:
    """5.4 is expected. The answer goes through the files of the record, as in a run."""
    assert GOOD.count('"value": 5.4,') == 1
    write_batch(tmp_path, record(*TWO, output=GOOD.replace('"value": 5.4,', f'"value": {effect},')))
    assert [grade.right for grade in m0.grade(tmp_path, KEY)] == [right]


# --- Budget ---


def spend(root: Path, name: str, *costs: str | None) -> None:
    write_batch(root / name, *(record(outcome="timeout", cost=cost) for cost in costs))


def refusal(action: Callable[[], object]) -> str | None:
    try:
        action()
    except BenchError as error:
        return error.code
    return None


@pytest.mark.parametrize(
    ("cost", "final", "code"),
    [
        ("11.84", False, None),  # 11.84 + 7.04 + 21.12 kept = 40
        ("11.85", False, "budget_exceeded"),
        ("18.88", True, None),  # 18.88 + 21.12: the final run consumes its reserve
        ("18.89", True, "budget_exceeded"),
    ],
)
def test_the_budget_is_exact(tmp_path: Path, cost: str, final: bool, code: str | None) -> None:
    spend(tmp_path, "development-1", cost)
    highest = m0.limits().highest_cost * 8 * (3 if final else 1)
    assert highest == (m0.FINAL_RESERVE if final else Decimal("7.04"))
    assert refusal(lambda: m0.check_budget(tmp_path, highest, final)) == code


def test_unknown_costs_count_for_their_maximum(tmp_path: Path) -> None:
    write_batch(
        tmp_path / "development-1", record(outcome="timeout", cost="0.3"), record(outcome="timeout", cost=None), None
    )
    lost = tmp_path / "development-1" / f"{CASE}.agent.1.end.json"
    (tmp_path / "measurement-1").mkdir()
    (tmp_path / "measurement-1" / "measurement.start.json").write_text("{}", encoding="utf-8")
    (tmp_path / "development-2").mkdir()  # stopped before its batch was written
    assert m0.read_spent(tmp_path) == m0.Spent(Decimal("0.3"), Decimal("1.96"))
    lost.write_text("{", encoding="utf-8")
    assert m0.read_spent(tmp_path) == m0.Spent(Decimal(0), Decimal("2.84"))
    (tmp_path / "development-1" / "batch.json").unlink()
    assert refusal(lambda: m0.read_spent(tmp_path)) == "record_unreadable"


def test_an_excess_of_usage_blocks_the_next_launch(tmp_path: Path) -> None:
    write_batch(tmp_path / "development-1", record(*TWO, outcome="usage_over_reservation"))
    assert refusal(lambda: m0.check_budget(tmp_path, Decimal(0), final=True)) == "reservation_exceeded"


def no_call(request: ModelRequest) -> ModelReply:
    raise AssertionError


def test_a_series_of_launches(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """At the highest cost, the budget holds two development runs, then the final one, once."""

    def all_unknown(*arguments: Any) -> None:
        cases, repetitions, folder = arguments[2], arguments[3], arguments[6]
        write_batch(folder, *[None] * (len(cases) * repetitions))

    monkeypatch.setattr(m0, "run_batch", all_unknown)

    def launch(final: bool) -> str | None:
        return refusal(lambda: m0.run(tmp_path, m0.EXAMPLES, no_call, final))

    assert [launch(final) for final in (False, False, False, True, True)] == [
        *[None] * 2,
        "budget_exceeded",
        None,
        "final_run_exists",
    ]
    assert m0.read_spent(tmp_path).imputed == Decimal("35.20")


def test_a_launch_is_refused_before_any_container(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, laboratory: Laboratory
) -> None:
    monkeypatch.setattr(m0, "run_batch", no_call)

    def launch(root: Path) -> str | None:
        return refusal(lambda: m0.run(root, m0.EXAMPLES, no_call, final=False))

    assert launch(laboratory.repository) == "private_dir_not_separate"
    with m0.locked(laboratory.private):
        assert launch(laboratory.private) == "launch_in_progress"
    monkeypatch.setattr(m0, "OVERHEAD_TOKENS", None)
    assert launch(laboratory.private) == "overhead_not_measured"
    assert list(laboratory.private.iterdir()) == []


def test_a_refusal_before_the_batch_leaves_the_final_run_possible(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*arguments: object) -> None:
        raise BenchError("image_unavailable")

    monkeypatch.setattr(m0, "run_batch", refuse)
    for _ in range(2):
        assert refusal(lambda: m0.run(tmp_path, m0.EXAMPLES, no_call, final=True)) == "image_unavailable"
    assert list(tmp_path.iterdir()) == []


def test_a_missing_file_is_refused_without_its_path(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        assert m0.main(["run", "--root", str(tmp_path), "--key", str(tmp_path / "SENTINEL")]) == 2
    assert caplog.messages == ["event=m0_refused code=FileNotFoundError"]


# --- Measurement ---


def billing(count: Callable[[str], int]) -> Client:
    return lambda request: ModelReply(m0.MODEL, "", count(request.prompt), 1)


def test_measurement(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(m0, "OVERHEAD_TOKENS", None)
    sent: list[ModelRequest] = []

    def bill(prompt: str) -> int:
        return len(prompt.encode()) // 3 + 8

    def call(request: ModelRequest) -> ModelReply:
        sent.append(request)
        return billing(bill)(request)

    assert m0.measure(tmp_path, m0.EXAMPLES, call) == 18  # 8 for one character, and the margin
    assert all(request.prompt.strip() for request in sent)  # the provider refuses spaces alone
    assert len({request.prompt for request in sent}) == 18 and {request.max_output_tokens for request in sent} == {16}
    highest = sum(2 * len(r.prompt.encode()) + 60 for r in sent) * m0.INPUT_PRICE + 18 * 16 * m0.OUTPUT_PRICE
    assert m0.read_spent(tmp_path).known < highest < m0.MEASUREMENT_COST


@pytest.mark.parametrize(
    ("call", "code", "known"),
    [
        (billing(lambda prompt: 8 if len(prompt) == 1 else 2 * len(prompt.encode()) + 19), "bound_broken", True),
        (lambda request: ModelReply(m0.MODEL, "", None, 1), "measurement_failed", False),
        (lambda request: ModelReply("another", "", 1, 1), "measurement_failed", False),
    ],
)
def test_a_measurement_that_fails_counts(tmp_path: Path, call: Client, code: str, known: bool) -> None:
    assert refusal(lambda: m0.measure(tmp_path, m0.EXAMPLES, call)) == code
    spent = m0.read_spent(tmp_path)
    assert spent.imputed == (0 if known else m0.MEASUREMENT_COST) and (spent.known > 0) == known


# --- Corrections ---


def test_a_correction_never_changes_the_score(tmp_path: Path) -> None:
    folder, answer = tmp_path / "batch", tmp_path / "answer"
    wrong = as_text(ANSWER | {"issues": [{"statements": ["s12"], "missing": [], "reason": "r"}]})
    write_batch(folder, record(*TWO, output=wrong), record(*TWO, output="text"), record(outcome="timeout", output=GOOD))
    before = m0.grade(folder, KEY)
    answer.write_text(GOOD, encoding="utf-8")
    m0.correct(folder, f"{CASE}.agent.1", answer, "s12 is not a defect")
    assert read_corrections(folder, Attempt(CASE, "agent", 1))[0]["answer"] == GOOD
    assert m0.grade(folder, KEY) == before and not before[0].right
    for number, code in ((2, "first_output_invalid"), (3, "first_output_invalid"), (4, "attempt_unknown")):
        assert refusal(lambda n=number: m0.correct(folder, f"{CASE}.agent.{n}", answer, "r")) == code  # type: ignore[misc]
    for content in ("{}", "not JSON"):
        answer.write_text(content, encoding="utf-8")
        assert refusal(lambda: m0.correct(folder, f"{CASE}.agent.1", answer, "r")) == "correction_invalid"


# --- The whole command, with the real agent in its container and a scripted model ---


def test_the_agent_runs_on_the_examples(
    laboratory: Laboratory, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    method = laboratory.repository / "agent"
    shutil.copytree(m0.AGENT, method, ignore=shutil.ignore_patterns("__pycache__"))
    laboratory.commit()
    monkeypatch.setattr(m0, "REPOSITORY", laboratory.repository)
    monkeypatch.setattr(m0, "AGENT", method)
    failing = "example-2"

    def call(request: ModelRequest) -> ModelReply:
        (case,) = [name for name, brief in BRIEFS.items() if brief in request.prompt]
        if case == failing and "# Answer" in request.prompt:
            raise ModelError  # its draft was right
        answer = as_text(
            perfect_answer(KEY[case]) | {"SENTINEL": 1}
            if "# Answer" not in request.prompt and case == CASE
            else perfect_answer(KEY[case])
        )
        return ModelReply(m0.MODEL, answer, input_tokens=100, output_tokens=50)

    with caplog.at_level(logging.INFO):
        grades = {grade.attempt.case: grade for grade in m0.run(laboratory.private, m0.EXAMPLES, call, final=False)}
    assert grades.keys() == KEY.keys()
    failed = grades.pop(failing)
    assert (failed.status, failed.valid, failed.right) == ("model_error", False, False)
    assert all((grade.status, grade.valid, grade.right) == ("completed", True, True) for grade in grades.values())
    calls = {
        row.attempt.case: row.record["calls"] for row in read_batch(laboratory.private / "development-1") if row.record
    }
    assert calls == {**dict.fromkeys(KEY, 2), CASE: 3}  # one repair
    assert "assigned=8 completed=7 valid=7 right=7" in caplog.text and "SENTINEL" not in caplog.text
    assert "Orlane" not in caplog.text and "cost_imputed=0.88" in caplog.text
