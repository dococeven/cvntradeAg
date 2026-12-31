"""The reception test of `SECURITY.md`, on dummy data, and what must never leave the judge (A0008 invariant 5)."""

import logging
import traceback
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import registry
from cvntradeag.admission import RequestError
from cvntradeag.journal import RegistryError
from cvntradeag.reader import open_once
from cvntradeag.registry import (
    ACCESS_LOG,
    authorize_opening,
    close_campaign,
    open_campaign,
    record_confirmation,
    record_confirmation_failure,
    record_failure,
    record_result,
)
from cvntradeag.verdict import Evidence, Interval
from tests.campaigns import ID, PROMOTED, ask, file, kinds, lines
from tests.conftest import CHARTER


def interrupted() -> bytes:
    raise RuntimeError("SENTINEL")


def test_a_refusal_without_debit_one_reservation_one_opening_and_no_promotion(approved: Path) -> None:
    """The two concurrent requests and the killed reader are in `tests/test_reader.py`, with real processes."""
    open_campaign(CHARTER)
    assert (ask("weak", 4).outcome, ask("weak", 4).reasons) == ("refused", ("effect_below_mde",))
    assert [ask(name).outcome for name in "abcc"] == ["reserved", "reserved", "reserved", "duplicate"]
    assert ask("d").outcome == "exhausted"
    assert record_result(ID, 1, PROMOTED) == "PROMOTE"
    for number in (2, 3):
        record_failure(ID, number, "interrupted")
    authorize_opening(ID, (1,))
    with pytest.raises(RegistryError, match="source_failed"):
        open_once(ID, interrupted)
    with pytest.raises(RegistryError, match="already_opened"):
        open_once(ID, lambda: b"dummy")
    with pytest.raises(RegistryError, match="opening_incomplete"):
        record_confirmation(ID, 1, PROMOTED)
    record_confirmation_failure(ID, "interrupted")
    close_campaign(ID)
    assert kinds(ACCESS_LOG) == ["opening"]
    assert "confirmed" not in kinds()
    assert [line["outcome"] for line in lines() if line["kind"] == "requested"].count("reserved") == 3


MARK = Decimal("87.654321")


def test_no_value_leaves_the_judge(
    approved: Path, caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str]
) -> None:
    caplog.set_level(logging.DEBUG)
    errors: list[str] = []

    def fails(action: Callable[[], object]) -> None:
        with pytest.raises((RegistryError, RequestError)) as caught:
            action()
        errors.append("".join(traceback.format_exception(caught.value)))

    words: dict[str, Any] = {
        "statement": "SENTINEL",
        "justification": "SENTINEL",
        "parameters": {"SENTINEL": "SENTINEL"},
    }
    marked = Evidence(Interval(MARK, MARK + 1), None)
    open_campaign(CHARTER)
    assert ask(family="SENTINEL", expected_annual_excess=MARK).outcome == "refused"
    fails(lambda: ask(**words, strategy_sha256="SENTINEL"))
    fails(lambda: ask(**words, expected_annual_excess=float(MARK)))
    ask(**words)
    fails(lambda: record_result(ID, 1, Evidence(Interval(MARK, MARK), None)))
    fails(lambda: record_result(ID, 1, Evidence(marked.excess, marked.excess)))
    fails(lambda: record_failure(ID, 1, "SENTINEL 87.654321"))
    record_result(ID, 1, marked)
    fails(lambda: record_result(ID, 1, marked))
    fails(lambda: close_campaign("SENTINEL"))
    authorize_opening(ID, (1,))
    fails(lambda: open_once(ID, interrupted))
    fails(lambda: record_confirmation(ID, 1, marked))
    record_confirmation_failure(ID, "interrupted")
    close_campaign(ID)
    path = file(registry.REGISTRY)
    path.write_bytes(b"SENTINEL 87.654321" * 200)
    fails(lambda: close_campaign(ID))
    assert len(errors) == 10
    # A traceback quotes the lines of this file, where the word is written: only the messages count.
    messages = [line for text in errors for line in text.splitlines() if not line.startswith(" ")]
    printed = capfd.readouterr()
    for text in (*messages, caplog.text, printed.out, printed.err):
        assert "SENTINEL" not in text and "87.65" not in text
    assert not caplog.records
