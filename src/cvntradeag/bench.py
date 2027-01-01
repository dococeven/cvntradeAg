"""Isolated bench of M0 and M1b: runs a method in a container without network, under common ceilings.

A method sees its name and one case, on its standard input, and its own committed code. Its only way out is a
line of JSON to this module, which accepts `model` and `result`, and `trial` when the attempt has a judge.
"""

import hashlib
import io
import json
import math
import os
import re
import subprocess
import tarfile
import tempfile
import threading
import time
import uuid
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from itertools import product
from pathlib import Path
from typing import IO, Any, Protocol

from cvntradeag.attempts import (
    COMPLETED,
    Attempt,
    BenchError,
    Row,
    check_same_batch,
    create_batch,
    end_attempt,
    is_booked,
    read_batch,
    start_attempt,
)
from cvntradeag.log import log_event

IMAGE = "python:3.14.11-slim-trixie@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0"
MAX_LINE = 1024 * 1024
# Calls that define a method; the last two have the ceiling of the batch.
METHOD_CALLS = {"script": 0, "single": 1, "independent": None, "agent": None}
OVER_RESERVATION = "usage_over_reservation"
CASE_ID = re.compile(r"[a-z0-9][a-z0-9-]*")


@dataclass(frozen=True)
class Limits:
    """Ceilings of a batch, the same for every method. The cost ceiling follows from tokens and prices."""

    seconds: float
    calls: int
    input_tokens: int
    output_tokens: int
    tokens_per_byte: int  # input tokens reserved for each byte of a prompt
    overhead_tokens: int  # fixed input tokens per call, on top of the prompt
    input_price: Decimal  # per token
    output_price: Decimal

    def __post_init__(self) -> None:
        if not all(math.isfinite(value) for value in (self.seconds, self.input_price, self.output_price)):
            raise BenchError("limits_invalid")
        if min(self.seconds, self.calls, self.input_tokens, self.output_tokens, self.tokens_per_byte) <= 0:
            raise BenchError("limits_invalid")
        if self.overhead_tokens < 0 or min(self.input_price, self.output_price) < 0:
            raise BenchError("limits_invalid")

    @property
    def highest_cost(self) -> Decimal:
        """Of one attempt whose calls stay within their reservations."""
        return self.price(self.input_tokens, self.output_tokens)

    def price(self, sent: int, received: int) -> Decimal:
        return sent * self.input_price + received * self.output_price


@dataclass(frozen=True)
class ModelRequest:
    model: str
    parameters: Mapping[str, Any]
    prompt: str
    max_output_tokens: int
    timeout: float  # seconds left; the client must respect it


CUT = ("max_tokens", "model_context_window_exceeded")  # the provider stopped the reply before its end
STOPS = ("end_turn", "refusal", *CUT)  # every reason that a request without a tool or a stop sequence can receive


@dataclass(frozen=True)
class ModelReply:
    model: str
    text: str
    input_tokens: int | None  # None: the provider reported no usage
    output_tokens: int | None
    stop: str | None = None  # why the reply ended, in the words of the provider


class ModelError(Exception):
    """The only failure a client may raise for a call that did not succeed."""


class UnusableReply(ModelError):
    """A whole reply came, and nothing in it can be used: it is not a request without an answer."""


Client = Callable[[ModelRequest], ModelReply]


@dataclass(frozen=True)
class Model:
    name: str
    parameters: Mapping[str, Any]
    client: Client


def allowed_calls(method: str, limits: Limits) -> int:
    calls = METHOD_CALLS[method]
    return limits.calls if calls is None else calls


def reserve(prompt: str, limits: Limits) -> int:
    """Input tokens reserved for a call: an estimate, checked on the chosen model by the measurement of `m0 run`."""
    return len(prompt.encode(errors="surrogatepass")) * limits.tokens_per_byte + limits.overhead_tokens


class Judge(Protocol):
    """Answers the trials of one attempt, outside its container (M1b). The bench knows nothing of what it judges."""

    def answer(self, proposals: Any) -> dict[str, Any] | None: ...  # None: malformed

    def record(self) -> dict[str, Any]: ...


class AttemptEnded(Exception):
    def __init__(self, outcome: str) -> None:
        super().__init__(outcome)
        self.outcome = outcome


