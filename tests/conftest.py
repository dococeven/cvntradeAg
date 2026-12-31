"""A throw-away laboratory: a git repository holding stub methods, and a private folder beside it."""

import hashlib
import json
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import anchors, registry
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


CHARTER = (Path(__file__).parent / "controls" / "dry_run_charter.toml").read_bytes()  # 3 trials, 1 confirmation slot


def anchor(repository: Path, *charters: bytes, extra: str = "") -> None:
    """Put the anchors of these charters on the remote default branch, as a merge by the owner would."""
    lines = [f"2026-12-31 dry-run charter sha256:{hashlib.sha256(content).hexdigest()}\n" for content in charters]
    path = repository / "anchors" / "anchors.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# comment\n" + "".join(lines) + extra, encoding="utf-8")
    git(repository, "add", "-A")
    git(repository, "commit", "-q", "-m", "anchors")
    git(repository, "update-ref", "refs/remotes/origin/main", "HEAD")


@pytest.fixture(scope="session")
def anchored(tmp_path_factory: pytest.TempPathFactory) -> Path:
    repository = tmp_path_factory.mktemp("anchored")
    git(repository, "init", "-q")
    anchor(repository, CHARTER)
    return repository


@pytest.fixture
def approved(anchored: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The dummy charter is anchored in a temporary repository, and the root of the campaigns is temporary."""
    repository = shutil.copytree(anchored, tmp_path / "repository")
    monkeypatch.setattr(anchors, "REPOSITORY", repository)
    monkeypatch.setattr(registry, "ROOT", tmp_path / "campaigns")
    return repository


@pytest.fixture
def campaign(approved: Path) -> str:
    return registry.open_campaign(CHARTER)
