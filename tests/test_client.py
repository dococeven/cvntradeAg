"""The model client against a local server. The only change is the address that the child reaches."""

import http.client
import json
import logging
import socket
import ssl
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import bench, client, m0
from cvntradeag.attempts import BenchError
from cvntradeag.bench import ModelError, ModelReply, ModelRequest
from cvntradeag.contribution import read_state
from cvntradeag.m0 import PARAMETERS
from tests.benchmark import BATCH, BROAD, attempt
from tests.conftest import Laboratory

KEY = "SENTINEL-KEY"
REQUEST = ModelRequest("m", PARAMETERS, "SENTINEL-PROMPT é", max_output_tokens=7, timeout=20)
USAGE = {"input_tokens": 5, "output_tokens": 3, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
MESSAGE = {
    "model": "m",
    "stop_reason": "end_turn",
    "content": [{"type": "thinking", "thinking": "", "signature": "s"}, {"type": "text", "text": "SENTINEL-REPLY"}],
    "usage": USAGE,
}
Handler = Callable[[socket.socket], None]


@pytest.fixture
def serve(monkeypatch: pytest.MonkeyPatch) -> Iterator[Callable[[Handler], list[bytes]]]:
    """Starts a server for one connection; returns what it received."""
    listener = socket.create_server(("127.0.0.1", 0))
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); from cvntradeag import client; import http.client;"
        "client.relay(http.client.HTTPConnection('127.0.0.1', int(sys.argv[2])))"
    )
    source, port = str(Path(client.__file__).parents[1]), str(listener.getsockname()[1])
    monkeypatch.setattr(client, "_command", lambda: [sys.executable, "-I", "-c", code, source, port])

    def start(handler: Handler) -> list[bytes]:
        received: list[bytes] = []

        def answer() -> None:
            connection, _ = listener.accept()
            with connection:
                data = b""
                while b"\r\n\r\n" not in data or not data.endswith(b"}"):
                    data += connection.recv(65536)
                received.append(data)
                try:
                    handler(connection)
                except OSError:
                    pass  # the child was killed

        threading.Thread(target=answer, daemon=True).start()
        return received

    yield start
    listener.close()


def response(status: int, body: bytes, length: int | None = None) -> bytes:
    return b"HTTP/1.1 %d X\r\nContent-Length: %d\r\n\r\n" % (status, len(body) if length is None else length) + body


def once(answer: bytes) -> Handler:
    return lambda connection: connection.sendall(answer)


def message(**changes: Any) -> Handler:
    return once(response(200, json.dumps(MESSAGE | changes).encode()))


def test_a_nominal_call(serve: Callable[[Handler], list[bytes]], caplog: pytest.LogCaptureFixture) -> None:
    received = serve(message())
    with caplog.at_level(logging.INFO):
        assert client.connect(KEY)(REQUEST) == ModelReply("m", "SENTINEL-REPLY", 5, 3, "end_turn")
    head, _, body = received[0].partition(b"\r\n\r\n")
    assert head.startswith(b"POST /v1/messages HTTP/1.1") and b"x-api-key: SENTINEL-KEY" in head
    assert json.loads(body) == {
        "model": "m",
        "max_tokens": 7,
        "messages": [{"role": "user", "content": "SENTINEL-PROMPT é"}],
        "output_config": {"effort": "medium"},
        "inference_geo": "global",
    }
    assert "SENTINEL" not in caplog.text


@pytest.mark.parametrize(
    ("changes", "tokens"),
    [
        ({"usage": USAGE | {"cache_read_input_tokens": 1}}, (None, 3)),
        ({"usage": USAGE | {"cache_creation_input_tokens": 1}}, (None, 3)),
        ({"usage": {"output_tokens": 3}}, (None, 3)),
        ({"usage": {"input_tokens": 5}}, (5, None)),
        ({"stop_reason": "max_tokens"}, (5, 3)),
        ({"stop_reason": "refusal", "content": []}, (5, 3)),
    ],
)
def test_usage_is_never_invented(serve: Any, changes: dict[str, Any], tokens: tuple[int | None, int | None]) -> None:
    serve(message(**changes))
    reply = client.connect(KEY)(REQUEST)
    assert (reply.input_tokens, reply.output_tokens) == tokens
    assert reply.stop == changes.get("stop_reason", "end_turn")