@dataclass
class Broker:
    """Holds the ceilings of one attempt: reserves the worst case before a call, books the usage after it."""

    model: Model
    limits: Limits
    max_calls: int
    deadline: float  # time.monotonic()
    judge: Judge | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    cost_known: bool = True
    refusals: list[str] = field(default_factory=list)
    exchanges: list[dict[str, Any]] = field(default_factory=list)

    @property
    def calls(self) -> int:
        return len(self.exchanges)

    def ask(self, prompt: str, max_output_tokens: int) -> dict[str, Any]:
        reserved = reserve(prompt, self.limits)
        if (
            self.calls >= self.max_calls
            or self.input_tokens + reserved > self.limits.input_tokens
            or self.output_tokens + max_output_tokens > self.limits.output_tokens
        ):
            self.refusals.append("limit_exceeded")
            return {"type": "refused", "code": "limit_exceeded"}
        left = self.deadline - time.monotonic()
        if left <= 0:
            raise AttemptEnded("timeout")
        exchange: dict[str, Any] = {"prompt": prompt, "max_output_tokens": max_output_tokens, "reply": None}
        self.exchanges.append(exchange)
        request = ModelRequest(self.model.name, self.model.parameters, prompt, max_output_tokens, left)
        try:
            reply = self.model.client(request)
        except UnusableReply:
            reply = ModelReply("", "", None, None)  # recorded as received, without its content
        except ModelError:
            self.cost_known = False
            raise AttemptEnded("model_error") from None
        exchange["reply"] = asdict(reply)
        self._book(reply, reserved, max_output_tokens)
        return {"type": "reply", "text": reply.text, "stop": reply.stop}

    def try_proposals(self, proposals: Any) -> dict[str, Any]:
        assert self.judge is not None
        answer = self.judge.answer(proposals)
        if answer is None:
            raise AttemptEnded("invalid_output")
        if answer["type"] == "refused":
            self.refusals.append(answer["code"])
        return answer

    def _book(self, reply: ModelReply, reserved: int, max_output_tokens: int) -> None:
        if (
            reply.input_tokens is None
            or reply.output_tokens is None
            or min(reply.input_tokens, reply.output_tokens) < 0
        ):
            self.cost_known = False
            raise AttemptEnded("model_error")
        self.input_tokens += reply.input_tokens
        self.output_tokens += reply.output_tokens
        if reply.model != self.model.name:
            self.cost_known = False  # the prices of the batch are not those of another model
            raise AttemptEnded("model_mismatch")
        if reply.input_tokens > reserved or reply.output_tokens > max_output_tokens:
            raise AttemptEnded(OVER_RESERVATION)

    def cost(self) -> str | None:
        """None when a usage or its price is unknown: an unknown cost is never zero."""
        if not self.cost_known:
            return None
        return str(self.limits.price(self.input_tokens, self.output_tokens))


def exchange(source: IO[bytes], sink: IO[bytes], broker: Broker, case: str, method: str) -> Any:
    """Serve one method until its result, which is returned. Any other end raises AttemptEnded."""

    def send(message: Mapping[str, Any]) -> None:
        sink.write(json.dumps(message).encode() + b"\n")
        sink.flush()

    try:
        send({"type": "case", "content": case, "method": method})
        while line := source.readline(MAX_LINE + 1):
            if len(line) > MAX_LINE:
                raise AttemptEnded("invalid_output")
            match _parse(line):
                case {"type": "result", "output": output, **rest} if not rest:
                    return output
                case {"type": "model", "prompt": str(prompt), "max_output_tokens": int(tokens), **rest} if (
                    not rest and tokens > 0 and tokens is not True
                ):
                    send(broker.ask(prompt, tokens))
                case {"type": "trial", "proposals": proposals, **rest} if broker.judge and not rest:
                    send(broker.try_proposals(proposals))
                case {"type": "model" | "result"}:
                    raise AttemptEnded("invalid_output")
                case {"type": str(kind)}:
                    broker.refusals.append("order_refused" if kind == "order" else "type_refused")
                    raise AttemptEnded("forbidden_request")
                case _:
                    raise AttemptEnded("invalid_output")
    except BrokenPipeError:
        pass  # the method stopped reading: same end as an exit without a result
    raise AttemptEnded("method_error")


def _parse(line: bytes) -> Any:
    try:
        return json.loads(line)
    except ValueError, RecursionError:
        raise AttemptEnded("invalid_output") from None


def _git(repository: Path, *arguments: str) -> bytes:
    return subprocess.run(["git", "-C", str(repository), *arguments], capture_output=True, check=True).stdout


def is_in_git(path: Path) -> bool:
    return any((folder / ".git").exists() for folder in (path, *path.parents))


