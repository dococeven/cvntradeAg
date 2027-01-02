"""The commands of M1b, offline: a throw-away repository, a scripted model and, but for one test, no container."""

import json
import logging
import os
import shutil
import signal
from collections.abc import Callable
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import bench, m0, m1b
from cvntradeag.attempts import BenchError, read_batch
from cvntradeag.bench import Client, ModelError, ModelReply, ModelRequest
from cvntradeag.contribution import METHODS, project_cost
from cvntradeag.worlds import HYPOTHESES, World
from tests.benchmark import as_reply, find_hypotheses, solve_in_process
from tests.conftest import git

TRIAL = m1b.make_worlds("trial", "")
CHECK_FIRST_TRIAL = m1b.check_first_trial
SMALL = {"broad": 2, "local": 2, "weak": 1, "none": 1}


def refusal(action: Callable[[], object]) -> str | None:
    try:
        action()
    except BenchError as error:
        return error.code
    return None


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The code of M1b on a merged commit, with its remote beside it. Nothing is asked about the first trial."""
    folder, source = tmp_path / "repository", m0.REPOSITORY / "src" / "cvntradeag"
    for name in m1b.FROZEN:
        (folder / "src" / "cvntradeag" / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source / name, folder / "src" / "cvntradeag" / name)
    git(folder, "init", "-q", "-b", "main")
    git(folder, "add", "-A")
    git(folder, "commit", "-q", "-m", "merged")
    git(tmp_path, "clone", "-q", "--bare", str(folder), "remote")
    git(folder, "remote", "add", "origin", str(tmp_path / "remote"))
    monkeypatch.setattr(m1b, "REPOSITORY", folder)
    monkeypatch.setattr(m1b, "ROOT", tmp_path / "private" / "m1b")
    monkeypatch.setattr(m1b, "check_first_trial", lambda: None)
    monkeypatch.setattr(m1b, "RUN_WORLDS", SMALL)
    monkeypatch.setattr(shutil, "which", lambda name: None)  # nothing keeps this computer awake
    return folder


@pytest.fixture
def no_container(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bench, "_run", solve_in_process)


def answering(worlds: dict[str, World], right: int, output_tokens: int = 50) -> Client:
    """Right about the first `right` worlds, wrong about the others. It also serves the measurement."""
    texts = {}
    for number, world in enumerate(worlds.values()):
        good = find_hypotheses(world, "PROMOTE", True, True) if number < right else []
        others = [one for one in HYPOTHESES if one.signal != world.signal]
        assert good or number >= right
        texts[json.dumps(json.loads(world.brief())["older_sample"], separators=(",", ":"))] = as_reply(
            *(good[:1] or others[:4])
        )

    def call(request: ModelRequest) -> ModelReply:
        if request.max_output_tokens == 16:
            return ModelReply(m0.MODEL, "", len(request.prompt.encode()) // 3 + 8, 1)
        (text,) = [text for sample, text in texts.items() if sample in request.prompt]
        return ModelReply(m0.MODEL, text, input_tokens=1000, output_tokens=output_tokens, stop="end_turn")

    return call


@pytest.fixture(scope="module")
def good() -> Client:
    return answering(CONFIRMED, 5)


# The worlds of the trial whose effect this judge can confirm come first: the scripted model is right about five.
CONFIRMED = dict(sorted(TRIAL.items(), key=lambda item: not find_hypotheses(item[1], "PROMOTE", True, True)))


def no_call(request: ModelRequest) -> ModelReply:
    raise AssertionError


def events(caplog: pytest.LogCaptureFixture, name: str) -> list[str]:
    return [line for line in caplog.messages if line.startswith(f"event={name} ")]


def folder_of(name: str) -> Path:
    return m1b.ROOT / name.partition("-")[0] / name


def forget(folder: Path, *names: str) -> None:
    """As if these attempts, the last ones, had never started."""
    for name in names:
        for part in ("start", "end"):
            (folder / f"{name}.{part}.json").unlink()
    journal = m1b._journal(folder)
    left = journal.read_text(encoding="utf-8").split()
    assert tuple(left[len(left) - len(names) :]) == names
    journal.write_text("".join(f"{name}\n" for name in left[: len(left) - len(names)]), encoding="utf-8")


def lose(folder: Path, name: str) -> None:
    for part in ("start", "end"):
        (folder / f"{name}.{part}.json").unlink()


def make_first_trial(client: Client, monkeypatch: pytest.MonkeyPatch) -> Decimal:
    """A complete trial under the earlier rules: no reason for the end of a reply, no journal. Gives its cost."""
    m1b.trial(client)
    folder, envelope = folder_of("trial-1"), m1b.ROOT / "trial"
    folder_of("trial-2").rename(folder)
    m1b._journal(folder_of("trial-2")).unlink()
    for path in folder.glob("*.end.json"):
        rewrite(path, lambda record: [one["reply"].pop("stop") for one in record["exchanges"]])
    rows = read_batch(folder)
    billed = {
        method: sum((Decimal((one.record or {})["cost"]) for one in rows if one.attempt.method == method), Decimal(0))
        for method in METHODS
    }
    measured = m0.read_json(envelope / "measurement-1" / "measurement.end.json")["cost"]
    commit = m0.read_json(folder / "batch.json")["commit"]
    first = {"commit": commit, "measurement": measured, "billed": {name: m1b._usd(x) for name, x in billed.items()}}
    monkeypatch.setattr(m1b, "FIRST_TRIAL", first)
    monkeypatch.setattr(m1b, "check_first_trial", CHECK_FIRST_TRIAL)
    return sum(billed.values(), Decimal(measured))


def merge(repository: Path) -> None:
    git(repository, "commit", "-q", "--allow-empty", "-m", "another")
    git(repository.parent / "remote", "fetch", "-q", str(repository), "main:main")


def test_the_limits_are_those_of_the_plan() -> None:
    limits = m1b.limits()
    assert (limits.calls, limits.input_tokens, limits.output_tokens, limits.seconds) == (4, 60_000, 32_000, 600)
    assert limits.highest_cost == Decimal("0.88") and m1b.BUDGETS == {"trial": 10, "run": 50}
    assert m1b.RUN_WORLDS == {"broad": 16, "local": 32, "weak": 6, "none": 6}
    assert len(m1b.assign("run", [str(n) for n in range(60)])) == 180
    methods = [one.method for one in m1b.assign("trial", list(TRIAL))]
    assert [methods.count(name) for name in METHODS] == [6, 18, 3]
    assert m1b.ROOT.parts[-2:] == (".cvntradeag", "m1b")  # a folder denied to the assistant


@pytest.mark.usefixtures("repository", "no_container")
def test_a_trial_then_the_run(good: Client, repository: Path, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        assert refusal(lambda: m1b.run(no_call)) == "trial_not_accepted"
        m1b.trial(good)
        assert caplog.messages[-1] == "event=trial_read reading=accepted"
        assert events(caplog, "trial_counted")[0].split()[3] == "found=5"
        assert refusal(lambda: m1b.trial(no_call)) == "trial_accepted"
        commit = git(repository, "rev-parse", "HEAD")
        drawn = m1b.make_worlds("run", commit)
        m1b.run(answering(drawn, 0))
        assert caplog.messages[-1] == "event=run_read reading=single_call"
        assert refusal(lambda: m1b.run(no_call)) == "run_exists"
        first = [line for line in caplog.messages if line.startswith("event=methods_compared")]
        assert m1b.main(["score", "run-1"]) == 0
    assert events(caplog, "methods_compared") == first * 2 and len(first) == 3
    rows = read_batch(folder_of("run-1"))
    assert len(rows) == 18 and all(row.outcome == "completed" for row in rows)
    assert len(events(caplog, "script_counted")) == 4 and len(events(caplog, "false_promotions_counted")) == 6
    assert events(caplog, "run_projected")[0].endswith("limit=50")
    described = events(caplog, "attempts_described")
    assert len(described) == 24 and described[:12] == described[12:]  # by method and kind of world, twice
    assert " method=agent kind=broad calls=8 " in described[8] and " billed=0.0" in described[8]
    ended = events(caplog, "attempt_ended")
    assert ended and not any("calls=" in line or "seconds=" in line for line in ended)
    said = " ".join(events(caplog, "trial_others_counted") + events(caplog, "trial_counted"))
    assert "agent" not in said and "S1" not in caplog.text and "proposals" not in caplog.text


@pytest.mark.usefixtures("no_container")
def test_the_worlds_of_the_run_come_from_the_merged_commit(repository: Path, good: Client) -> None:
    m1b.trial(good)
    first = git(repository, "rev-parse", "HEAD")
    git(repository, "commit", "-q", "--allow-empty", "-m", "not merged")
    assert refusal(lambda: m1b.run(no_call)) == "commit_not_merged"
    merge(repository)
    commit = git(repository, "rev-parse", "HEAD")
    worlds = {name: world.brief() for name, world in m1b.make_worlds("run", commit).items()}
    assert worlds != {name: world.brief() for name, world in m1b.make_worlds("run", first).items()}
    m1b.run(answering(m1b.make_worlds("run", commit), 0))
    batch = json.loads((folder_of("run-1") / "batch.json").read_text(encoding="utf-8"))
    assert batch["briefs"] == worlds and batch["commit"] == commit


@pytest.mark.usefixtures("no_container")
@pytest.mark.parametrize("name", m1b.FROZEN)
def test_a_change_of_what_is_frozen_stops_the_run(repository: Path, good: Client, name: str) -> None:
    m1b.trial(good)
    path = repository / "src" / "cvntradeag" / name
    path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert refusal(lambda: m1b.run(no_call)) == "repository_not_clean"
    git(repository, "add", "-A")
    merge(repository)
    assert refusal(lambda: m1b.run(no_call)) == "frozen_content_changed"
    assert refusal(lambda: m1b.trial(no_call)) == "trial_accepted"  # there is no third one


@pytest.mark.usefixtures("repository", "no_container")
@pytest.mark.parametrize(("right", "reading"), [(0, "too_hard"), (11, "too_easy")])
def test_a_trial_that_says_stop_is_final(right: int, reading: str) -> None:
    m1b.trial(answering(CONFIRMED, right))
    assert refusal(lambda: m1b.trial(no_call)) == f"trial_{reading}"
    assert refusal(lambda: m1b.run(no_call)) == "trial_not_accepted"


def failing(client: Client, times: int) -> Client:
    """The provider fails at the first calls that are not of the measurement."""
    left = [times]

    def call(request: ModelRequest) -> ModelReply:
        if request.max_output_tokens != 16 and left[0]:
            left[0] -= 1
            raise ModelError
        return client(request)

    return call


@pytest.mark.usefixtures("repository", "no_container")
def test_the_second_trial_must_fit_and_is_the_last(good: Client, monkeypatch: pytest.MonkeyPatch) -> None:
    """Four unknown bills: this trial is undetermined, and nothing follows it."""
    spent = make_first_trial(good, monkeypatch)
    monkeypatch.setitem(m1b.BUDGETS, "trial", spent + Decimal("4.99"))
    assert refusal(lambda: m1b.trial(no_call)) == "budget_exceeded"
    monkeypatch.setattr(m1b, "TRIAL_COST", spent / 2)  # at least as much as the first one
    monkeypatch.setitem(m1b.BUDGETS, "trial", spent * Decimal("1.99"))
    assert refusal(lambda: m1b.trial(no_call)) == "budget_exceeded"
    monkeypatch.setattr(m1b, "TRIAL_COST", Decimal(5))
    monkeypatch.setitem(m1b.BUDGETS, "trial", spent + 5)
    m1b.trial(failing(answering(CONFIRMED, 1), 4))
    assert m1b._read_spent(m1b.ROOT / "trial") > spent + Decimal("3.52")
    monkeypatch.setitem(m1b.BUDGETS, "trial", Decimal(1000))
    assert refusal(lambda: m1b.trial(no_call)) == "trial_undetermined"


@pytest.mark.usefixtures("repository", "no_container")
def test_a_stop_waits_for_the_attempt_then_the_batch_goes_on(good: Client, caplog: pytest.LogCaptureFixture) -> None:
    calls: list[str] = []
    handler = signal.getsignal(signal.SIGINT)

    def stopping(request: ModelRequest) -> ModelReply:
        if request.max_output_tokens != 16:
            calls.append(request.prompt)
            if len(calls) == 2:
                os.kill(os.getpid(), signal.SIGINT)
        return good(request)

    assert refusal(lambda: m1b.trial(stopping)) == "stop_requested"
    folder = folder_of("trial-2")
    before = {path.name: path.read_bytes() for path in folder.iterdir()}
    done = [row.attempt.id for row in read_batch(folder) if row.outcome == "completed"]
    assert len(done) == 2 and not any(row.outcome == "interrupted" for row in read_batch(folder))
    assert signal.getsignal(signal.SIGINT) is handler
    with caplog.at_level(logging.INFO):
        m1b.trial(good)
    assert caplog.messages[-1] == "event=trial_read reading=accepted"
    started = [line.split("attempt=")[1] for line in events(caplog, "attempt_started")]
    assert len(started) == 25 and not set(started) & set(done)
    assert all((folder / name).read_bytes() == content for name, content in before.items())
    assert not (m1b.ROOT / "trial" / "measurement-2").exists()


@pytest.mark.usefixtures("no_container")
def test_a_stopped_batch_goes_on_from_its_own_commit_only(repository: Path, good: Client) -> None:
    m1b.trial(good)
    batch = folder_of("trial-2")
    forget(batch, "world-18.independent.1")
    git(repository, "commit", "-q", "--allow-empty", "-m", "another")
    assert refusal(lambda: m1b.launch("trial", batch, no_call)) == "batch_changed"


@pytest.mark.usefixtures("repository", "no_container")
def test_nothing_more_is_paid_once_the_evidence_is_lost(good: Client) -> None:
    m1b.trial(good)
    m1b.run(answering(m1b.make_worlds("run", git(m1b.REPOSITORY, "rev-parse", "HEAD")), 0))
    forget(folder_of("run-1"), "world-06.agent.1")
    (folder_of("run-1") / "world-01.single.1.end.json").unlink()  # interrupted
    assert refusal(lambda: m1b.run(no_call)) == "evidence_lost"
    forget(folder_of("trial-2"), "world-18.independent.1")
    (folder_of("trial-2") / "world-02.independent.1.end.json").write_text("{", encoding="utf-8")
    assert refusal(lambda: m1b.launch("trial", folder_of("trial-2"), no_call)) == "evidence_lost"


@pytest.mark.usefixtures("repository", "no_container")
@pytest.mark.parametrize("name", ["world-01.single.1", "world-09.independent.1", "world-18.independent.1"])
def test_an_attempt_whose_files_are_lost_is_never_paid_again(good: Client, name: str) -> None:
    """The first one, one in the middle, and the last one of a batch that was complete."""
    m1b.trial(good)
    folder, before = folder_of("trial-2"), m1b._read_spent(m1b.ROOT / "trial")
    lose(folder, name)
    assert refusal(lambda: m1b.launch("trial", folder, no_call)) == "evidence_lost"
    spent = m1b._read_spent(m1b.ROOT / "trial")
    assert before + Decimal("0.8") < spent <= before + Decimal("0.88")  # its bill is lost with it
    assert refusal(lambda: m1b.trial(no_call)) == "trial_undetermined"  # never the same batch again
    shutil.rmtree(folder)
    assert refusal(lambda: m1b.launch("trial", folder, no_call)) == "evidence_lost"
    assert refusal(lambda: m1b.trial(no_call)) == "budget_exceeded"  # 27 lost attempts, at their full allowance
    assert m1b._read_spent(m1b.ROOT / "trial") > 27 * Decimal("0.88")


@pytest.mark.usefixtures("no_container")
def test_the_first_trial_counts_in_the_budget_and_proves_nothing(
    good: Client, repository: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = make_first_trial(good, monkeypatch)
    source = repository / "src" / "cvntradeag" / "research" / "main.py"
    source.write_text(source.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    git(repository, "commit", "-q", "-a", "-m", "corrected")
    merge(repository)
    assert refusal(lambda: m1b.run(no_call)) == "trial_not_accepted"
    assert refusal(lambda: m1b.score(folder_of("trial-1"))) == "reader_changed"
    assert 0 < m1b._read_spent(m1b.ROOT / "trial") == before < 1
    m1b.trial(good)
    assert (folder_of("trial-2") / "batch.json").exists() and refusal(m1b.check_launch) is None
    assert before < m1b._read_spent(m1b.ROOT / "trial") < 2 * before + Decimal("0.01")


def rewrite(path: Path, change: Callable[[Any], object]) -> None:
    content = json.loads(path.read_text(encoding="utf-8"))
    change(content)
    path.write_text(json.dumps(content), encoding="utf-8")


def lower_bill(record: dict[str, Any]) -> None:
    """Consistent in itself, and not what was paid."""
    record["exchanges"][0]["reply"]["input_tokens"] -= 500
    record["input_tokens"] -= 500
    record["cost"] = str(m1b.limits().price(record["input_tokens"], record["output_tokens"]))


LAST = "world-18.independent.1"
LOSSES: dict[str, Callable[[Path], object]] = {
    "last pair": lambda envelope: lose(envelope / "trial-1", LAST),
    "first pair": lambda envelope: lose(envelope / "trial-1", "world-01.single.1"),
    "one end": lambda envelope: (envelope / "trial-1" / f"{LAST}.end.json").unlink(),
    "folder": lambda envelope: shutil.rmtree(envelope / "trial-1"),
    "assignment": lambda envelope: (envelope / "trial-1" / "batch.json").unlink(),
    "shorter assignment": lambda envelope: rewrite(
        envelope / "trial-1" / "batch.json", lambda batch: batch["attempts"].pop()
    ),
    "another commit": lambda envelope: rewrite(
        envelope / "trial-1" / "batch.json", lambda batch: batch.update(commit="0" * 40)
    ),
    "another bill": lambda envelope: rewrite(envelope / "trial-1" / f"{LAST}.end.json", lower_bill),
    "same bills, another order": lambda envelope: rewrite(
        envelope / "trial-1" / "batch.json", lambda batch: batch["attempts"].reverse()
    ),
    "same bills, an impossible reservation": lambda envelope: rewrite(
        envelope / "trial-1" / f"{LAST}.end.json",
        lambda record: record["exchanges"][0].update(max_output_tokens=99_999),
    ),
    "measurement": lambda envelope: shutil.rmtree(envelope / "measurement-1"),
}


@pytest.mark.usefixtures("repository", "no_container")
def test_nothing_is_paid_once_the_first_trial_is_not_whole(good: Client, monkeypatch: pytest.MonkeyPatch) -> None:
    """Session `099eaf1c`, B2. It has no journal: only what is known of it tells that something is missing."""
    make_first_trial(good, monkeypatch)
    envelope = m1b.ROOT / "trial"
    kept = shutil.copytree(envelope, m1b.ROOT.parent / "kept")
    for name, change in LOSSES.items():
        change(envelope)
        before = sorted(envelope.iterdir())
        assert refusal(lambda: m1b.trial(no_call)) == "first_trial_lost", name
        assert refusal(lambda: m1b.launch("run", m1b.ROOT / "run" / "run-1", no_call)) == "first_trial_lost", name
        assert sorted(envelope.iterdir()) == before
        shutil.rmtree(envelope)
        shutil.copytree(kept, envelope)
    calls: list[ModelRequest] = []

    def losing(request: ModelRequest) -> ModelReply:
        calls.append(request)
        if request.max_output_tokens != 16 and (envelope / "trial-1").exists():
            shutil.rmtree(envelope / "trial-1")
        return good(request)

    assert refusal(lambda: m1b.trial(losing)) == "first_trial_lost"
    assert sum(one.max_output_tokens != 16 for one in calls) == 1  # lost during the second trial, which stops


def test_the_first_trial_is_the_published_one() -> None:
    """As the Story records it: 2.77 USD, measurement included."""
    known = m1b.FIRST_TRIAL
    assert isinstance(known["billed"], dict) and isinstance(known["measurement"], str)
    assert f"{sum(map(Decimal, known['billed'].values())) + Decimal(known['measurement']):.2f}" == "2.77"


@pytest.mark.usefixtures("repository", "no_container")
def test_nothing_is_paid_without_the_image(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bench, "IMAGE", "example.invalid/absent")
    assert refusal(lambda: m1b.trial(no_call)) == "image_unavailable"
    assert not list((m1b.ROOT / "trial").iterdir())


@pytest.mark.usefixtures("repository", "no_container")
@pytest.mark.parametrize(("failures", "code"), [(3, None), (4, "too_many_unknown_bills")])
def test_three_unknown_bills_are_tolerated_and_counted_once(
    good: Client, caplog: pytest.LogCaptureFixture, failures: int, code: str | None
) -> None:
    m1b.trial(good)
    drawn = m1b.make_worlds("run", git(m1b.REPOSITORY, "rev-parse", "HEAD"))
    with caplog.at_level(logging.INFO):
        assert refusal(lambda: m1b.run(failing(answering(drawn, 0), failures))) == code
    spent = m0.read_spent(m1b.ROOT / "run")
    assert spent.imputed == failures * Decimal("0.88") and m0.read_spent(m1b.ROOT / "run") == spent
    started = [row for row in read_batch(folder_of("run-1")) if row.outcome != "not_started"]
    assert len(started) == (18 if code is None else 4)
    if code is None:
        assert caplog.messages[-1] == "event=run_read reading=single_call"
        costs = events(caplog, "costs_computed")[-3:]
        assert [line.split()[-1] for line in costs] == ["unknown_bills=1"] * 3
        assert all("counted=0.8800" in line for line in costs)


@pytest.mark.usefixtures("repository", "no_container")
def test_the_run_has_its_own_envelope(
    good: Client, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """0.20 of measurement and 0.88 for the next attempt must fit; what the trials cost does not count."""
    m1b.trial(good)
    monkeypatch.setitem(m1b.BUDGETS, "run", Decimal("1.07"))
    monkeypatch.setattr(m1b, "check_launch", lambda: None)
    assert refusal(lambda: m1b.run(no_call)) == "budget_exceeded"
    monkeypatch.setitem(m1b.BUDGETS, "run", Decimal("1.08"))
    drawn = m1b.make_worlds("run", git(m1b.REPOSITORY, "rev-parse", "HEAD"))
    with caplog.at_level(logging.INFO):
        m1b.run(answering(drawn, 0, output_tokens=8000))
    assert "event=batch_stopped code=budget_exhausted" in caplog.messages
    assert caplog.messages[-1] == "event=run_read reading=unusable"
    assert m1b._read_spent(m1b.ROOT / "run") <= Decimal("1.08")


@pytest.mark.usefixtures("repository", "no_container")
@pytest.mark.parametrize(("limit", "code"), [("equal", None), ("below", "projection_over_budget")])
def test_the_projection_may_equal_the_budget(
    good: Client, monkeypatch: pytest.MonkeyPatch, limit: str, code: str | None
) -> None:
    m1b.trial(good)
    results = m1b.read_results(*m1b.read_folder(folder_of("trial-2")))
    cost = project_cost(results, 6, m0.MEASUREMENT_COST)
    monkeypatch.setitem(m1b.BUDGETS, "run", cost if limit == "equal" else cost - Fraction(1, 100))
    assert refusal(m1b.check_launch) == code


def test_a_record_of_other_worlds_is_refused(
    repository: Path, no_container: None, good: Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    m1b.trial(good)
    monkeypatch.setattr(m1b, "TRIAL_WORLDS", {"broad": 12, "local": 6})
    assert refusal(lambda: m1b.score(folder_of("trial-2"))) == "batch_changed"


def test_the_command_says_no_path(repository: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        assert m1b.main(["trial", "--key", str(tmp_path / "SENTINEL")]) == 2
        assert m1b.main(["score", "trial-2"]) == 2
    assert caplog.messages == ["event=m1b_refused code=FileNotFoundError"] * 2
    assert repository.exists() and not m1b.ROOT.exists()


def test_the_measurement_holds_for_the_longest_prompt(repository: Path) -> None:
    sent: list[ModelRequest] = []

    def call(request: ModelRequest) -> ModelReply:
        sent.append(request)
        return ModelReply(m0.MODEL, "", 1, 1)

    root = repository.parent / "measures"
    root.mkdir()
    longest = m1b.longest_prompt(TRIAL)
    m0.measure(root, call, longest)
    assert longest in [request.prompt for request in sent] and longest.count("Round ") == 3
    highest = sum(2 * len(r.prompt.encode()) + 19 for r in sent) * m0.INPUT_PRICE + len(sent) * 16 * m0.OUTPUT_PRICE
    assert highest < m0.MEASUREMENT_COST


def test_the_three_methods_in_their_containers(
    repository: Path, good: Client, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """The real bench, with the same scripted model as above: the same records, and nothing in the logs."""
    monkeypatch.setattr(m1b, "TRIAL_WORLDS", {"broad": 2, "local": 1})
    monkeypatch.setattr(m1b, "AGENT_ON", (1, 2))
    drawn = m1b.make_worlds("trial", "")
    client = answering(drawn, 0)
    with caplog.at_level(logging.INFO):
        m1b.trial(client)
    rows = {row.attempt.id: row for row in read_batch(folder_of("trial-2"))}
    assert {row.outcome for row in rows.values()} == {"completed"}
    monkeypatch.setattr(bench, "_run", solve_in_process)
    monkeypatch.setattr(m1b, "ROOT", m1b.ROOT.parent / "again")
    m1b.trial(client)
    for row in read_batch(folder_of("trial-2")):
        again, real = dict(row.record or {}), dict(rows[row.attempt.id].record or {})
        assert real and again | {"seconds": 0} == real | {"seconds": 0}
    assert "older_sample" not in caplog.text and "PROMOTE" not in caplog.text
