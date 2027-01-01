"""Ceilings, protocol and folder rules, without a container."""

import io
import json
import time
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import bench
from cvntradeag.attempts import Attempt, BenchError
from cvntradeag.bench import AttemptEnded, Broker, Limits, Model, ModelError, ModelReply, ModelRequest, exchange
from tests.conftest import LIMITS, Laboratory, git, honest_client


def broker(client: Any = honest_client, limits: Limits = LIMITS, calls: int = 3, left: float = 30) -> Broker:
    return Broker(Model("stub-model", {}, client), limits, calls, time.monotonic() + left)


def reply(model: str = "stub-model", tokens_in: int | None = 4, tokens_out: int | None = 2) -> Any:
    return lambda request: ModelReply(model, "text", tokens_in, tokens_out)


def serve(served: Broker, *messages: object) -> Any:
    lines = b"".join(m if isinstance(m, bytes) else json.dumps(m).encode() + b"\n" for m in messages)
    return exchange(io.BytesIO(lines), io.BytesIO(), served, "case", "agent")


MODEL = {"type": "model", "prompt": "p", "max_output_tokens": 2}


def test_calls_are_refused_after_the_ceiling() -> None:
    served = broker(calls=2)
    assert [served.ask("p", 2)["type"] for _ in range(3)] == ["reply", "reply", "refused"]
    assert (served.calls, served.refusals) == (2, ["limit_exceeded"])


@pytest.mark.parametrize(
    ("prompt", "output", "accepted"),
    [
        ("é" * 5, 2, True),  # 10 bytes + 5 of overhead = 15 reserved
        ("é" * 5 + "x", 2, False),
        ("p", 10, True),
        ("p", 11, False),
    ],
)
def test_tokens_are_reserved_before_the_call(prompt: str, output: int, accepted: bool) -> None:
    sent: list[ModelRequest] = []

    def client(request: ModelRequest) -> ModelReply:
        sent.append(request)
        return honest_client(request)

    answer = broker(client, replace(LIMITS, input_tokens=15, output_tokens=10)).ask(prompt, output)
    assert (answer["type"] == "reply", len(sent)) == (accepted, int(accepted))


def test_reported_usage_is_booked_and_priced() -> None:
    served = broker()
    served.ask("p", 5)
    served.ask("p", 5)
    assert (served.input_tokens, served.output_tokens, served.cost()) == (8, 4, "0.048")


def raise_model_error(request: ModelRequest) -> ModelReply:
    raise ModelError


@pytest.mark.parametrize(
    ("client", "outcome", "cost_known"),
    [
        (reply(tokens_in=7), "usage_over_reservation", True),  # 1 byte + 5 of overhead reserved
        (reply(tokens_out=6), "usage_over_reservation", True),
        (reply(model="another"), "model_mismatch", False),
        (reply(tokens_in=None), "model_error", False),
        (reply(tokens_out=-1), "model_error", False),
        (raise_model_error, "model_error", False),
    ],
)
def test_a_faulty_call_ends_the_attempt(client: Any, outcome: str, cost_known: bool) -> None:
    served = broker(client)
    with pytest.raises(AttemptEnded) as ended:
        served.ask("p", 5)
    assert ended.value.outcome == outcome
    assert (served.cost() is not None) == cost_known


def test_no_call_after_the_deadline() -> None:
    served = broker(left=-1)
    with pytest.raises(AttemptEnded, match="timeout"):
        served.ask("p", 1)
    assert served.calls == 0


def test_result_is_returned() -> None:
    served = broker()
    assert serve(served, MODEL, {"type": "result", "output": {"a": 1}}) == {"a": 1}
    assert served.calls == 1


