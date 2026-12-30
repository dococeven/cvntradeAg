"""A throw-away laboratory: a git repository holding stub methods, and a private folder beside it."""

import json
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag.answers import parse
from cvntradeag.attempts import Row, read_batch
from cvntradeag.bench import Client, Limits, Model, ModelReply, ModelRequest, run_batch
from cvntradeag.m0 import EXAMPLES

FIXTURES = Path(__file__).parent / "fixtures"
KEY = parse((EXAMPLES / "answers.json").read_text(encoding="utf-8"))["cases"]
LIMITS = Limits(
    seconds=30,
    calls=3,
    input_tokens=1000,
    output_tokens=100,
    tokens_per_byte=1,
    overhead_tokens=5,
    input_price=Decimal("0.001"),
    output_price=Decimal("0.01"),
)


def honest_client(request: ModelRequest) -> ModelReply:
    return ModelReply(request.model, "SENTINEL-REPLY", input_tokens=4, output_tokens=2)


def git(folder: Path, *arguments: str) -> str:
    identity = ("-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false")
    # No background maintenance: its lock file would race the clean-up of the temporary folder.
    quiet = ("-c", "maintenance.auto=false", "-c", "gc.auto=0")
    command = ["git", "-C", str(folder), *identity, *quiet, *arguments]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


@dataclass
class Laboratory:
    repository: Path
    private: Path
    case: Path = FIXTURES / "case.json"
    requests: list[ModelRequest] = field(default_factory=list)

    def method(self, name: str, stub: str) -> Path:
        folder = self.repository / "methods" / name
        folder.mkdir(parents=True)
        shutil.copy(FIXTURES / "methods" / f"{stub}.py", folder / "main.py")
        self.commit()
        return folder

    def commit(self) -> None:
        git(self.repository, "add", "-A")
        git(self.repository, "commit", "-q", "-m", "stubs")

    def run(
        self,
        methods: dict[str, Path],
        client: Client = honest_client,
        repetitions: int = 1,
        seconds: float = LIMITS.seconds,
        fits_budget: Callable[[], bool] = lambda: True,
    ) -> list[Row]:
        def recorded(request: ModelRequest) -> ModelReply:
            self.requests.append(request)
            return client(request)

        model = Model("stub-model", {"temperature": 0}, recorded)
        limits = replace(LIMITS, seconds=seconds)
        cases = {"case-1": self.case.read_text(encoding="utf-8")}
        run_batch(self.repository, methods, cases, repetitions, model, limits, self.private, fits_budget)
        return read_batch(self.private)

    def read_conditions(self) -> Any:
        return json.loads((self.private / "batch.json").read_text(encoding="utf-8"))


@pytest.fixture
def laboratory(tmp_path: Path) -> Laboratory:
    repository, private = tmp_path / "repository", tmp_path / "private"
    repository.mkdir()
    private.mkdir()
    git(repository, "init", "-q")
    (repository / ".gitignore").write_text("*.private\n", encoding="utf-8")
    return Laboratory(repository, private)


def as_text(answer: Any) -> str:
    """The numbers of the examples are short: none of them is rounded here."""
    return json.dumps(answer, default=float)