@pytest.mark.parametrize(
    ("handler", "state"),
    [
        (once(response(200, b"SENTINEL-PROVIDER")), "no_evidence"),
        (message(model=m0.MODEL, usage=None), "no_evidence"),
        (message(model=m0.MODEL, usage={}), "no_evidence"),
        (message(model=m0.MODEL, stop_reason=None), "no_evidence"),
        (message(model=m0.MODEL, stop_reason="SENTINEL-KEY"), "no_evidence"),
        (message(model=m0.MODEL, stop_reason=""), "no_evidence"),
        (message(model=m0.MODEL, content=[{"type": "text", "text": "SENTINEL-KEY"}]), "no_evidence"),
        (once(response(529, b"{}")), "unknown_bill"),
        (once(b""), "unknown_bill"),
        (lambda connection: time.sleep(3), "unknown_bill"),
    ],
)
def test_a_reply_that_came_is_not_a_missing_answer(serve: Any, handler: Handler, state: str) -> None:
    """M1b tolerates an unknown bill only when the provider gave no whole reply, its deadline included."""
    serve(handler)
    row = attempt(BROAD, "single", lambda request: client.connect(KEY)(replace(request, timeout=1.5)))
    assert row.outcome == "model_error" and read_state(BATCH, row, BROAD) == state
    assert row.record is not None and row.record["cost"] is None
    assert KEY not in str(row.record) and "SENTINEL-PROVIDER" not in str(row.record)


@pytest.mark.parametrize(
    ("handler", "code"),
    [
        (once(response(401, b'{"error": "SENTINEL-KEY SENTINEL-PROVIDER"}')), "http_401"),
        (once(response(302, b"")), "http_302"),
        (once(response(200, b"SENTINEL-PROVIDER")), "unreadable"),
        (once(response(200, b"[]")), "unreadable"),
        (message(content=[{"type": "tool_use"}]), "unreadable"),
        (message(usage=USAGE | {"input_tokens": "5"}), "unreadable"),
        (message(model=None), "unreadable"),
        (message(stop_reason=None), "unreadable"),
        (message(stop_reason="x SENTINEL-KEY x"), "unreadable"),
        (message(stop_reason="another"), "unreadable"),
        (message(stop_reason=["end_turn"]), "unreadable"),
        (message(content=[], usage=None), "unreadable"),
        (message(content=[{"type": "text", "text": "x SENTINEL-KEY x"}]), "key_in_reply"),
        (message(model="SENTINEL-KEY"), "key_in_reply"),
        (once(response(200, b"{", length=100)), "connection"),
        (once(b""), "connection"),
    ],
)
def test_every_failure_is_a_model_error(
    serve: Any, handler: Handler, code: str, caplog: pytest.LogCaptureFixture
) -> None:
    serve(handler)
    with caplog.at_level(logging.INFO), pytest.raises(ModelError) as error:
        client.connect(KEY)(REQUEST)
    assert caplog.messages == [f"event=model_call_failed code={code}"]
    assert str(error.value) == code and (error.value.__context__ is None or error.value.__suppress_context__)


