"""Commands of M0: `run` the agent once on the hidden batch, `score` its records again, `correct` an answer.

One private folder, the root, holds every launch of the Story: `measurement-<n>` and `hidden-1`. Its
records are the only source of what was spent (plan of CVN-N018-EF-S02, §3.2 and §3.7).
"""

import argparse
import base64
import fcntl
import hashlib
import json
import os
import random
import string
import sys
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from cvntradeag import client, rates
from cvntradeag.agent import main as agent
from cvntradeag.answers import is_usable, is_valid, parse, statement_ids
from cvntradeag.attempts import COMPLETED, BenchError, add_correction, read_batch, write_once
from cvntradeag.bench import (
    Client,
    Limits,
    Model,
    ModelError,
    ModelRequest,
    is_in_git,
    read_limits,
    reserve,
    run_batch,
)
from cvntradeag.log import log_event, show_logs

REPOSITORY = Path(__file__).resolve().parents[2]
EXAMPLES = REPOSITORY / "tests" / "examples"
AGENT = REPOSITORY / "src" / "cvntradeag" / "agent"
MODEL = "claude-opus-5-6"
PARAMETERS = {"output_config": {"effort": "medium"}, "inference_geo": "global"}
INPUT_PRICE, OUTPUT_PRICE = Decimal("0.000004"), Decimal("0.00002")  # USD per token, 2026-12-30
TOKENS_PER_BYTE = 2  # the worst text of the first measurement billed 1.25, overhead included
OVERHEAD_TOKENS = 19  # per call, on top of the prompt; measured on 2026-12-30

BUDGET = Decimal(20)  # USD, for the whole Story, measurements included
MEASUREMENT_COST = Decimal("0.20")  # highest cost of a measurement

# Of `MANIFEST.sha256`, frozen on 2026-12-30 before the agent existed.
MANIFEST = "424f7843376f1fdfed49667593ec600f6ba32d2be7fc120939656a41fb704d79"  # pragma: allowlist secret
CASES, CASES_PER_CLASS, REPETITIONS = 24, 7, 3
ROOT = "m0-hidden"  # the name that the deny rules of `.claude/settings.json` protect

# Hard on the bound. The first text gives the overhead; the eleventh refuted one token per byte.
TEXTS = (
    "a",
    "7305918264" * 20,
    "!?;:,.()[]{}<>/\\|@#$%^&*~`'\"" * 8,
    "." + " \t\n  \n\t " * 25,  # the provider refuses a text made of spaces only
    '{"a":[{"b":null},{"c":-1.5e-7}],"d":{"e":[[],{}]}}' * 4,
    "éàüñçøßœÅłžğ" * 15,
    "Гипотеза должна быть опровергаемой. " * 5,
    "仮説は反証可能でなければならない。" * 6,
    "يجب أن تكون الفرضية قابلة للدحض. " * 5,
    "🧪📉🦑🇫🇷👩‍🔬🧿" * 8,
    "xQ9vZ!k2_Jw~7pLr$Tb0Yh^Ne5&Gm" * 7,
)


def new_texts() -> list[str]:
    """Six texts that did not serve to choose TOKENS_PER_BYTE. The seed was committed before they were sent."""
    draw = random.Random(20261230)
    printable = string.ascii_letters + string.digits + string.punctuation
    rare = [chr(point) for first in (0x12000, 0x10330, 0x1680) for point in range(first, first + 26)]
    marks = [chr(point) for point in range(0x300, 0x370)]
    return [
        "".join(draw.choices(printable, k=200)),
        "".join(draw.choices(string.ascii_uppercase, k=200)),
        "".join(draw.choices(string.ascii_letters + string.digits, k=200)),
        base64.b64encode(draw.randbytes(150)).decode(),
        "".join(draw.choices(rare, k=60)),
        "".join(letter + "".join(draw.choices(marks, k=5)) for letter in "hypothesisrefuted"),
    ]


def limits() -> Limits:
    return Limits(
        seconds=600,
        calls=agent.CALLS,
        input_tokens=60_000,
        output_tokens=agent.CALLS * agent.OUTPUT_TOKENS,
        tokens_per_byte=TOKENS_PER_BYTE,
        overhead_tokens=OVERHEAD_TOKENS,
        input_price=INPUT_PRICE,
        output_price=OUTPUT_PRICE,
    )


# --- Budget ---


@contextmanager
def locked(root: Path) -> Iterator[None]:
    """One launch at a time: two of them would each count without the other."""
    if not root.is_dir() or is_in_git(root.resolve()):
        raise BenchError("private_dir_not_separate")
    handle = os.open(root, os.O_RDONLY)
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    except BlockingIOError:
        raise BenchError("launch_in_progress") from None
    finally:
        os.close(handle)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


