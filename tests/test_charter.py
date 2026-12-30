"""The reader of a charter: the dummy charter is accepted, and each rule refuses at its limit."""

import hashlib
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from cvntradeag.charter import CharterError, load_charter

DRY_RUN = Path(__file__).parent / "controls" / "dry_run_charter.toml"


def write(folder: Path, *changes: tuple[str, str]) -> Path:
    text = DRY_RUN.read_text(encoding="utf-8")
    for old, new in changes:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    path = folder / "charter.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_the_dummy_charter_is_read_exactly() -> None:
    charter = load_charter(DRY_RUN)
    assert (charter.id, charter.version, charter.trials, charter.confirmation_slots) == ("dry-run", 1, 3, 1)
    assert (charter.e_min, dict(charter.caps)) == (Decimal(2), {"dummy-family": Decimal(10)})
    assert (charter.false_promotion_max, charter.power_min) == (Decimal("0.05"), Decimal("0.80"))
    assert (charter.research_end, charter.confirmation_start) == (date(2026, 4, 30), date(2027, 1, 1))
    assert charter.absolute_return_required is False
    assert charter.sha256 == hashlib.sha256(DRY_RUN.read_bytes()).hexdigest()


def test_a_comment_changes_the_hash_and_nothing_else(tmp_path: Path) -> None:
    commented = load_charter(write(tmp_path, ("schema = 1", "# a comment\nschema = 1")))
    original = load_charter(DRY_RUN)
    assert commented.sha256 != original.sha256
    assert (commented.id, commented.caps) == (original.id, original.caps)


ACCEPTED = {
    "a whole number": ("e_min = 2.0", "e_min = 2"),
    "a cap just above e_min": ("dummy-family = 10.0", "dummy-family = 2.01"),
    "a period of one day": ("confirmation_end = 2027-12-31", "confirmation_end = 2027-01-01"),
    "the first fresh date": ("confirmation_start = 2027-01-01", "confirmation_start = 2026-05-01"),
    "a stricter error": ("false_promotion_max = 0.05", "false_promotion_max = 0.01"),
    "a higher power": ("power_min = 0.80", "power_min = 0.99"),
}


@pytest.mark.parametrize("change", ACCEPTED.values(), ids=ACCEPTED)
def test_a_value_at_its_limit_is_accepted(tmp_path: Path, change: tuple[str, str]) -> None:
    load_charter(write(tmp_path, change))


SCHEMA, EFFECTS, ERRORS = "charter_schema", "charter_effects", "charter_errors"
BUDGETS, PERIODS, UNREADABLE = "charter_budgets", "charter_periods", "charter_unreadable"
REFUSED = [
    ("schema = 1", "schema = 1 1", UNREADABLE, "file"),
    ("e_min = 2.0", "e_min = 1e99999999999999999999", UNREADABLE, "file"),
    ("schema = 1", "", SCHEMA, "schema"),
    ("schema = 1", "schema = 2", SCHEMA, "schema"),
    ("schema = 1", "schema = true", SCHEMA, "schema"),
    ("version = 1", "", SCHEMA, "campaign.version"),
    ("version = 1", "version = 1\nextra = 777", SCHEMA, "campaign.extra"),
    ("trials = 3", "trials = 3\nextra = 777", SCHEMA, "budgets.extra"),
    ("trials = 3", "", SCHEMA, "budgets.trials"),
    ("trials = 3", "trials = true", SCHEMA, "budgets.trials"),
    ("trials = 3", "trials = 3.0", SCHEMA, "budgets.trials"),
    ("absolute_return_required = false", "absolute_return_required = 0", SCHEMA, "effects.absolute_return_required"),
    ('id = "dry-run"', 'id = " "', SCHEMA, "campaign.id"),
    ("e_min = 2.0", "e_min = nan", SCHEMA, "effects.e_min"),
    ("e_min = 2.0", "e_min = true", SCHEMA, "effects.e_min"),
    ("dummy-family = 10.0", "dummy-family = inf", SCHEMA, "effects.caps.dummy-family"),
    ("dummy-family = 10.0", '"" = 10.0', SCHEMA, "effects.caps"),
    ("2026-04-30", "2026-04-30T00:00:00", SCHEMA, "periods.research_end"),
    ("[effects.caps]\ndummy-family = 10.0", "caps = 777", SCHEMA, "effects.caps"),
    ("[market]", "[markets]", SCHEMA, "campaign.markets"),
    ("e_min = 2.0", "e_min = 0.0", EFFECTS, "effects.e_min"),
    ("dummy-family = 10.0", "", EFFECTS, "effects.caps"),
    ("dummy-family = 10.0", "dummy-family = 2.0", EFFECTS, "effects.caps.dummy-family"),
    ("false_promotion_max = 0.05", "false_promotion_max = 0.0", ERRORS, "errors.false_promotion_max"),
    ("false_promotion_max = 0.05", "false_promotion_max = 0.0501", ERRORS, "errors.false_promotion_max"),
    ("power_min = 0.80", "power_min = 0.7999", ERRORS, "errors.power_min"),
    ("power_min = 0.80", "power_min = 1.0", ERRORS, "errors.power_min"),
    ("version = 1", "version = 0", BUDGETS, "campaign.version"),
    ("capacity_usd = 10000", "capacity_usd = 0", BUDGETS, "market.capacity_usd"),
    ("trials = 3", "trials = 0", BUDGETS, "budgets.trials"),
    ("confirmation_slots = 1", "confirmation_slots = 0", BUDGETS, "budgets.confirmation_slots"),
    ("screening_seconds = 60", "screening_seconds = 0", BUDGETS, "budgets.screening_seconds"),
    ("compute_seconds = 600", "compute_seconds = -1", BUDGETS, "budgets.compute_seconds"),
    ("research_start = 2020-01-01", "research_start = 2026-05-01", PERIODS, "periods.research_end"),
    ("research_end = 2026-04-30", "research_end = 2027-01-01", PERIODS, "periods.confirmation_start"),
    ("confirmation_end = 2027-12-31", "confirmation_end = 2026-12-31", PERIODS, "periods.confirmation_end"),
]


@pytest.mark.parametrize(("old", "new", "code", "field"), REFUSED, ids=[new or f"no {old}" for old, new, *_ in REFUSED])
def test_a_broken_rule_is_refused_with_its_code_and_field(
    tmp_path: Path, old: str, new: str, code: str, field: str
) -> None:
    with pytest.raises(CharterError) as refusal:
        load_charter(write(tmp_path, (old, new)))
    assert (refusal.value.code, refusal.value.field) == (code, field)
    assert str(refusal.value) == f"code={code} field={field}"  # never the value


def test_confirmation_never_uses_an_inspected_date(tmp_path: Path) -> None:
    """2026-04-30 comes after the end of research here: only the first fresh date refuses it."""
    path = write(tmp_path, ("research_end = 2026-04-30", "research_end = 2026-04-01"), ("2027-01-01", "2026-04-30"))
    with pytest.raises(CharterError, match="code=charter_periods field=periods.confirmation_start"):
        load_charter(path)


def test_a_file_that_is_absent_or_not_utf_8_is_refused(tmp_path: Path) -> None:
    not_utf_8 = tmp_path / "charter.toml"
    not_utf_8.write_bytes(b"\xff")
    for path in (tmp_path / "absent.toml", not_utf_8):
        with pytest.raises(CharterError, match="code=charter_unreadable field=file"):
            load_charter(path)
