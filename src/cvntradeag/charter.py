"""The reader of a campaign charter, schema 1: the rules of a campaign, fixed before its first trial.

Effects are annual net excess returns over the benchmark, in percentage points. The execution convention is not in the
file: every charter of this schema inherits that of A0003 (invariant 3). Reading a charter gives no right to read data.
"""

import hashlib
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from types import MappingProxyType
from typing import Any

FIRST_CONFIRMATION = date(2026, 5, 1)  # earlier dates were inspected by the pilot (Need, section 5)
FALSE_PROMOTION_LIMIT, POWER_LIMIT = Decimal("0.05"), Decimal("0.80")  # A0004 invariant 3
# By section; "campaign" names the top of the file. No field name is used twice: `Charter` is flat.
FIELDS: Mapping[str, Mapping[str, type]] = {
    "campaign": {"id": str, "version": int, "claim": str, "stopping_rule": str},
    "market": {"universe": str, "benchmark": str, "cost_table": str, "capacity_usd": int},
    "periods": dict.fromkeys(("research_start", "research_end", "confirmation_start", "confirmation_end"), date),
    "effects": {"e_min": Decimal, "absolute_return_required": bool, "caps": dict},
    "errors": {"false_promotion_max": Decimal, "power_min": Decimal},
    "budgets": dict.fromkeys(("trials", "confirmation_slots", "screening_seconds", "compute_seconds"), int),
}


class CharterError(ValueError):
    """A refused charter. It names the field, never its value (A0007 invariant 1)."""

    def __init__(self, code: str, field: str) -> None:
        super().__init__(f"code={code} field={field}")
        self.code, self.field = code, field


@dataclass(frozen=True)
class Charter:
    id: str
    version: int
    claim: str
    stopping_rule: str
    universe: str
    benchmark: str
    cost_table: str
    capacity_usd: int
    research_start: date
    research_end: date
    confirmation_start: date
    confirmation_end: date
    e_min: Decimal
    absolute_return_required: bool
    caps: Mapping[str, Decimal]  # largest expected effect, by family
    false_promotion_max: Decimal
    power_min: Decimal
    trials: int
    confirmation_slots: int
    screening_seconds: int
    compute_seconds: int
    sha256: str  # of the bytes of the file


def _require(condition: bool, code: str, field: str) -> None:
    if not condition:
        raise CharterError(code, field)


def _typed(value: Any, expected: type, field: str) -> Any:
    """The value, of exactly this type: a boolean is not a number, a date with a time is not a date."""
    if expected is Decimal and type(value) is int:
        value = Decimal(value)
    _require(type(value) is expected, "charter_schema", field)
    _require(expected is not str or bool(value.strip()), "charter_schema", field)
    _require(expected is not Decimal or value.is_finite(), "charter_schema", field)
    return value


def _section(table: Any, name: str) -> dict[str, Any]:
    _require(type(table) is dict, "charter_schema", name)
    expected = FIELDS[name]
    odd = sorted(expected.keys() ^ table.keys())  # missing or unknown
    if odd:
        raise CharterError("charter_schema", f"{name}.{odd[0]}")
    return {field: _typed(table[field], kind, f"{name}.{field}") for field, kind in expected.items()}


def _caps(table: dict[str, Any]) -> Mapping[str, Decimal]:
    for family in table:
        _typed(family, str, "effects.caps")
    return MappingProxyType({family: _typed(cap, Decimal, f"effects.caps.{family}") for family, cap in table.items()})


def _parse(content: bytes) -> dict[str, Any]:
    try:
        return tomllib.loads(content.decode("utf-8"), parse_float=Decimal)
    except (ValueError, RecursionError, ArithmeticError) as error:  # the last one: an exponent out of range
        raise CharterError("charter_unreadable", "file") from error


def _check_values(charter: Charter) -> None:
    _require(charter.e_min > 0, "charter_effects", "effects.e_min")
    _require(bool(charter.caps), "charter_effects", "effects.caps")
    for family, cap in charter.caps.items():
        _require(cap > charter.e_min, "charter_effects", f"effects.caps.{family}")
    _require(0 < charter.false_promotion_max <= FALSE_PROMOTION_LIMIT, "charter_errors", "errors.false_promotion_max")
    _require(POWER_LIMIT <= charter.power_min < 1, "charter_errors", "errors.power_min")
    for section, fields in FIELDS.items():
        for field, kind in fields.items():
            _require(kind is not int or getattr(charter, field) > 0, "charter_budgets", f"{section}.{field}")
    _require(charter.research_start <= charter.research_end, "charter_periods", "periods.research_end")
    first = charter.confirmation_start
    _require(
        first > charter.research_end and first >= FIRST_CONFIRMATION, "charter_periods", "periods.confirmation_start"
    )
    _require(first <= charter.confirmation_end, "charter_periods", "periods.confirmation_end")


def parse_charter(content: bytes) -> Charter:
    """The charter in the bytes of a file, or a `CharterError`. The hash and the values come from the same bytes."""
    data = _parse(content)
    _require(type(data.get("schema")) is int and data.pop("schema") == 1, "charter_schema", "schema")
    sections = {name: data.pop(name, {}) for name in FIELDS if name != "campaign"}
    values = _section(data, "campaign")
    for name, table in sections.items():
        values |= _section(table, name)
    values |= {"caps": _caps(values["caps"]), "sha256": hashlib.sha256(content).hexdigest()}
    charter = Charter(**values)
    _check_values(charter)
    return charter


def load_charter(path: Path) -> Charter:
    try:
        content = path.read_bytes()
    except OSError as error:
        raise CharterError("charter_unreadable", "file") from error
    return parse_charter(content)