@dataclass
class Spent:
    known: Decimal = Decimal(0)
    imputed: Decimal = Decimal(0)  # started, cost unknown: counted at its maximum

    @property
    def total(self) -> Decimal:
        return self.known + self.imputed

    def fits(self, highest: Decimal) -> bool:
        return self.total + highest <= BUDGET


def _measurement_spent(folder: Path) -> Spent:
    end = folder / "measurement.end.json"
    if end.exists():
        return Spent(known=Decimal(read_json(end)["cost"]))
    return Spent(imputed=MEASUREMENT_COST)


def _batch_spent(folder: Path) -> Spent:
    highest = read_limits(read_json(folder / "batch.json")).highest_cost
    spent = Spent()
    for row in read_batch(folder):
        if row.record is not None and row.record["cost"] is not None:
            spent.known += Decimal(row.record["cost"])
        elif row.outcome != "not_started":
            spent.imputed += highest
    return spent


def read_spent(root: Path) -> Spent:
    """From the records of every launch. A folder that cannot be read refuses the next one."""
    total = Spent()
    for folder in root.iterdir():
        if not folder.is_dir() or not any(folder.iterdir()):
            continue  # an empty folder: stopped before anything was launched
        if (folder / "measurement.start.json").exists():
            spent = _measurement_spent(folder)
        elif (folder / "batch.json").exists():
            spent = _batch_spent(folder)
        else:
            raise BenchError("record_unreadable")
        total.known += spent.known
        total.imputed += spent.imputed
    return total


def check_budget(root: Path, highest: Decimal) -> None:
    spent = read_spent(root)
    log_event("budget_read", known=str(spent.known), imputed=str(spent.imputed), next=str(highest))
    if not spent.fits(highest):
        raise BenchError("budget_exceeded")


# --- Measurement ---


def longest_prompt() -> str:
    briefs = [path.read_text(encoding="utf-8") for path in EXAMPLES.glob("example-*.json")]
    return max((agent.compose("Verification", brief, ("Answer", brief)) for brief in briefs), key=len)


def measure(root: Path, call: Client, longest: str) -> None:
    """Real calls on texts that hide nothing: key, network, model and token reservation hold, or no batch starts."""
    number = 1
    while (root / f"measurement-{number}").exists():
        number += 1
    folder = root / f"measurement-{number}"
    folder.mkdir()
    write_once(folder / "measurement.start.json", {"started_at": _now()}, "measurement_exists")
    counts: list[tuple[int, int]] = []  # tokens reserved, tokens billed
    cost, ceilings = Decimal(0), limits()
    for position, text in enumerate((*TEXTS, longest, *new_texts()), 1):
        try:
            reply = call(ModelRequest(MODEL, PARAMETERS, text, max_output_tokens=16, timeout=60))
        except ModelError:
            raise BenchError("measurement_failed") from None
        if reply.input_tokens is None or reply.output_tokens is None or reply.model != MODEL:
            raise BenchError("measurement_failed")
        counts.append((reserve(text, ceilings), reply.input_tokens))
        log_event("text_measured", text=position, reserved=counts[-1][0], input_tokens=reply.input_tokens)
        cost += ceilings.price(reply.input_tokens, reply.output_tokens)
    record = {"model": MODEL, "counts": counts, "cost": str(cost), "ended_at": _now()}
    write_once(folder / "measurement.end.json", record, "measurement_exists")
    if any(billed > reserved for reserved, billed in counts):
        raise BenchError("bound_broken")
    log_event("measurement_ended", cost=str(cost))


def _now() -> str:
    return datetime.now(UTC).isoformat()


# --- The hidden batch ---


def _read_files(cases: Path) -> dict[str, bytes]:
    """The frozen files, all of them and nothing else. Each is read once: what is checked is what runs."""
    manifest = (cases / "MANIFEST.sha256").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST:
        raise BenchError("batch_changed")
    listed = {name: digest for digest, name in (line.split() for line in manifest.decode().splitlines())}
    if {path.name for path in cases.iterdir()} != {*listed, "MANIFEST.sha256"}:
        raise BenchError("batch_changed")
    files = {name: (cases / name).read_bytes() for name in sorted(listed)}
    if any(hashlib.sha256(content).hexdigest() != listed[name] for name, content in files.items()):
        raise BenchError("batch_changed")
    return files


