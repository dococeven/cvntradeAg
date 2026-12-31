"""The judge starts only from the last charter that the owner merged (A0002 invariant 5)."""

import hashlib
from pathlib import Path

import pytest

from cvntradeag.anchors import require_anchored
from cvntradeag.charter import Charter, parse_charter
from cvntradeag.journal import RegistryError
from tests.conftest import CHARTER, anchor, git

SECOND = CHARTER + b"# version 2\n"
CLOSING = f"2027-01-01 dry-run registry sha256:{'0' * 64}\n"


@pytest.fixture
def charter() -> Charter:
    return parse_charter(CHARTER)


def test_an_anchored_charter_is_accepted(approved: Path, charter: Charter) -> None:
    require_anchored(charter)
    anchor(approved, SECOND, CHARTER, extra=CLOSING.replace("dry-run", "another"))
    require_anchored(charter)


@pytest.mark.parametrize(
    ("charters", "extra", "code"),
    [
        ((), "", "charter_not_anchored"),
        ((CHARTER, SECOND), "", "charter_not_anchored"),
        ((CHARTER,), CLOSING, "charter_not_anchored"),
        (
            (),
            CLOSING + f"2027-01-02 dry-run charter sha256:{hashlib.sha256(CHARTER).hexdigest()}\n",
            "charter_not_anchored",
        ),
        ((), f"2027-01-02 another charter sha256:{hashlib.sha256(CHARTER).hexdigest()}\n", "charter_not_anchored"),
        ((CHARTER,), "2027-01-01 dry-run charter\n", "anchors_unreadable"),
        ((CHARTER,), CLOSING.replace("dry-run", "another").replace("01-01", "02-31"), "anchors_unreadable"),
        ((CHARTER,), " # not a comment\n", "anchors_unreadable"),
    ],
    ids=[
        "absent",
        "superseded",
        "closed",
        "closed, then anchored again",
        "other campaign",
        "malformed",
        "no such day",
        "indented",
    ],
)
def test_any_other_state_is_refused(
    approved: Path, charter: Charter, charters: tuple[bytes, ...], extra: str, code: str
) -> None:
    anchor(approved, *charters, extra=extra)
    with pytest.raises(RegistryError, match=code):
        require_anchored(charter)


def test_an_anchor_that_the_owner_did_not_merge_does_not_count(approved: Path, charter: Charter) -> None:
    git(approved, "update-ref", "-d", "refs/remotes/origin/main")
    with pytest.raises(RegistryError, match="anchors_unreadable"):
        require_anchored(charter)  # in the working tree and on the local branch only