@pytest.mark.parametrize(
    ("message", "outcome", "refusals"),
    [
        ({"type": "order", "side": "buy"}, "forbidden_request", ["order_refused"]),
        ({"type": "fetch"}, "forbidden_request", ["type_refused"]),
        ({**MODEL, "model": "another"}, "invalid_output", []),
        ({**MODEL, "max_output_tokens": True}, "invalid_output", []),
        ({**MODEL, "max_output_tokens": 0}, "invalid_output", []),
        ({"type": "result"}, "invalid_output", []),
        ([1], "invalid_output", []),
        (b"not json\n", "invalid_output", []),
        (b"[" * 200_000 + b"\n", "invalid_output", []),
        (b'"' + b"x" * bench.MAX_LINE + b'"\n', "invalid_output", []),
        (b"", "method_error", []),
    ],
)
def test_anything_else_ends_the_attempt(message: object, outcome: str, refusals: list[str]) -> None:
    called: list[ModelRequest] = []
    served = broker(called.append)
    with pytest.raises(AttemptEnded) as ended:
        serve(served, message)
    assert (ended.value.outcome, served.refusals, called) == (outcome, refusals, [])


@pytest.mark.parametrize(
    "change",
    [
        {"seconds": 0},
        {"seconds": float("inf")},
        {"seconds": float("nan")},
        {"output_price": Decimal("NaN")},
        {"calls": 0},
        {"overhead_tokens": -1},
        {"input_price": Decimal(-1)},
    ],
)
def test_invalid_limits_are_refused(change: dict[str, Any]) -> None:
    with pytest.raises(BenchError, match="limits_invalid"):
        replace(LIMITS, **change)


# --- What may be mounted. Each layout below would expose the planted file. ---


@pytest.fixture
def no_container(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*arguments: object) -> None:
        pytest.fail("a container was started")

    monkeypatch.setattr(bench, "_run", refuse)


def refused(laboratory: Laboratory, method: Path, private: Path) -> str:
    laboratory.private = private
    with pytest.raises(BenchError) as error:
        laboratory.run({"script": method})
    assert not (private / "batch.json").exists()
    return error.value.code


@pytest.mark.usefixtures("no_container")
class TestFolders:
    def test_private_folder_inside_the_method(self, laboratory: Laboratory) -> None:
        method = laboratory.method("a", "honest")
        private = method / "attempts"
        private.mkdir()
        assert refused(laboratory, method, private) == "private_dir_not_separate"

    def test_method_outside_the_repository(self, laboratory: Laboratory) -> None:
        laboratory.method("a", "honest")
        assert refused(laboratory, laboratory.private, laboratory.private) == "method_outside_repository"

    def test_method_is_the_whole_repository(self, laboratory: Laboratory) -> None:
        laboratory.method("a", "honest")
        assert refused(laboratory, laboratory.repository, laboratory.private) == "method_outside_repository"

    def test_symbolic_link_to_the_private_folder(self, laboratory: Laboratory) -> None:
        laboratory.method("a", "honest")
        link = laboratory.repository / "methods" / "link"
        link.symlink_to(laboratory.private)
        assert refused(laboratory, link, laboratory.private) == "method_outside_repository"

    def test_private_folder_in_another_working_tree(self, laboratory: Laboratory, tmp_path: Path) -> None:
        method = laboratory.method("a", "honest")
        other = tmp_path / "other"
        (other / "private").mkdir(parents=True)
        git(other, "init", "-q")
        assert refused(laboratory, method, other / "private") == "private_dir_not_separate"

    @pytest.mark.parametrize("name", ["answers.private", "answers.json", "main.py"])
    def test_ignored_untracked_or_modified_file(self, laboratory: Laboratory, name: str) -> None:
        method = laboratory.method("a", "honest")
        (method / name).write_text("synthetic answer", encoding="utf-8")
        assert refused(laboratory, method, laboratory.private) == "method_not_committed"


def test_pythons_cache_does_not_block_a_method(laboratory: Laboratory, tmp_path: Path) -> None:
    method = laboratory.method("a", "honest")
    (method / "__pycache__").mkdir()
    (method / "__pycache__" / "main.pyc").write_text("cache", encoding="utf-8")
    bench.check_folders(laboratory.repository.resolve(), method.resolve(), laboratory.private.resolve())
    bench.export_method(laboratory.repository, "HEAD", method, tmp_path / "export")
    assert [path.name for path in (tmp_path / "export").iterdir()] == ["main.py"]


