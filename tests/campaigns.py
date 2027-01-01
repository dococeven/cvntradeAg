"""What the tests of the registry and of the reader share: dummy requests, and a look at the two files."""

from collections.abc import Callable, Mapping
from decimal import Decimal
from pathlib import Path
from typing import Any, NoReturn

import pytest

from cvntradeag import registry
from cvntradeag.admission import Screening
from cvntradeag.journal import RegistryError, locked
from cvntradeag.registry import Answer, Hypothesis, authorize_opening, open_campaign, record_result, request_trial
from cvntradeag.verdict import Evidence, Interval
from tests.conftest import CHARTER

ID = "dry-run"
READY = Screening(data_rights=True, coverage=True, causality=True, judge_qualified=True, mde=Decimal(6))


def hypothesis(name: str = "a", effect: int = 8, **changes: Any) -> Hypothesis:
    fields: dict[str, Any] = {
        "family": "dummy-family",
        "statement": "Invented",
        "strategy_sha256": "0" * 64,
        "parameters": {"name": name},
        "expected_annual_excess": Decimal(effect),
        "justification": "Invented",
    }
    return Hypothesis(**(fields | changes))


def evidence(lower: int, upper: int, absolute: tuple[int, int] | None = None) -> Evidence:
    excess = Interval(Decimal(lower), Decimal(upper))
    return Evidence(excess, Interval(*map(Decimal, absolute)) if absolute else None)


PROMOTED, KILLED, UNDECIDED = evidence(3, 9), evidence(-3, 1), evidence(-1, 5)


def ask(name: str = "a", effect: int = 8, screening: Screening = READY, **changes: Any) -> Answer:
    return request_trial(ID, hypothesis(name, effect, **changes), screening)


def promote(name: str = "a") -> int:
    """A trial whose research verdict is `PROMOTE`."""
    trial = ask(name).trial
    assert trial is not None
    assert record_result(ID, trial.number, PROMOTED) == "PROMOTE"
    return trial.number


def authorized() -> int:
    """A new campaign whose opening is authorised for its one promoted trial."""
    open_campaign(CHARTER)
    number = promote()
    authorize_opening(ID, (number,))
    return number


def file(name: str) -> Path:
    return registry.ROOT / ID / name


def lines(name: str = registry.REGISTRY) -> list[Mapping[str, Any]]:
    with locked(file(name)) as journal:
        return [line.content for line in journal.lines]


def kinds(name: str = registry.REGISTRY) -> list[str]:
    return [line["kind"] for line in lines(name)]


def unreachable() -> NoReturn:
    """A source that must not be called."""
    raise AssertionError("the source was called")


def refused(action: Callable[[], object], code: str) -> None:
    before = lines()
    with pytest.raises(RegistryError, match=f"^code={code}$"):
        action()
    assert lines() == before


def forge(name: str, kind: str, **fields: Any) -> None:
    """A line with the right hashes, added without the checks of the registry."""
    with locked(file(name)) as journal:
        journal.append(kind, **fields)


def assert_silent(errors: list[str], caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str]) -> None:
    """No marked value in an error, a log or the standard output."""
    # A traceback quotes the lines of the test, where the word is written: only the messages count.
    messages = [line for text in errors for line in text.splitlines() if not line.startswith(" ")]
    printed = capfd.readouterr()
    for text in (*messages, caplog.text, printed.out, printed.err):
        assert "SENTINEL" not in text and "87.65" not in text
