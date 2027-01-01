"""The real model client: one POST, in a child process that is killed at the deadline of the call.

A socket timeout bounds one read, not a call: a reply that trickles in would outlive its attempt.
The key goes to the child on its standard input. No argument, environment, record, log or error holds it.
"""

import http.client  # noqa: TID251 -- the only network import of src/ (plan of CVN-N018-EF-S01, §3.4)
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from cvntradeag.attempts import BenchError
from cvntradeag.bench import STOPS, Client, ModelError, ModelReply, ModelRequest, UnusableReply, is_in_git
from cvntradeag.log import log_event

HOST = "api.anthropic.com"
API_VERSION = "2026-10-21"


def read_key(path: Path) -> str:
    path = path.resolve()
    if is_in_git(path) or path.stat().st_mode & 0o077:
        raise BenchError("key_file_not_private")
    key = path.read_text(encoding="utf-8").strip()
    if not key or not key.isascii() or not key.isprintable():
        raise BenchError("key_invalid")
    return key


def connect(key: str) -> Client:
    return lambda request: _call(key, request)


def _command() -> list[str]:
    source = str(Path(__file__).resolve().parents[1])
    start = "import sys; sys.path.insert(0, sys.argv[1]); from cvntradeag import client; client.relay(client.reach())"
    return [sys.executable, "-I", "-c", start, source]


def _call(key: str, request: ModelRequest) -> ModelReply:
    body = {
        **request.parameters,
        "model": request.model,
        "max_tokens": request.max_output_tokens,
        "messages": [{"role": "user", "content": request.prompt}],
    }
    order = json.dumps({"key": key, "body": json.dumps(body)}).encode()
    try:
        done = subprocess.run(
            _command(),
            input=order,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={},
            timeout=request.timeout,
            start_new_session=True,  # a stop asked in the terminal is for the command, not for the call
        )
    except subprocess.TimeoutExpired:
        raise _failure("timeout") from None
    except OSError:
        raise _failure("not_started") from None
    if done.returncode != 0:
        raise _failure("connection")
    status, _, content = done.stdout.partition(b"\n")
    if status != b"200":
        raise _failure(f"http_{int(status)}")
    try:
        reply = _read(json.loads(content))
    except ValueError, KeyError, TypeError, AttributeError, RecursionError:
        raise _failure("unreadable", UnusableReply) from None
    if key in reply.text or key in reply.model:  # the two free texts of a reply, both recorded
        raise _failure("key_in_reply", UnusableReply)
    return reply


def _failure(code: str, kind: type[ModelError] = ModelError) -> ModelError:
    log_event("model_call_failed", code=code)
    return kind(code)


def _read(reply: Any) -> ModelReply:
    blocks = reply["content"]
    if any(block["type"] not in ("text", "thinking") for block in blocks):
        raise ValueError
    text = "".join(block["text"] for block in blocks if block["type"] == "text")
    usage = reply["usage"]
    # The prices of a batch are those of uncached tokens: with any other, the cost is unknown.
    cached = usage.get("cache_creation_input_tokens") or usage.get("cache_read_input_tokens")
    sent, received = None if cached else usage.get("input_tokens"), usage.get("output_tokens")
    if type(reply["model"]) is not str or any(type(count) not in (int, type(None)) for count in (sent, received)):
        raise TypeError
    if reply["stop_reason"] not in STOPS:  # recorded and sent to the container: never a text that we do not know
        raise ValueError
    return ModelReply(reply["model"], text, sent, received, reply["stop_reason"])


def reach() -> http.client.HTTPConnection:
    """HTTPS, certificates checked. `http.client` follows no redirect and reads no proxy variable."""
    return http.client.HTTPSConnection(HOST)


def relay(connection: http.client.HTTPConnection) -> None:
    """Runs in the child. Any exception ends it with an error, which the parent reports as `connection`."""
    order = json.load(sys.stdin)
    headers = {"content-type": "application/json", "anthropic-version": API_VERSION, "x-api-key": order["key"]}
    connection.request("POST", "/v1/messages", order["body"].encode(), headers)
    response = connection.getresponse()
    content = response.read()
    sys.stdout.buffer.write(b"%d\n" % response.status + content)
