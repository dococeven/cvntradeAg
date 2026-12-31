"""A journal only grows, and shows an edit."""

import json
import sqlite3
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import journal
from cvntradeag.journal import EMPTY, JUDGE, RegistryError, create, locked


@pytest.fixture
def path(tmp_path: Path) -> Path:
    file = tmp_path / "journal.sqlite"
    create(file)
    for text in ("one", "two", "three"):
        with locked(file) as lines:
            lines.append("note", text=text)
    return file


def edit(path: Path, *statements: str) -> None:
    connection = sqlite3.connect(path, autocommit=True)
    try:
        for statement in statements:
            connection.execute(statement)
    finally:
        connection.close()


def test_lines_are_read_in_order_with_their_judge(path: Path) -> None:
    with locked(path) as lines:
        assert [line.content["text"] for line in lines.lines] == ["one", "two", "three"]
        assert {line.content["judge"] for line in lines.lines} == {JUDGE}
        assert lines.head == lines.lines[-1].sha256 != EMPTY


@pytest.mark.parametrize(
    "statement",
    [
        "update line set content = '{}' where number = 1",
        "delete from line where number = 3",
        "insert or replace into line values (1, '{}', '')",
        "insert or replace into line values (3, '{}', '')",
        "insert into line values (5, '{}', '')",
    ],
)
def test_the_file_refuses_anything_but_the_next_line(path: Path, statement: str) -> None:
    with pytest.raises(sqlite3.IntegrityError, match="append_only"):
        edit(path, statement)


@pytest.mark.parametrize(
    "statement",
    [
        "update line set content = replace(content, 'two', 'TWO') where number = 2",
        "update line set sha256 = 'x' where number = 3",
        "delete from line where number = 2",
        "delete from line where number = 1",
        "update line set number = 4 where number = 3",
        "update line set number = 0 where number = 1",
    ],
)
def test_an_edit_around_the_triggers_is_seen(path: Path, statement: str) -> None:
    edit(path, "drop trigger no_update", "drop trigger no_delete", statement)
    with pytest.raises(RegistryError, match="journal_corrupt"), locked(path):
        pass


def test_a_line_rewritten_with_its_own_hash_breaks_the_next_one(path: Path) -> None:
    with locked(path) as lines:
        first, second = lines.lines[0].sha256, lines.lines[1].sha256
        text = json.dumps({**lines.lines[1].content, "text": "TWO"})
    change = f"update line set content = '{text}', sha256 = '{journal._hash(first, 2, text)}' where sha256 = '{second}'"
    edit(path, "drop trigger no_update", change)
    with pytest.raises(RegistryError, match="journal_corrupt"), locked(path):
        pass


def test_a_gap_is_seen_even_with_the_right_hashes(path: Path) -> None:
    with locked(path) as lines:
        text = json.dumps(dict(lines.lines[2].content))
        sha256 = journal._hash(lines.head, 5, text)
    edit(path, "drop trigger only_the_next", f"insert into line values (5, '{text}', '{sha256}')")
    with pytest.raises(RegistryError, match="journal_corrupt"), locked(path):
        pass


def test_a_line_whose_hash_is_right_and_whose_text_is_not_json_is_refused(path: Path) -> None:
    with locked(path) as lines:
        sha256 = journal._hash(lines.head, 4, "SENTINEL")
    edit(path, f"insert into line values (4, 'SENTINEL', '{sha256}')")
    with pytest.raises(RegistryError, match="^code=journal_corrupt$"), locked(path):
        pass


@pytest.mark.parametrize(
    "fields", [{"at": None}, {"at": "SENTINEL"}, {"at": "2026-12-31T12:00:00"}, {"judge": None}, {"judge": "x"}]
)
def test_a_line_without_its_time_or_its_judge_is_refused(path: Path, fields: dict[str, Any]) -> None:
    with locked(path) as lines:
        lines.append("note", **fields)
    with pytest.raises(RegistryError, match="^code=journal_corrupt$"), locked(path):
        pass


def test_a_block_that_fails_leaves_no_line(path: Path) -> None:
    with pytest.raises(KeyError), locked(path) as lines:
        lines.append("note", text="four")
        raise KeyError
    with locked(path) as lines:
        assert len(lines.lines) == 3


def test_an_absent_file_is_never_created_by_a_read(tmp_path: Path) -> None:
    with pytest.raises(RegistryError, match="journal_failed"), locked(tmp_path / "absent.sqlite"):
        pass
    assert not list(tmp_path.iterdir())


def test_a_file_that_exists_is_never_created_again(path: Path) -> None:
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        create(path)
    assert path.read_bytes() == before


def test_a_file_that_is_not_a_journal_is_refused(tmp_path: Path) -> None:
    file = tmp_path / "journal.sqlite"
    file.write_text("SENTINEL" * 200, encoding="utf-8")
    with pytest.raises(RegistryError, match="^code=journal_failed$"), locked(file):
        pass


def test_the_lock_is_exclusive_and_writes_reach_the_disk(path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(journal, "WAIT_SECONDS", 0.05)
    with locked(path) as lines:
        settings = [lines._connection.execute(f"pragma {name}").fetchone()[0] for name in ("synchronous", "fullfsync")]
        assert settings == [3, 1]  # extra, on
        with pytest.raises(RegistryError, match="campaign_busy"), locked(path):
            pass
