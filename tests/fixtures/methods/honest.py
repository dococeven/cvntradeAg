"""Stub: hashes its case, asks the model as often as it is allowed, returns what it saw."""

import hashlib
import json
import sys


def send(message: dict[str, object]) -> None:
    sys.stdout.write(json.dumps(message) + "\n")
    sys.stdout.flush()


case = json.loads(sys.stdin.readline())["content"]
answers = 0
while True:
    send({"type": "model", "prompt": "SENTINEL-PROMPT", "max_output_tokens": 10})
    if json.loads(sys.stdin.readline())["type"] == "refused":
        break
    answers += 1
send(
    {
        "type": "result",
        "output": {"sha256": hashlib.sha256(case.encode()).hexdigest(), "answers": answers, "note": "SENTINEL-OUTPUT"},
    }
)