def check_folders(repository: Path, method: Path, private: Path) -> None:
    """All paths resolved. Refuse any layout in which the mount could expose a private file."""
    if not (repository / ".git").exists() or repository not in method.parents:
        raise BenchError("method_outside_repository")
    if is_in_git(private) or private == method or private in method.parents or method in private.parents:
        raise BenchError("private_dir_not_separate")
    # Python's cache is left out: it appears when a method is imported, and only the committed tree is exported.
    paths = (str(method), ":(exclude,glob)**/__pycache__/**")
    if _git(repository, "status", "--porcelain", "--ignored", "--untracked-files=all", "--", *paths):
        raise BenchError("method_not_committed")


def export_method(repository: Path, commit: str, method: Path, target: Path) -> str:
    """Extract the committed method into `target` and return its git tree id, which names the code that runs."""
    tree = _git(repository, "rev-parse", f"{commit}:{method.relative_to(repository)}").decode().strip()
    with tarfile.open(fileobj=io.BytesIO(_git(repository, "archive", tree))) as archive:
        archive.extractall(target, filter="data")
    return tree


def check_image() -> None:
    if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode != 0:
        raise BenchError("image_unavailable")


def _container(name: str, code: Path, seconds: float) -> list[str]:
    return [
        *("docker", "run", "--rm", "--interactive", "--pull", "never", "--name", name),
        *("--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges"),
        *("--pids-limit", "64", "--memory", "512m", "--cpus", "1", "--user", f"{os.getuid()}:{os.getgid()}"),
        *("--mount", f"type=bind,source={code},target=/method,readonly", "--workdir", "/method", IMAGE),
        # Backs up the bench's own deadline if the bench itself dies.
        *("timeout", "--signal", "KILL", str(math.ceil(seconds) + 10), "python", "-B", "main.py"),
    ]


def _run(code: Path, case: str, broker: Broker, method: str) -> tuple[str, Any, float]:
    """The outcome, the output, and the moment of the end on the clock of the deadline."""
    name = f"cvntradeag-{uuid.uuid4().hex}"
    expired = threading.Event()

    def kill() -> None:
        subprocess.run(["docker", "kill", name], capture_output=True)
        process.kill()

    def expire() -> None:
        expired.set()
        kill()

    process = subprocess.Popen(
        _container(name, code, broker.limits.seconds),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        start_new_session=True,  # a stop asked in the terminal is for the command, not for the container
    )
    assert process.stdin is not None and process.stdout is not None
    timer = threading.Timer(broker.deadline - time.monotonic(), expire)
    timer.start()
    outcome, output = COMPLETED, None
    with process:
        try:
            output = exchange(process.stdout, process.stdin, broker, case, method)
        except AttemptEnded as ended:
            outcome = ended.outcome
            if outcome == "method_error" and process.wait() == 125:  # docker's own failure, not the method's
                outcome = "container_error"
        finally:
            end = time.monotonic()
            timer.cancel()
            kill()
            with suppress(BrokenPipeError):  # a reply that the method did not live to read is still in the buffer
                process.stdin.close()
    # An excess of usage keeps its name, even late: it must stop the batch.
    if outcome != OVER_RESERVATION and (expired.is_set() or end >= broker.deadline):
        return "timeout", None, end
    return outcome, output, end


def _attempt(
    folder: Path, attempt: Attempt, code: Path, case: str, model: Model, limits: Limits, judge: Judge | None
) -> str:
    start_attempt(folder, attempt, datetime.now(UTC).isoformat())
    log_event("attempt_started", attempt=attempt.id)
    begin = time.monotonic()
    broker = Broker(model, limits, allowed_calls(attempt.method, limits), begin + limits.seconds, judge)
    outcome, output, end = _run(code, case, broker, attempt.method)
    seconds = round(end - begin, 3)
    record = {
        "outcome": outcome,
        "seconds": seconds,
        "calls": broker.calls,
        "input_tokens": broker.input_tokens,
        "output_tokens": broker.output_tokens,
        "cost": broker.cost(),
        "refusals": broker.refusals,
        "exchanges": broker.exchanges,
        "output": output,
    }
    if judge is not None:
        record["judgement"] = judge.record()
    end_attempt(folder, attempt, record)
    for code_ in broker.refusals:
        log_event("attempt_refused", attempt=attempt.id, code=code_)
    # With a judge, the calls and the duration would tell who found something: they stay in the record.
    spent = {"seconds": seconds, "calls": broker.calls} if judge is None else {}
    log_event("attempt_ended", attempt=attempt.id, outcome=outcome, **spent)
    return outcome


def run_batch(
    repository: Path,
    methods: Mapping[str, Path],
    cases: Mapping[str, str],
    repetitions: int,
    model: Model,
    limits: Limits,
    folder: Path,
    fits_budget: Callable[[], bool],
) -> None:
    """Assign every case x repetition x method, then run each once. `folder` is private and holds the record."""
    attempts = [Attempt(c, m, n) for c, n, m in product(cases, range(1, repetitions + 1), methods)]
    run_attempts(repository, methods, cases, attempts, model, limits, folder, fits_budget)


