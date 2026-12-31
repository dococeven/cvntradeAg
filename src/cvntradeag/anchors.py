"""The owner's approval of a campaign: the hash of its charter in the anchors of the default branch (A0002)."""

import re
import subprocess
from datetime import date
from pathlib import Path

from cvntradeag.charter import Charter
from cvntradeag.journal import RegistryError

REPOSITORY = Path(__file__).resolve().parents[2]
# The local copy of the remote branch. The caller fetches it first: the judge has no network.
ANCHORS = "refs/remotes/origin/main:anchors/anchors.txt"
CAMPAIGN = r"[a-z0-9][a-z0-9-]{0,62}"
ANCHOR = re.compile(rf"([0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}) ({CAMPAIGN}) (charter|registry) sha256:([0-9a-f]{{64}})")


def _is_date(text: str) -> bool:
    try:
        return bool(date.fromisoformat(text))
    except ValueError:
        return False


def require_anchored(charter: Charter) -> None:
    """The last charter anchored for this campaign is this one, and the campaign is not closed."""
    command = ["git", "-C", str(REPOSITORY), "show", ANCHORS]
    try:
        text = subprocess.run(command, capture_output=True, check=True).stdout.decode("utf-8")
    except OSError, subprocess.CalledProcessError, UnicodeDecodeError:
        raise RegistryError("anchors_unreadable") from None
    mine = []
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        anchor = ANCHOR.fullmatch(line)
        if anchor is None or not _is_date(anchor[1]):
            raise RegistryError("anchors_unreadable")
        if anchor[2] == charter.id:
            mine.append((anchor[3], anchor[4]))
    if not mine or mine[-1] != ("charter", charter.sha256) or any(kind == "registry" for kind, _ in mine):
        raise RegistryError("charter_not_anchored")
