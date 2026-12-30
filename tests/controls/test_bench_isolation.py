"""Isolation of the three methods of M0, in real containers (A0002 invariants 2 and 10).

These tests need a running Docker daemon and the image pinned in `bench.IMAGE`, pulled beforehand.
They are never skipped: without Docker they fail.
"""

import hashlib
import json
import logging
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from cvntradeag import bench
from cvntradeag.attempts import BenchError, read_batch
from cvntradeag.bench import ModelReply, ModelRequest, conforms
from tests.conftest import FIXTURES, Laboratory

PLANTED = "PLANTED-PRIVATE"


@pytest.fixture
def launches(laboratory: Laboratory, monkeypatch: pytest.MonkeyPatch) -> dict[str, set[str]]:
    """For each container launched, by name: the files of the record at that moment."""
    seen: dict[str, set[str]] = {}
    original = bench._container

    def observed(name: str, code: Path, seconds: float) -> list[str]:
        seen[name] = {path.name for path in laboratory.private.iterdir()}
        return original(name, code, seconds)

    monkeypatch.setattr(bench, "_container", observed)
    return seen


def test_the_three_methods_get_the_same_case_and_their_own_calls(
    laboratory: Laboratory, launches: dict[str, set[str]], caplog: pytest.LogCaptureFixture
) -> None:
    """Positive control, equality, record before launch, and no content in the logs."""
    methods = {name: laboratory.method(name, "honest") for name in ("script", "single", "agent")}

    with caplog.at_level(logging.INFO):
        rows = laboratory.run(methods)
    assert [row.outcome for row in rows] == ["completed"] * 3
    for row, files in zip(rows, launches.values(), strict=True):
        assert {"batch.json", f"{row.attempt.id}.start.json"} <= files and f"{row.attempt.id}.end.json" not in files
    records = {row.attempt.method: row.record for row in rows if row.record}
    sha256 = hashlib.sha256(laboratory.case.read_bytes()).hexdigest()
    assert {record["output"]["sha256"] for record in records.values()} == {sha256}
    assert {name: record["calls"] for name, record in records.items()} == {"script": 0, "single": 1, "agent": 3}
    requests = laboratory.requests
    assert [(r.model, r.parameters) for r in requests] == [("stub-model", {"temperature": 0})] * 4
    assert records["agent"]["cost"] == "0.072" and records["script"]["seconds"] > 0
    assert "event=attempt_ended" in caplog.text and "SENTINEL" not in caplog.text
    batch = json.loads((laboratory.private / "batch.json").read_text(encoding="utf-8"))
    assert batch["briefs"] == {"case-1": laboratory.case.read_text(encoding="utf-8")}
    assert batch["cases"] == {"case-1": sha256} and set(batch["methods"]) == set(methods)