def test_export_holds_the_commit_and_nothing_later(laboratory: Laboratory, tmp_path: Path) -> None:
    method = laboratory.method("a", "honest")
    committed = (method / "main.py").read_text(encoding="utf-8")
    git(laboratory.repository, "update-index", "--assume-unchanged", str(method / "main.py"))
    (method / "main.py").write_text("hidden change", encoding="utf-8")
    bench.check_folders(laboratory.repository.resolve(), method.resolve(), laboratory.private.resolve())
    (method / "answers.private").write_text("added after the check", encoding="utf-8")
    commit = git(laboratory.repository, "rev-parse", "HEAD")
    bench.export_method(laboratory.repository, commit, method, tmp_path / "export")
    exported = tmp_path / "export"
    assert [path.name for path in exported.iterdir()] == ["main.py"]
    assert (exported / "main.py").read_text(encoding="utf-8") == committed


def test_unknown_method_or_case_is_refused(laboratory: Laboratory) -> None:
    with pytest.raises(BenchError, match="assignment_invalid"):
        laboratory.run({"another": laboratory.method("a", "honest")})


def test_no_attempt_starts_beyond_the_budget(laboratory: Laboratory) -> None:
    """Asked before each attempt; the attempts left stay in the record, never started."""
    answers = iter((True, False))
    rows = laboratory.run(
        {"single": laboratory.method("single", "honest")}, repetitions=3, fits_budget=lambda: next(answers)
    )
    assert [row.outcome for row in rows] == ["completed", "not_started", "not_started"]
    assert len(laboratory.requests) == 1


def test_the_files_of_an_attempt_in_the_middle_are_not_a_pause(laboratory: Laboratory) -> None:
    """A judged batch that lost them does not run it again."""
    methods = {"single": laboratory.method("single", "honest")}
    attempts = [Attempt(case, "single", 1) for case in ("a", "b", "c")]

    def launch() -> None:
        model = Model("stub-model", {}, honest_client)
        cases = {one.case: "text" for one in attempts}
        arguments = (laboratory.repository, methods, cases, attempts, model, LIMITS, laboratory.private)
        bench.run_attempts(*arguments, lambda: True, lambda attempt: StubJudge())

    launch()
    for part in ("start", "end"):
        (laboratory.private / f"b.single.1.{part}.json").unlink()
    with pytest.raises(BenchError) as error:
        launch()
    assert error.value.code == "evidence_lost" and not list(laboratory.private.glob("b.*"))


class StubJudge:
    def __init__(self) -> None:
        self.seen: list[Any] = []

    def answer(self, proposals: Any) -> dict[str, Any] | None:
        self.seen.append(proposals)
        if proposals == "malformed":
            return None
        return {"type": "refused", "code": "limit_exceeded"} if len(self.seen) > 1 else {"type": "received"}

    def record(self) -> dict[str, Any]:
        return {"seen": self.seen}


TRIAL = {"type": "trial", "proposals": ["a"]}


def test_a_trial_is_answered_by_the_judge_and_its_refusal_is_recorded() -> None:
    served, judge = broker(), StubJudge()
    served.judge = judge
    assert serve(served, TRIAL, TRIAL, {"type": "result", "output": None}) is None
    assert judge.seen == [["a"], ["a"]] and served.refusals == ["limit_exceeded"]


@pytest.mark.parametrize(
    ("message", "with_judge", "outcome", "refusals"),
    [
        (TRIAL, False, "forbidden_request", ["type_refused"]),  # M0 has no trial
        (TRIAL | {"proposals": "malformed"}, True, "invalid_output", []),
        (TRIAL | {"more": 1}, True, "forbidden_request", ["type_refused"]),
        ({"type": "trial"}, True, "forbidden_request", ["type_refused"]),
    ],
)
def test_a_trial_out_of_place_ends_the_attempt(
    message: object, with_judge: bool, outcome: str, refusals: list[str]
) -> None:
    served = broker()
    served.judge = StubJudge() if with_judge else None
    with pytest.raises(AttemptEnded) as ended:
        serve(served, message)
    assert (ended.value.outcome, served.refusals) == (outcome, refusals)