def run_attempts(
    repository: Path,
    methods: Mapping[str, Path],
    cases: Mapping[str, str],
    attempts: Sequence[Attempt],
    model: Model,
    limits: Limits,
    folder: Path,
    fits_budget: Callable[[], bool],
    judge: Callable[[Attempt], Judge] | None = None,
    frozen: Mapping[str, str] | None = None,
) -> None:
    """Assign these attempts, then run each once.

    `cases` gives the text of each case, so that what runs is what the caller has checked.
    `fits_budget` is asked before each attempt, once the records of the earlier ones are written.
    `frozen` is written with the conditions of the batch.
    With a judge (M1b), a batch already assigned under the same conditions goes on: only what never started is run.
    """
    repository, folder = repository.resolve(), folder.resolve()
    methods = {name: path.resolve() for name, path in methods.items()}
    if not methods.keys() <= METHOD_CALLS.keys() or not all(CASE_ID.fullmatch(case) for case in cases) or not attempts:
        raise BenchError("assignment_invalid")
    for path in methods.values():
        check_folders(repository, path, folder)
    check_image()
    commit = _git(repository, "rev-parse", "HEAD").decode().strip()
    with tempfile.TemporaryDirectory() as temporary:
        exports = {name: Path(temporary).resolve() / name for name in methods}
        trees = {name: export_method(repository, commit, methods[name], exports[name]) for name in methods}
        conditions = {
            "commit": commit,
            "image": IMAGE,
            "methods": trees,
            "cases": {name: hashlib.sha256(text.encode()).hexdigest() for name, text in cases.items()},
            "briefs": dict(cases),
            "model": {"name": model.name, "parameters": dict(model.parameters)},
            "limits": {key: str(value) for key, value in asdict(limits).items()},
            **(frozen or {}),
        }
        if judge is not None and (folder / "batch.json").exists():
            check_same_batch(folder, attempts, conditions)
            started = [row.outcome != "not_started" for row in read_batch(folder)]
            if started != sorted(started, reverse=True):  # they run in order: the files of one of them are lost
                raise BenchError("evidence_lost")
        else:
            create_batch(folder, attempts, conditions)
        for attempt in [row.attempt for row in read_batch(folder) if row.outcome == "not_started"]:
            if not fits_budget():  # the rest stays `not_started`
                log_event("batch_stopped", code="budget_exhausted")
                break
            case, answers = cases[attempt.case], judge and judge(attempt)
            outcome = _attempt(folder, attempt, exports[attempt.method], case, model, limits, answers)
            if outcome == OVER_RESERVATION:  # the ceilings no longer hold: the rest stays `not_started`
                log_event("batch_stopped", code=outcome)
                break


def read_limits(batch: Mapping[str, Any]) -> Limits:
    limits = batch["limits"]
    return Limits(
        seconds=float(limits["seconds"]),
        calls=int(limits["calls"]),
        input_tokens=int(limits["input_tokens"]),
        output_tokens=int(limits["output_tokens"]),
        tokens_per_byte=int(limits["tokens_per_byte"]),
        overhead_tokens=int(limits["overhead_tokens"]),
        input_price=Decimal(limits["input_price"]),
        output_price=Decimal(limits["output_price"]),
    )


def conforms(batch: Mapping[str, Any], row: Row) -> bool:
    """A trace, whatever its outcome, respects the conditions of its batch, and its totals are those of its calls.

    The duration of a timeout may pass the limit: the bench stops an attempt just after its deadline.
    """
    record, attempt = row.record, row.attempt
    if record is None or record["cost"] is None:
        return False
    limits = read_limits(batch)
    late = record["seconds"] > limits.seconds and row.outcome != "timeout"
    if late or record["calls"] > allowed_calls(attempt.method, limits):
        return False
    sent = received = 0
    for exchange in record["exchanges"]:
        reply, reserved = exchange["reply"], reserve(exchange["prompt"], limits)
        if (
            not is_booked(exchange)
            or reply["model"] != batch["model"]["name"]
            or reply["input_tokens"] > reserved
            or sent + reserved > limits.input_tokens
            or received + exchange["max_output_tokens"] > limits.output_tokens
        ):
            return False
        sent += reply["input_tokens"]
        received += reply["output_tokens"]
    totals = (record["input_tokens"], record["output_tokens"], Decimal(record["cost"]))
    return totals == (sent, received, limits.price(sent, received))
