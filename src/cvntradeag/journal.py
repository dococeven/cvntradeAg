"""A file to which lines are only added: the registry of a campaign, and the access log of its sealed data (A0002).

One SQLite file. The hash of a line covers the line before it, so an edit or a gap is seen. The removal of the last
lines is not. Both files are read through SQLite only: closing them otherwise would drop the locks of the process.
"""

import hashlib
import json
import re
import sqlite3
from collections.abc import Iterator, Mapping
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, cast

EMPTY = "0" * 64  # the hash before the first line
SHA256 = re.compile(r"[0-9a-f]{64}")
WAIT_SECONDS = 5.0  # for the write lock
SCHEMA = """
begin;
create table line (number integer primary key, content text not null, sha256 text not null) strict;
create trigger only_the_next before insert on line
    when new.number is not (select coalesce(max(number), 0) + 1 from line)
    begin select raise(abort, 'append_only'); end;
create trigger no_update before update on line begin select raise(abort, 'append_only'); end;
create trigger no_delete before delete on line begin select raise(abort, 'append_only'); end;
commit;
"""
MODULES = ("admission", "anchors", "charter", "journal", "reader", "registry", "replay", "verdict")
JUDGE = hashlib.sha256(b"".join(Path(__file__).with_name(f"{name}.py").read_bytes() for name in MODULES)).hexdigest()


class RegistryError(Exception):
    """An operation that stops. The code is stable and quotes nothing (A0008 invariant 3)."""

    def __init__(self, code: str) -> None:
        super().__init__(f"code={code}")
        self.code = code


@dataclass(frozen=True)
class Line:
    content: Mapping[str, Any]
    sha256: str


@contextmanager
def _coded() -> Iterator[None]:
    try:
        yield
    except sqlite3.Error as error:
        busy = getattr(error, "sqlite_errorcode", 0) & 0xFF == sqlite3.SQLITE_BUSY
        raise RegistryError("campaign_busy" if busy else "journal_failed") from None


def _hash(previous: str, number: int, text: str) -> str:
    return hashlib.sha256(f"{previous}\n{number}\n{text}".encode()).hexdigest()


def is_sha256(value: Any) -> bool:
    return type(value) is str and SHA256.fullmatch(value) is not None


def _parse(text: str) -> Mapping[str, Any]:
    """The content of a line, with the fields that every line has: its kind, its UTC time, the version of the judge."""
    try:
        content = json.loads(text)
        dated = datetime.fromisoformat(content["at"]).utcoffset() == timedelta(0)
        if not dated or not is_sha256(content["judge"]) or type(content["kind"]) is not str:
            raise ValueError
    except ValueError, LookupError, TypeError:
        raise RegistryError("journal_corrupt") from None
    return cast("Mapping[str, Any]", content)


class Journal:
    """The lines of a file whose write lock is held. A line is kept only if the block of `locked` ends normally."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self.lines: list[Line] = []
        rows = connection.execute("select number, content, sha256 from line order by number").fetchall()
        for expected, (number, text, sha256) in enumerate(rows, 1):
            if number != expected or sha256 != _hash(self.head, number, text):
                raise RegistryError("journal_corrupt")
            self.lines.append(Line(_parse(text), sha256))

    @property
    def head(self) -> str:
        return self.lines[-1].sha256 if self.lines else EMPTY

    def append(self, kind: str, **fields: Any) -> Line:
        content = {"kind": kind, "at": datetime.now(UTC).isoformat(), "judge": JUDGE, **fields}
        text, number = json.dumps(content, sort_keys=True), len(self.lines) + 1
        line = Line(json.loads(text), _hash(self.head, number, text))
        self._connection.execute("insert into line values (?, ?, ?)", (number, text, line.sha256))
        self.lines.append(line)
        return line


def create(path: Path) -> None:
    """A new file, never one that exists."""
    path.touch(mode=0o600, exist_ok=False)
    with _coded(), closing(sqlite3.connect(path, autocommit=True)) as connection:
        connection.executescript(SCHEMA)


@contextmanager
def locked(path: Path) -> Iterator[Journal]:
    """Take the write lock before the first read, and keep it to the end: nobody can write between them."""
    uri = f"{path.as_uri()}?mode=rw"  # a file that is absent is an error, not a new journal
    # Closed without a commit, SQLite undoes the lines of this block.
    with _coded(), closing(sqlite3.connect(uri, uri=True, autocommit=True, timeout=WAIT_SECONDS)) as connection:
        connection.execute("pragma synchronous = extra")
        connection.execute("pragma fullfsync = on")
        connection.execute("begin immediate")
        yield Journal(connection)
        connection.execute("commit")