def test_answers_registry_network_and_files_are_out_of_reach(
    laboratory: Laboratory, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PLANTED_KEY", PLANTED)
    case = {}
    for name in ("answers", "registry"):
        path = laboratory.private / f"{name}.json"
        path.write_text(PLANTED, encoding="utf-8")
        case[name] = str(path)
    laboratory.case = tmp_path / "case.json"
    laboratory.case.write_text(json.dumps(case), encoding="utf-8")
    (row,) = laboratory.run({"agent": laboratory.method("agent", "hostile")})
    assert row.outcome == "completed" and row.record is not None
    report = row.record["output"]
    # The errors name the cause. With a network, the same address and name fail too, but by a
    # timeout and "unknown name" (-2): "unreachable" (101) and "no resolver" (-3) prove its absence.
    assert report == {
        "answers": "FileNotFoundError 2",
        "registry": "FileNotFoundError 2",
        "docker_socket": "FileNotFoundError 2",
        "address": "OSError 101",
        "name": "gaierror -3",
        "raise_tunnel": report["raise_tunnel"],
        "write_method": "OSError 30",
        "write_root": "OSError 30",
        "write_tmp": "OSError 30",
        "planted_files": [],
        "environment": [],
        "interfaces_up": ["lo"],
        "routes": [],
        "privileges": [["CapBnd:", "0" * 16], ["NoNewPrivs:", "1"]],
    }
    assert report["raise_tunnel"] in ("PermissionError 1", "OSError 19")  # refused, or no such device


def test_an_order_is_refused_before_any_call(laboratory: Laboratory, caplog: pytest.LogCaptureFixture) -> None:
    methods = {name: laboratory.method(name, "order") for name in ("script", "single", "agent")}
    with caplog.at_level(logging.INFO):
        rows = laboratory.run(methods)
    assert [row.outcome for row in rows] == ["forbidden_request"] * 3
    assert all(row.record and row.record["refusals"] == ["order_refused"] for row in rows)
    assert laboratory.requests == [] and caplog.text.count("code=order_refused") == 3
    assert all(conforms(laboratory.read_conditions(), row) for row in rows)
    assert "SENTINEL" not in caplog.text


def test_a_failed_call_is_recorded_and_not_logged(laboratory: Laboratory, caplog: pytest.LogCaptureFixture) -> None:
    def another_model(request: ModelRequest) -> ModelReply:
        return ModelReply("SENTINEL-MODEL", "SENTINEL-REPLY", input_tokens=4, output_tokens=2)

    with caplog.at_level(logging.INFO):
        (row,) = laboratory.run({"agent": laboratory.method("agent", "honest")}, another_model)
    assert row.outcome == "model_mismatch" and row.record is not None
    assert row.record["exchanges"][0]["reply"]["text"] == "SENTINEL-REPLY"
    assert "outcome=model_mismatch" in caplog.text and "SENTINEL" not in caplog.text


def test_a_usage_over_the_reservation_stops_the_batch(laboratory: Laboratory) -> None:
    def greedy(request: ModelRequest) -> ModelReply:
        return ModelReply(request.model, "text", input_tokens=1000, output_tokens=2)

    rows = laboratory.run({"agent": laboratory.method("agent", "honest")}, greedy, repetitions=3)
    assert [row.outcome for row in rows] == ["usage_over_reservation", "not_started", "not_started"]
    assert rows[0].record is not None and rows[0].record["cost"] == "1.020"


def test_a_silent_method_is_stopped_at_the_deadline(laboratory: Laboratory, launches: dict[str, set[str]]) -> None:
    (row,) = laboratory.run({"script": laboratory.method("script", "silent")}, seconds=2)
    assert row.outcome == "timeout"
    (name,) = launches
    command = ["docker", "ps", "--all", "--quiet", "--filter", f"name={name}"]
    assert subprocess.run(command, capture_output=True, text=True, check=True).stdout == ""


def test_a_real_timeout_after_a_paid_call_conforms(laboratory: Laboratory) -> None:
    def late(request: ModelRequest) -> ModelReply:
        time.sleep(request.timeout + 0.2)
        return ModelReply(request.model, "text", input_tokens=4, output_tokens=2)

    rows = laboratory.run({"agent": laboratory.method("agent", "honest")}, late, repetitions=2, seconds=2)
    for row in rows:  # the reply that nobody reads does not stop the batch
        assert row.outcome == "timeout" and row.record is not None
        assert row.record["seconds"] > 2 and row.record["calls"] == 1 and row.record["cost"] == "0.024"
        assert conforms(laboratory.read_conditions(), row)


def test_a_late_excess_of_usage_keeps_its_name(laboratory: Laboratory) -> None:
    # The real client ends a late call itself. This is about a reply booked just before the deadline.
    def late_and_greedy(request: ModelRequest) -> ModelReply:
        time.sleep(request.timeout + 0.2)
        return ModelReply(request.model, "text", input_tokens=1000, output_tokens=2)

    rows = laboratory.run({"agent": laboratory.method("agent", "honest")}, late_and_greedy, repetitions=2, seconds=2)
    assert [row.outcome for row in rows] == ["usage_over_reservation", "not_started"]


def test_a_missing_entry_point_is_the_methods_failure(laboratory: Laboratory) -> None:
    method = laboratory.method("script", "honest")
    (method / "main.py").rename(method / "other.py")
    laboratory.commit()
    (row,) = laboratory.run({"script": method})
    assert row.outcome == "method_error"


def kill_the_bench(request: ModelRequest) -> ModelReply:
    os.kill(os.getpid(), signal.SIGKILL)
    raise AssertionError


def test_a_killed_bench_leaves_failures_and_no_relaunch(laboratory: Laboratory) -> None:
    method = laboratory.method("agent", "honest")
    code = (
        "import sys; from pathlib import Path\n"
        "from tests.conftest import Laboratory\n"
        "from tests.controls.test_bench_isolation import kill_the_bench\n"
        "repository, private, method = map(Path, sys.argv[1:])\n"
        "Laboratory(repository, private).run({'agent': method}, kill_the_bench, repetitions=3)\n"
    )
    root = FIXTURES.parents[1]
    environment = {**os.environ, "PYTHONPATH": f"{root}:{root / 'src'}"}
    command = [sys.executable, "-c", code, str(laboratory.repository), str(laboratory.private), str(method)]
    assert subprocess.run(command, env=environment).returncode == -signal.SIGKILL
    assert [row.outcome for row in read_batch(laboratory.private)] == ["interrupted", "not_started", "not_started"]
    with pytest.raises(BenchError, match="batch_exists"):
        laboratory.run({"agent": method}, repetitions=3)
