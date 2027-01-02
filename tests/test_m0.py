"""The one run on a frozen batch, its budget and measurement, the grade of an attempt and corrections."""

import hashlib
import json
import logging
import shutil
from collections.abc import Callable
from dataclasses import asdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import m0, rates
from cvntradeag.answers import perfect_answer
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
from tests.conftest import KEY, Laboratory, as_text

BRIEFS = {path.stem: path.read_text(encoding="utf-8") for path in m0.EXAMPLES.glob("example-*.json")}
CASE = "example-1"
ANSWER = perfect_answer(KEY[CASE])
GOOD = as_text(ANSWER)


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


def write_batch(folder: Path, *records: dict[str, Any] | None, method: str = "agent", case: str = CASE) -> None:
    """One attempt per record; None: started and never ended."""
    folder.mkdir(exist_ok=True)
    attempts = [Attempt(case, method, number) for number in range(1, len(records) + 1)]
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


def grades(folder: Path) -> list[tuple[str, bool, bool]]:
    batch = json.loads((folder / "batch.json").read_text(encoding="utf-8"))
    return [(one.status, one.valid, one.right) for one in rates.grade(batch, read_batch(folder), KEY)]


@pytest.mark.parametrize(
    "end",
    [record(*TWO), record(*[exchange()] * 4), record(*TWO, refusals=["limit_exceeded"]), record(exchange(sent=21))],
)
def test_a_conforming_answer_scores(tmp_path: Path, end: dict[str, Any]) -> None:
    write_batch(tmp_path, end)
    assert grades(tmp_path) == [("completed", True, True)]


@pytest.mark.parametrize("outcome", ["model_error", "timeout", "usage_over_reservation"])
@pytest.mark.parametrize("output", [None, GOOD])
def test_a_failure_scores_nothing_whatever_came_before(tmp_path: Path, outcome: str, output: Any) -> None:
    draft = exchange(text=GOOD)
    write_batch(tmp_path, record(*TWO), record(draft, outcome=outcome, output=output, cost=None), None)
    assert grades(tmp_path) == [("completed", True, True), (outcome, False, False), ("interrupted", False, False)]