@pytest.mark.parametrize(
    ("handler", "outcome"),
    [
        (message(model="stub-model"), "completed"),
        (once(response(401, b'{"error": "SENTINEL-KEY"}')), "model_error"),
        (message(model="stub-model", content=[{"type": "text", "text": "SENTINEL-KEY"}]), "model_error"),
        (message(model="stub-model", stop_reason="SENTINEL-KEY"), "model_error"),
    ],
)
def test_the_key_stays_out_of_containers_and_records(
    serve: Any,
    handler: Handler,
    outcome: str,
    laboratory: Laboratory,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    sent: list[Any] = []  # every message of the broker to the container
    ask = bench.Broker.ask

    def recorded(self: bench.Broker, *arguments: Any) -> dict[str, Any]:
        sent.append(ask(self, *arguments))
        return dict(sent[-1])

    monkeypatch.setattr(bench.Broker, "ask", recorded)
    caplog.set_level(logging.INFO)
    commands: list[list[str]] = []
    original = bench._container

    def observed(*arguments: Any) -> list[str]:
        commands.append(original(*arguments))
        return commands[-1]

    monkeypatch.setattr(bench, "_container", observed)
    received = serve(handler)
    (row,) = laboratory.run({"single": laboratory.method("single", "honest")}, client.connect(KEY))
    assert row.outcome == outcome and KEY.encode() in received[0]  # the real client was used
    files = [path.read_text(encoding="utf-8") for path in laboratory.private.iterdir()]
    assert len(files) == 3 and len(commands) == 1 and KEY not in str((files, commands, sent, caplog.messages))
    assert any(one["type"] == "reply" for one in sent) == (outcome == "completed")  # the others are not passed on


def test_a_child_that_cannot_start_is_a_model_error(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(client, "_command", lambda: ["/SENTINEL/absent"])
    with caplog.at_level(logging.INFO), pytest.raises(ModelError, match="not_started"):
        client.connect(KEY)(REQUEST)
    assert caplog.messages == ["event=model_call_failed code=not_started"]


def trickle(start: bytes, byte: bytes) -> Handler:
    def handler(connection: socket.socket) -> None:
        connection.sendall(start)
        while True:
            connection.sendall(byte)
            time.sleep(0.05)

    return handler


@pytest.mark.parametrize(
    "handler",
    [
        lambda connection: time.sleep(30),
        trickle(b"HTTP/1.1 200 OK\r\nX-Slow: ", b"x"),
        trickle(b"HTTP/1.1 200 OK\r\nContent-Length: 100000\r\n\r\n", b" "),
    ],
    ids=["silent", "headers", "body"],
)
def test_a_call_ends_at_its_deadline(serve: Any, handler: Handler, monkeypatch: pytest.MonkeyPatch) -> None:
    children: list[subprocess.Popen[bytes]] = []

    class Recorded(subprocess.Popen[bytes]):
        def __init__(self, *arguments: Any, **options: Any) -> None:
            super().__init__(*arguments, **options)
            children.append(self)
            assert options["env"] == {} and KEY not in str(arguments)

    monkeypatch.setattr(subprocess, "Popen", Recorded)
    received = serve(handler)
    begin = time.monotonic()
    with pytest.raises(ModelError, match="timeout"):
        client.connect(KEY)(ModelRequest("m", {}, "p", 1, timeout=1.5))
    assert 1.5 <= time.monotonic() - begin < 3
    assert received and [child.returncode for child in children] == [-9]


def test_the_destination_is_constant_and_checked() -> None:
    connection = client.reach()
    assert isinstance(connection, http.client.HTTPSConnection) and connection.host == "api.anthropic.com"
    assert connection._context.verify_mode == ssl.CERT_REQUIRED and connection._context.check_hostname  # type: ignore[attr-defined]
    assert "client.relay(client.reach())" in client._command()[-2]
    source = Path(client.__file__).parent
    named = [path.name for path in source.rglob("*.py") if "api.anthropic.com" in path.read_text(encoding="utf-8")]
    assert named == ["client.py"]  # the one exception of A0009


def test_the_key_file_is_private(tmp_path: Path) -> None:
    path = tmp_path / "key"
    path.write_text(f"{KEY}\n", encoding="utf-8")
    path.chmod(0o600)
    assert client.read_key(path) == KEY
    path.chmod(0o640)
    with pytest.raises(BenchError, match="key_file_not_private"):
        client.read_key(path)
    path.chmod(0o600)
    (tmp_path / ".git").mkdir()
    with pytest.raises(BenchError, match="key_file_not_private"):
        client.read_key(path)


@pytest.mark.parametrize("content", ["", " \n", "two\nlines", "é"])
def test_a_malformed_key_is_refused(tmp_path: Path, content: str) -> None:
    path = tmp_path / "key"
    path.write_text(content, encoding="utf-8")
    path.chmod(0o600)
    with pytest.raises(BenchError, match="key_invalid"):
        client.read_key(path)