def read_frozen(cases: Path) -> tuple[dict[str, str], dict[str, Any]]:
    """The briefs and the key, once checked. No refusal says which case or class is at fault."""
    files = _read_files(cases)
    try:
        briefs = {name[:-5]: content.decode() for name, content in files.items() if name.startswith("case-")}
        ids = {case: statement_ids(brief) for case, brief in briefs.items()}
        key = parse(files["answers.json"].decode())["cases"]
    except ValueError, KeyError, TypeError:
        raise BenchError("key_unusable") from None
    if (
        type(key) is not dict
        or key.keys() != briefs.keys()
        or not all(is_usable(key[case], ids[case]) for case in briefs)
    ):
        raise BenchError("key_unusable")
    classes = Counter(entry["class"] for entry in key.values())
    if len(key) != CASES or len(classes) != len(rates.CLASSES) or min(classes.values()) < CASES_PER_CLASS:
        raise BenchError("batch_unbalanced")
    return briefs, key


def run(root: Path, cases: Path, call: Client) -> None:
    """The one run. Whatever stops it before `batch.json` is written leaves the batch unused."""
    if not root.name == root.resolve().name == ROOT:  # a link under another name would not be protected
        raise BenchError("root_not_protected")
    briefs, _ = read_frozen(cases)
    ceilings, folder = limits(), root / "hidden-1"
    with locked(root):
        if folder.exists():
            raise BenchError("hidden_run_exists")
        check_budget(root, MEASUREMENT_COST + ceilings.highest_cost)
        measure(root, call, longest_prompt())
        check_budget(root, ceilings.highest_cost)
        folder.mkdir()
        try:
            run_batch(
                REPOSITORY,
                {"agent": AGENT},
                briefs,
                REPETITIONS,
                Model(MODEL, PARAMETERS, call),
                ceilings,
                folder,
                lambda: read_spent(root).fits(ceilings.highest_cost),
            )
        finally:
            if not any(folder.iterdir()):
                folder.rmdir()
    score(folder, cases)


def score(folder: Path, cases: Path) -> None:
    """From the records alone, without any call."""
    briefs, key = read_frozen(cases)
    batch = read_json(folder / "batch.json")
    if batch["briefs"] != briefs:
        raise BenchError("batch_changed")
    rates.log_result(rates.grade(batch, read_batch(folder), key))


# --- Corrections ---


def correct(folder: Path, attempt_id: str, answer: Path, reason: str) -> None:
    """Adds the next version of an answer. The score reads the first output only."""
    batch = read_json(folder / "batch.json")
    rows = {row.attempt.id: row for row in read_batch(folder)}
    if attempt_id not in rows:
        raise BenchError("attempt_unknown")
    row = rows[attempt_id]
    ids = statement_ids(batch["briefs"][row.attempt.case])
    if row.record is None or row.outcome != COMPLETED or not is_valid(parse(row.record["output"]), ids):
        raise BenchError("first_output_invalid")
    corrected = answer.read_text(encoding="utf-8")
    if not is_valid(parse(corrected), ids):
        raise BenchError("correction_invalid")
    add_correction(folder, row.attempt, corrected, reason, _now())
    log_event("answer_corrected", attempt=attempt_id)


def main(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="m0", description="Commands of M0")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("run", help="check the hidden batch, measure, then run the agent on it, once")
    command.add_argument("--cases", type=Path, required=True, help="folder of the frozen batch")
    command.add_argument("--root", type=Path, required=True, help="private folder of every launch")
    command.add_argument("--key", type=Path, required=True, help="private file that holds the key")
    command = commands.add_parser("score", help="score the records of a run again, without any call")
    command.add_argument("--cases", type=Path, required=True, help="folder of the frozen batch")
    command.add_argument("--batch", type=Path, required=True, help="private folder of the batch")
    command = commands.add_parser("correct", help="add a human correction to an answer")
    command.add_argument("--batch", type=Path, required=True, help="private folder of the batch")
    command.add_argument("--attempt", required=True)
    command.add_argument("--answer", type=Path, required=True, help="JSON file: the complete corrected answer")
    command.add_argument("--reason", required=True)
    options = parser.parse_args(arguments)
    show_logs()
    try:
        if options.command == "run":
            run(options.root, options.cases, client.connect(client.read_key(options.key)))
        elif options.command == "score":
            score(options.batch, options.cases)
        else:
            correct(options.batch, options.attempt, options.answer, options.reason)
    except BenchError as error:
        log_event("m0_refused", code=error.code)
        return 2
    except OSError as error:  # a missing file, for example: its path stays out of the log
        log_event("m0_refused", code=type(error).__name__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