@pytest.mark.parametrize(
    ("end", "method"),
    [
        (record(exchange(model="another")), "agent"),
        (record(*[exchange()] * 5), "agent"),
        (record(*TWO), "single"),
        (record(exchange()), "script"),
        (record(exchange(sent=22)), "agent"),  # 2 for one byte + 19 of overhead reserved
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
    assert grades(tmp_path) == [("trace_not_conforming", False, False)]


FREE: dict[str, Any] = {"input_tokens": 0, "output_tokens": 0, "cost": "0"}
NO_REPLY = exchange() | {"reply": None}
NO_USAGE = exchange() | {"reply": exchange()["reply"] | {"input_tokens": None}}
FAILED: dict[str, Any] = {"outcome": "method_error"}
LATE: dict[str, Any] = {"outcome": "timeout", "seconds": 600.01}
# The calls of an attempt, and what its record says against them or against its batch.
CONTRADICTIONS: list[tuple[Any, dict[str, Any]]] = [
    ((), {"cost": "0.01"}),
    (TWO, {"cost": "0"}),
    (TWO, {"input_tokens": 19}),
    (TWO, {"output_tokens": 0}),
    ((), FREE | {"calls": 1, "exchanges": [NO_REPLY]}),
    ((), FREE | {"calls": 1, "exchanges": [NO_USAGE]}),
    ((exchange(model="another"),), {}),
    ((exchange(sent=22),), {}),
    ((exchange(reserved=99),), {}),
    ((exchange(), exchange(reserved=31_901)), {}),
    ([exchange()] * 5, {}),
]


@pytest.mark.parametrize(
    ("failure", "status", "reading"),
    [
        # A whole trace at a known cost: it scores 0 and the reading is given.
        (record(outcome="method_error"), "method_error", "sufficient"),
        (record(*TWO, outcome="invalid_output"), "invalid_output", "sufficient"),
        (record(**LATE), "timeout", "sufficient"),
        (record(*TWO, **LATE), "timeout", "sufficient"),
        # The same failures, when the trace contradicts itself or its batch.
        *(
            (record(*exchanges, **(kind | changes)), "trace_not_conforming", "unusable")
            for kind in (FAILED, LATE)
            for exchanges, changes in CONTRADICTIONS
        ),
        (record(outcome="method_error", seconds=600.01), "trace_not_conforming", "unusable"),
        # Unusable under their own name.
        (record(*TWO, **LATE, cost=None), "timeout", "unusable"),
        (record(exchange(sent=22), outcome="usage_over_reservation"), "usage_over_reservation", "unusable"),
        (
            record(exchange(sent=22), **LATE | {"outcome": "usage_over_reservation"}),
            "usage_over_reservation",
            "unusable",
        ),
    ],
)
def test_a_failure_keeps_the_reading_only_if_its_trace_conforms(
    tmp_path: Path, failure: dict[str, Any], status: str, reading: str
) -> None:
    """From the files to the reading: ten attempts for one case of each class, and one of them fails."""
    graded: list[rates.Grade] = []
    for case in ("example-7", "example-4", CASE):
        right = record(*TWO, output=as_text(perfect_answer(KEY[case])))
        write_batch(tmp_path / case, *[right] * 9, failure if case == CASE else right, case=case)
        batch = json.loads((tmp_path / case / "batch.json").read_text(encoding="utf-8"))
        graded += rates.grade(batch, read_batch(tmp_path / case), KEY)
    assert (graded[-1].status, graded[-1].valid, graded[-1].right) == (status, False, False)
    assert rates.rate(graded[-10:], lambda one: one.right) == Fraction(9, 10)
    assert rates.read_result(graded) == reading


def test_an_invalid_answer_is_completed_and_scores_nothing(tmp_path: Path) -> None:
    write_batch(
        tmp_path,
        record(*TWO, output=as_text(ANSWER | {"admission": "admitted"})),
        record(*TWO, output="text"),
        record(*TWO, output={}),
    )
    assert grades(tmp_path) == [("completed", False, False)] * 3


ISSUE = {"statements": ["s1"], "missing": [], "reason": "r"}
FIXED = perfect_answer(KEY["example-4"])  # a correctable brief
REFUSAL: dict[str, Any] = {"decision": "abstain", "issues": [], "hypothesis": None}


@pytest.mark.parametrize(
    ("case", "draft", "answer", "flags"),
    [
        # right, detected, extra, abstained, first draft right
        ("example-4", FIXED, FIXED, (True, True, False, False, True)),
        ("example-4", REFUSAL, FIXED, (True, True, False, False, False)),
        ("example-4", FIXED, FIXED | {"issues": [*FIXED["issues"], ISSUE]}, (False, True, True, False, True)),
        ("example-4", FIXED, REFUSAL | {"issues": FIXED["issues"]}, (False, True, False, True, True)),
        ("example-4", FIXED, REFUSAL | {"admission": 1}, (False, False, False, False, True)),
        (CASE, ANSWER, ANSWER | {"issues": [ISSUE]}, (False, False, True, False, True)),
    ],
)
def test_what_a_grade_holds(tmp_path: Path, case: str, draft: Any, answer: Any, flags: tuple[bool, ...]) -> None:
    """The draft is read as the agent reads it: here, with a sentence around it."""
    first = exchange(text=f"Here it is: {as_text(draft)}")
    write_batch(tmp_path, record(first, exchange(), output=as_text(answer)), case=case)
    batch = json.loads((tmp_path / "batch.json").read_text(encoding="utf-8"))
    (one,) = rates.grade(batch, read_batch(tmp_path), KEY)
    assert (one.right, one.detected, one.extra, one.abstained, one.draft_right) == flags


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
    assert [one_right for _, _, one_right in grades(tmp_path)] == [right]


# --- Budget ---


def spend(root: Path, name: str, cost: str) -> None:
    write_batch(root / name, record(outcome="timeout", cost=cost))


def refusal(action: Callable[[], object]) -> str | None:
    try:
        action()
    except BenchError as error:
        return error.code
    return None


@pytest.mark.parametrize(("cost", "fits"), [("19.12", True), ("19.12000000001", False)])
def test_the_budget_is_exact(tmp_path: Path, cost: str, fits: bool) -> None:
    spend(tmp_path, "hidden-1", cost)
    assert m0.limits().highest_cost == Decimal("0.88")
    assert m0.read_spent(tmp_path).fits(m0.limits().highest_cost) == fits
    assert refusal(lambda: m0.check_budget(tmp_path, Decimal("0.88"))) == (None if fits else "budget_exceeded")


def test_unknown_costs_count_for_their_maximum(tmp_path: Path) -> None:
    write_batch(
        tmp_path / "hidden-1", record(outcome="timeout", cost="0.3"), record(outcome="timeout", cost=None), None
    )
    lost = tmp_path / "hidden-1" / f"{CASE}.agent.1.end.json"
    (tmp_path / "measurement-1").mkdir()
    (tmp_path / "measurement-1" / "measurement.start.json").write_text("{}", encoding="utf-8")
    (tmp_path / "hidden-2").mkdir()  # stopped before its batch was written
    assert m0.read_spent(tmp_path) == m0.Spent(Decimal("0.3"), Decimal("1.96"))
    lost.write_text("{", encoding="utf-8")
    assert m0.read_spent(tmp_path) == m0.Spent(Decimal(0), Decimal("2.84"))
    (tmp_path / "hidden-1" / "batch.json").unlink()
    assert refusal(lambda: m0.read_spent(tmp_path)) == "record_unreadable"


# --- The frozen batch ---

NAMES = {kind: [name for name, entry in KEY.items() if entry["class"] == kind] for kind in rates.CLASSES}
Files = dict[str, bytes]


def make_files(sound: int = 10, correctable: int = 7, unusable: int = 7) -> Files:
    """The visible examples, copied under other names until the classes have these sizes."""
    counts = {"sound": sound, "correctable": correctable, "unusable": unusable}
    copies = [NAMES[kind][n % len(NAMES[kind])] for kind, count in counts.items() for n in range(count)]
    key = {f"case-{number:02}": KEY[name] for number, name in enumerate(copies, 1)}
    files = {f"case-{number:02}.json": BRIEFS[name].encode() for number, name in enumerate(copies, 1)}
    return files | {"answers.json": as_text({"cases": key}).encode(), "grid.md": b"grid", "conventions.md": b"text"}


def freeze(folder: Path, monkeypatch: pytest.MonkeyPatch, files: Files) -> Path:
    folder.mkdir()
    for name, content in files.items():
        (folder / name).write_bytes(content)
    lines = "".join(f"{hashlib.sha256(content).hexdigest()}  {name}\n" for name, content in files.items())
    (folder / "MANIFEST.sha256").write_text(lines, encoding="utf-8")
    monkeypatch.setattr(m0, "MANIFEST", hashlib.sha256(lines.encode()).hexdigest())
    return folder


@pytest.fixture
def cases(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    return freeze(tmp_path / "cases", monkeypatch, make_files())


def test_the_frozen_hash_is_that_of_the_plan() -> None:
    (plan,) = (m0.REPOSITORY / "documentation" / "reviews").glob("*CVN-N018-EF-S02-hidden-files-plan.md")
    assert f"`{m0.MANIFEST}`" in plan.read_text(encoding="utf-8")


@pytest.mark.parametrize("name", ["case-03.json", "answers.json", "grid.md", "MANIFEST.sha256"])
def test_a_file_changed_or_missing_is_refused(cases: Path, name: str) -> None:
    content = (cases / name).read_bytes()
    (cases / name).write_bytes(content + b"\n")
    assert refusal(lambda: m0.read_frozen(cases)) == "batch_changed"
    if name != "MANIFEST.sha256":  # without it, the folder given is another one: a file error
        (cases / name).unlink()
        assert refusal(lambda: m0.read_frozen(cases)) == "batch_changed"


def test_a_file_added_is_refused(cases: Path) -> None:
    (cases / "case-25.json").write_text("{}", encoding="utf-8")
    assert refusal(lambda: m0.read_frozen(cases)) == "batch_changed"


def with_key(change: Callable[[dict[str, Any]], object]) -> Files:
    files = make_files()
    key = json.loads(files["answers.json"])
    change(key["cases"])
    return files | {"answers.json": json.dumps(key).encode()}


@pytest.mark.parametrize(
    ("files", "code"),
    [
        (with_key(lambda key: key.pop("case-01")), "key_unusable"),
        (with_key(lambda key: key.update({"case-25": key["case-01"]})), "key_unusable"),
        (with_key(lambda key: key["case-01"].update({"class": "unusable"})), "key_unusable"),
        (make_files() | {"answers.json": b"[]"}, "key_unusable"),
        (make_files() | {"answers.json": b"SENTINEL"}, "key_unusable"),
        (make_files() | {"case-01.json": b'{"SENTINEL": 1}'}, "key_unusable"),
        (make_files() | {"case-01.json": b"SENTINEL \xff"}, "key_unusable"),
        (make_files(9, 7, 7), "batch_unbalanced"),
        (make_files(11, 7, 7), "batch_unbalanced"),
        (make_files(9, 9, 6), "batch_unbalanced"),
        (make_files(12, 12, 0), "batch_unbalanced"),
        (make_files(), None),  # 10, 7 and 7
    ],
)
def test_a_frozen_batch_may_still_be_unusable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, files: Files, code: str | None
) -> None:
    folder = freeze(tmp_path / "cases", monkeypatch, files)
    with caplog.at_level(logging.INFO):
        assert refusal(lambda: m0.read_frozen(folder)) == code
    assert caplog.messages == []


# --- The order of the run ---


def billing(count: Callable[[str], int]) -> Client:
    return lambda request: ModelReply(m0.MODEL, "", count(request.prompt), 1)


GOOD_CLIENT = billing(lambda prompt: len(prompt.encode()) // 3 + 8)


def no_call(request: ModelRequest) -> ModelReply:
    raise AssertionError


@pytest.fixture
def root(tmp_path: Path) -> Path:
    folder = tmp_path / m0.ROOT
    folder.mkdir()
    return folder


@pytest.fixture
def launched(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """Stands for the bench: assigns the batch and starts nothing. One entry per launch."""
    launches: list[int] = []

    def assign(*arguments: Any) -> None:
        briefs, repetitions, folder = arguments[2], arguments[3], arguments[6]
        launches.append(len(briefs) * repetitions)
        attempts = [Attempt(case, "agent", n) for case in briefs for n in range(1, repetitions + 1)]
        limits = {name: str(value) for name, value in asdict(m0.limits()).items()}
        create_batch(folder, attempts, {"briefs": briefs, "limits": limits})

    monkeypatch.setattr(m0, "run_batch", assign)
    return launches


def test_the_batch_serves_once(root: Path, cases: Path, launched: list[int], caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        m0.run(root, cases, GOOD_CLIENT)
    assert launched == [72] and {path.name for path in root.iterdir()} == {"measurement-1", "hidden-1"}
    assert caplog.messages[-1] == "event=result_read reading=unusable"  # nothing was started
    assert refusal(lambda: m0.run(root, cases, no_call)) == "hidden_run_exists"
    assert launched == [72]


def test_a_free_refusal_calls_no_model_and_writes_nothing(
    root: Path, cases: Path, launched: list[int], laboratory: Laboratory
) -> None:
    inside = laboratory.repository / m0.ROOT
    inside.mkdir()
    assert refusal(lambda: m0.run(inside, cases, no_call)) == "private_dir_not_separate"
    (laboratory.private.parent / "link").symlink_to(root)
    (laboratory.private / m0.ROOT).symlink_to(laboratory.private)
    for unprotected in (laboratory.private, laboratory.private.parent / "link", laboratory.private / m0.ROOT):
        assert refusal(lambda folder=unprotected: m0.run(folder, cases, no_call)) == "root_not_protected"  # type: ignore[misc]
    (laboratory.private / m0.ROOT).unlink()
    assert list(inside.iterdir()) == list(laboratory.private.iterdir()) == []
    with m0.locked(root):
        assert refusal(lambda: m0.run(root, cases, no_call)) == "launch_in_progress"
    (cases / "grid.md").unlink()
    assert refusal(lambda: m0.run(root, cases, no_call)) == "batch_changed"
    assert list(root.iterdir()) == [] and launched == []


def test_what_runs_is_what_was_checked(
    root: Path, tmp_path: Path, launched: list[int], monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Line endings are kept, and a file changed during the measurement changes nothing."""
    files = {name: content.replace(b"\n", b"\r\n") for name, content in make_files().items()}
    folder = freeze(tmp_path / "windows", monkeypatch, files)

    def change(request: ModelRequest) -> ModelReply:
        (folder / "case-01.json").write_text("{}", encoding="utf-8")
        return GOOD_CLIENT(request)

    assert refusal(lambda: m0.run(root, folder, change)) == "batch_changed"  # at the score, once the run is recorded
    recorded = json.loads((root / "hidden-1" / "batch.json").read_text(encoding="utf-8"))["briefs"]
    assert recorded["case-01"].encode() == files["case-01.json"] and launched == [72]
    (folder / "case-01.json").write_bytes(files["case-01.json"])
    with caplog.at_level(logging.INFO):
        m0.score(root / "hidden-1", folder)
    assert caplog.messages[-1] == "event=result_read reading=unusable"


@pytest.mark.parametrize(
    ("client", "code", "known"),
    [
        (billing(lambda prompt: 2 * len(prompt.encode()) + 20), "bound_broken", True),
        (lambda request: ModelReply(m0.MODEL, "", None, 1), "measurement_failed", False),
        (lambda request: ModelReply("another", "", 1, 1), "measurement_failed", False),
    ],
)
def test_a_measurement_that_fails_counts_and_assigns_nothing(
    root: Path, cases: Path, launched: list[int], client: Client, code: str, known: bool
) -> None:
    assert refusal(lambda: m0.run(root, cases, client)) == code
    spent = m0.read_spent(root)
    assert spent.imputed == (0 if known else m0.MEASUREMENT_COST) and (spent.known > 0) == known and launched == []
    m0.run(root, cases, GOOD_CLIENT)  # the batch was not used
    assert launched == [72] and (root / "measurement-2").exists()


def test_the_measurement_sends_visible_texts_within_its_cost(root: Path) -> None:
    sent: list[ModelRequest] = []

    def call(request: ModelRequest) -> ModelReply:
        sent.append(request)
        return GOOD_CLIENT(request)

    m0.measure(root, call, m0.longest_prompt())
    assert all(request.prompt.strip() for request in sent)  # the provider refuses spaces alone
    assert len({request.prompt for request in sent}) == 18 and {request.max_output_tokens for request in sent} == {16}
    highest = sum(2 * len(r.prompt.encode()) + 60 for r in sent) * m0.INPUT_PRICE + 18 * 16 * m0.OUTPUT_PRICE
    assert m0.read_spent(root).known < highest < m0.MEASUREMENT_COST


def test_no_batch_is_assigned_if_no_attempt_could_start(root: Path, cases: Path, launched: list[int]) -> None:
    """20 - 0.20 - 0.88: one more cent and nothing is paid. A measurement above its maximum is caught after it."""
    spend(root, "earlier", "18.93")
    assert refusal(lambda: m0.run(root, cases, no_call)) == "budget_exceeded"
    shutil.rmtree(root / "earlier")
    spend(root, "earlier", "18.92")
    assert refusal(lambda: m0.run(root, cases, lambda request: ModelReply(m0.MODEL, "", 1, 1000))) == "budget_exceeded"
    assert launched == [] and not (root / "hidden-1").exists()


def test_a_refusal_of_the_bench_leaves_the_batch_unused(
    root: Path, cases: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*arguments: object) -> None:
        raise BenchError("image_unavailable")

    monkeypatch.setattr(m0, "run_batch", refuse)
    for _ in range(2):
        assert refusal(lambda: m0.run(root, cases, GOOD_CLIENT)) == "image_unavailable"
    assert not (root / "hidden-1").exists()


def test_a_missing_file_is_refused_without_its_path(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    paths = ["--cases", str(tmp_path), "--root", str(tmp_path), "--key", str(tmp_path / "SENTINEL")]
    with caplog.at_level(logging.INFO):
        assert m0.main(["run", *paths]) == 2
    assert caplog.messages == ["event=m0_refused code=FileNotFoundError"]


# --- Corrections ---


def test_a_correction_never_changes_the_score(tmp_path: Path) -> None:
    folder, answer = tmp_path / "batch", tmp_path / "answer"
    wrong = as_text(ANSWER | {"issues": [{"statements": ["s12"], "missing": [], "reason": "r"}]})
    write_batch(folder, record(*TWO, output=wrong), record(*TWO, output="text"), record(outcome="timeout", output=GOOD))
    before = grades(folder)
    answer.write_text(GOOD, encoding="utf-8")
    m0.correct(folder, f"{CASE}.agent.1", answer, "s12 is not a defect")
    assert read_corrections(folder, Attempt(CASE, "agent", 1))[0]["answer"] == GOOD
    assert grades(folder) == before and not before[0][2]
    for number, code in ((2, "first_output_invalid"), (3, "first_output_invalid"), (4, "attempt_unknown")):
        assert refusal(lambda n=number: m0.correct(folder, f"{CASE}.agent.{n}", answer, "r")) == code  # type: ignore[misc]
    for content in ("{}", "not JSON"):
        answer.write_text(content, encoding="utf-8")
        assert refusal(lambda: m0.correct(folder, f"{CASE}.agent.1", answer, "r")) == "correction_invalid"


# --- The whole command, with the real agent in its container and a scripted model ---


def test_the_agent_runs_on_a_frozen_batch(
    laboratory: Laboratory, cases: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Two calls fail, their cost is unknown: at its maximum, it exhausts the budget and the run stops by itself."""
    method = laboratory.repository / "agent"
    shutil.copytree(m0.AGENT, method, ignore=shutil.ignore_patterns("__pycache__"))
    laboratory.commit()
    monkeypatch.setattr(m0, "REPOSITORY", laboratory.repository)
    monkeypatch.setattr(m0, "AGENT", method)
    monkeypatch.setattr(m0, "BUDGET", Decimal("1.97"))
    failing, seen = "example-2", []  # the brief of case-02

    def call(request: ModelRequest) -> ModelReply:
        if request.max_output_tokens == 16:
            return GOOD_CLIENT(request)
        (name,) = [name for name, brief in BRIEFS.items() if brief in request.prompt]
        seen.append(name)
        if name == failing and seen.count(failing) in (2, 6):  # the verification of its attempts 1 and 3
            raise ModelError
        broken = name == CASE and "# Answer" not in request.prompt
        answer = perfect_answer(KEY[name]) | ({"SENTINEL": 1} if broken else {})
        return ModelReply(m0.MODEL, as_text(answer), input_tokens=100, output_tokens=50)

    root = laboratory.private / m0.ROOT
    root.mkdir()
    folder = root / "hidden-1"
    with caplog.at_level(logging.INFO):
        m0.run(root, cases, call)
        first = [line for line in caplog.messages if line.startswith(("event=class", "event=rates", "event=result"))]
        assert m0.main(["score", "--cases", str(cases), "--batch", str(folder)]) == 0
    rows = read_batch(folder)
    started = {row.attempt.id: (row.outcome, row.record["calls"]) for row in rows if row.record}
    assert len(rows) == 72 and started == {
        **{f"case-01.agent.{n}": ("completed", 3) for n in (1, 2, 3)},  # draft, repair, verification
        "case-02.agent.1": ("model_error", 2),
        "case-02.agent.2": ("completed", 2),
        "case-02.agent.3": ("model_error", 2),
    }
    assert "event=batch_stopped code=budget_exhausted" in caplog.messages
    assert first[-1] == "event=result_read reading=unusable"
    assert [line for line in caplog.messages if line in first] == first * 2  # `score` finds the same result
    texts = [statement["text"] for brief in BRIEFS.values() for statement in json.loads(brief)["brief"]]
    assert not any(text in caplog.text for text in ["SENTINEL", "Orlane", "right=True", *texts])


def test_the_score_refuses_the_cases_of_another_batch(
    root: Path, cases: Path, launched: list[int], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    m0.run(root, cases, GOOD_CLIENT)
    other = freeze(tmp_path / "other", monkeypatch, make_files(8, 8, 8))
    assert refusal(lambda: m0.score(root / "hidden-1", other)) == "batch_changed"
