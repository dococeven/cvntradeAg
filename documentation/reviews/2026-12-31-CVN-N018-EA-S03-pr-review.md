# PR review — `CVN-N018-EA-S03` — PR #22 — Charter and reference verdicts frozen before the judge

**Story**: `CVN-N018-EA-S03` · **PR**: #22 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-EA-S03-charter-baseline-plan.md` · **Date**: 2026-12-31 · **Revision**: 1 · **Size**: 386 lines, ~5,400 tokens
**Reviewed base**: `92119997751046bbf8b1b34bb96713aa334bd7be` · **Reviewed content**: commit `5b21099deabaaf33285ad96e2891ce4c10c3f141`. What follows it adds this dossier with no other change; the last commit is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every figure of the charter and of the table is invented.

## 1. What changed

First Story of M1. No judge exists yet. This PR fixes what the judge will read and what it must answer: a strict reader of a campaign charter, one dummy charter, and eleven reference verdicts. It also completes the CI check of the ADR index, records that the pilot of 2026-12-26 cannot be replayed, and enters `CVN-N018-EG-S08` (milestone M1b) in the Need. Nothing here computes a verdict, reads market data or calls a model.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `CLAUDE.md` | +1/−1 | control | State after M0 |
| `documentation/epics/CVN-N018-EF-research-agents.md` | +1/−1 | low | The rule on agent Stories |
| `documentation/epics/CVN-N018-EG-first-economic-research.md` | +3/−2 | low | Row G8 |
| `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` | +3/−0 | low | M1b and its rule |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +10/−4 | low | Obligations carried |
| `documentation/process/COMMITTEE_CONTEXT.md` | +6/−3 | control | Version 8, in part 2 of the review file |
| `documentation/reviews/2026-12-31-CVN-N018-EA-S03-charter-baseline-plan.md` | +256/−0 | low | The approved plan |
| `documentation/stories/CVN-N018-EA-S03.md` | +43/−0 | low | Records |
| `scripts/hygiene.py` | +13/−4 | control | E4 |
| `scripts/tests/test_hygiene.py` | +33/−9 | control | Three tests added; the fixture gets statuses and founding ADRs; no assertion removed, two file names changed |
| `src/cvntradeag/charter.py` | +134/−0 | critical | E1, E2 |
| `tests/controls/dry_run_charter.toml` | +34/−0 | critical | The text of §3.3 of the plan |
| `tests/controls/reference_verdicts.json` | +17/−0 | critical | E3 |
| `tests/controls/test_reference.py` | +55/−0 | control | E3 |
| `tests/test_charter.py` | +121/−0 | control | §4 |

**Maintenance delta**: `production +147/−4 | tests +260/−9 | docs +323/−11 | files +7/−0 | dependencies +0/−0`

## 2. Sensitive paths touched

- `src/cvntradeag/charter.py`: the rules of a campaign enter the laboratory here.
- `tests/controls/`: the two frozen files and their test.
- `scripts/hygiene.py`: the `adr_index` rule of the required check `repo-hygiene`. One narrow case is given up: §5, last point.
- `CLAUDE.md`, `COMMITTEE_CONTEXT.md`: state after M0. The context given with this dossier is the updated one, version 8.

## 3. Conformance to the plan

| Plan item | Where | Status |
|---|---|---|
| Table committed alone and first (§3.1) | Commit `81cf48b`, before any code of the branch | done |
| Reader and its six codes (§3.3) | `charter.py`, E1 and E2 | done |
| Dummy charter (§3.3) | `dry_run_charter.toml`, the text of the plan, extracted from it by a script | done |
| Frozen by hash (§3.3) | `test_reference.py`, E3 | done |
| Pilot not replayed, gap recorded (§3.4) | Story, "Gap of the pilot" | done |
| Eleven cases (§3.5) | `reference_verdicts.json`, E3 | done |
| Founding ADRs and statuses (§3.6) | `hygiene.py`, E4 | done |
| `CVN-N018-EG-S08` in the Need (§3.7) | Need, Epics EF and EG | done |

**Recommendations of the plan review** (session `9c98ca7a`):

| Recommendation | Treatment |
|---|---|
| Hash and parse the same bytes | Done: one read, E2 |
| Compare the frozen table with the eleven reviewed rows before accepting its hash | Done by a script that reads both files: 11 rows, all equal |
| Dated source for Python and TOML | The documentation of Python 3.14.11, read on 2026-12-31: `tomllib` parses TOML 1.0.0, and `parse_float` receives the text of each float |
| Schema 1 inherits the execution convention of A0003 | Written in the module |
| Protected dates enforced before any real read | Carried to Epic B: the reader accepts a research period that ends after 2026-05-01 |
| Absolute-return condition; R02 and R08 as a pair | Carried to `CVN-N018-EC-S01` and `CVN-N018-EC-S02` |
| Protocol of `CVN-N018-EG-S08` | Carried to it |
| The Story in the inventory | Done, §1 |

## 4. Tests and evidence

- CI on the reviewed content: `qa` and `repo-hygiene` pass (run 52866575743). `guardrails` fails on G3 and G5 alone, both for the missing evidence block, as expected before this review.
- CodeRabbit: no actionable comment.
- **Reader**: 6 values at a limit are accepted; 36 changes are refused, each with the expected code and field, and a message that holds neither value nor text of the file.
- **Broken rules**: 38 rules or frozen values were broken one at a time in a copy of the repository; the tests detect all 38. Two copies left unbroken pass, so the detection does not come from the copy.
- **Whole suite, locally**: 381 tests and 125 tests of the scripts.
- **Obligation met**: `CLAUDE.md` and `COMMITTEE_CONTEXT.md` say that M0 is over.

No test reads real market data or sealed data, calls the network or needs a real key.

**What this does not show.** The table checks a decision rule, not a statistical method: it says nothing on error rates, power or a real `MDE`. No test runs it against a judge, because none exists.

## 5. Departures from the plan

None on the rules. Three precisions:

- An unknown section is reported as `campaign.<name>`, because the reader treats the top of the file as a section called `campaign`. The plan asks for the field to be named and does not say how.
- `adr_index` now refuses a repository without an index in every case. Before, it accepted one without any ADR, so that deleting everything passed.
- `adr_index` reads an ADR from its row of the table. An ADR linked elsewhere on the page only is now "not in index". In return, a link to a missing file outside the table is no longer reported; the index has no such link today.

## 6. Critical excerpts

**E1** — the checks of the values. `src/cvntradeag/charter.py`, lines 101–116:

```text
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
```

**E2** — types, fields and reading. `src/cvntradeag/charter.py`, lines 17–35:

```text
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
```

`src/cvntradeag/charter.py`, lines 64–98:

```text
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
```

`src/cvntradeag/charter.py`, lines 119–134:

```text
def load_charter(path: Path) -> Charter:
    """The charter in the file, or a `CharterError`. The hash and the values come from the same bytes."""
    try:
        content = path.read_bytes()
    except OSError as error:
        raise CharterError("charter_unreadable", "file") from error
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
```

**E3** — the frozen files. `tests/controls/reference_verdicts.json`, lines 1–17:

```text
{
  "e_min": 2,
  "cap": 10,
  "cases": [
    {"id": "R01", "expected_effect": 4, "mde": 6, "missing": [], "interval": null, "verdict": "INFEASIBLE"},
    {"id": "R02", "expected_effect": 6, "mde": 6, "missing": [], "interval": [3, 9], "verdict": "PROMOTE"},
    {"id": "R03", "expected_effect": 8, "mde": 2, "missing": [], "interval": null, "verdict": "INFEASIBLE"},
    {"id": "R04", "expected_effect": 12, "mde": 6, "missing": [], "interval": null, "verdict": "INFEASIBLE"},
    {"id": "R05", "expected_effect": 8, "mde": 6, "missing": ["data_rights"], "interval": null, "verdict": "INFEASIBLE"},
    {"id": "R06", "expected_effect": 8, "mde": 6, "missing": [], "interval": [-1, 5], "verdict": "INCONCLUSIVE"},
    {"id": "R07", "expected_effect": 8, "mde": 6, "missing": [], "interval": [-3, 1], "verdict": "KILL"},
    {"id": "R08", "expected_effect": 8, "mde": 6, "missing": [], "interval": [3, 9], "verdict": "PROMOTE"},
    {"id": "R09", "expected_effect": 8, "mde": 6, "missing": [], "interval": [-3, 2], "verdict": "INCONCLUSIVE"},
    {"id": "R10", "expected_effect": 8, "mde": 6, "missing": [], "interval": [2, 8], "verdict": "INCONCLUSIVE"},
    {"id": "R11", "expected_effect": 8, "mde": 6, "missing": [], "interval": [2.5, 5], "verdict": "PROMOTE"}
  ]
}
```

`tests/controls/test_reference.py`, lines 14–55:

```text
FROZEN = {
    CHARTER: "36e2aff78201d5433f48d53cee9288224869cf2700411d7c481e4cef731dff03",  # pragma: allowlist secret
    REFERENCE: "fd16505e2d365ecffdaa72f1f87696f6b7d6a211cdf0a37e69468dc62b307eca",  # pragma: allowlist secret
}


def reference() -> Any:
    return parse(REFERENCE.read_text(encoding="utf-8"))


def cases() -> dict[str, dict[str, Any]]:
    table = reference()["cases"]
    by_id = {case["id"]: case for case in table}
    assert len(by_id) == len(table) == 11
    return by_id


@pytest.mark.parametrize("path", FROZEN, ids=lambda path: path.name)
def test_the_file_is_the_reviewed_one(path: Path) -> None:
    """A change goes back to the committee with a new version of the charter, or a corrected case."""
    assert hashlib.sha256(path.read_bytes()).hexdigest() == FROZEN[path]


def test_the_table_uses_the_thresholds_of_the_charter() -> None:
    table = reference()
    charter = load_charter(CHARTER)
    assert (table["e_min"], [table["cap"]]) == (charter.e_min, list(charter.caps.values()))


def test_a_refusal_reveals_no_performance_and_every_verdict_is_covered() -> None:
    for case in cases().values():
        assert (case["interval"] is None) == (case["verdict"] == "INFEASIBLE")
        assert case["interval"] is None or case["interval"][0] < case["interval"][1]
    assert {case["verdict"] for case in cases().values()} == {"INFEASIBLE", "KILL", "INCONCLUSIVE", "PROMOTE"}


def test_the_four_cases_of_a0004_are_there() -> None:
    table = cases()
    assert (table["R01"]["expected_effect"], table["R01"]["verdict"]) == (4, "INFEASIBLE")
    given = {name: (table[name]["interval"], table[name]["verdict"]) for name in ("R06", "R07", "R08")}
    assert given == {"R06": ([-1, 5], "INCONCLUSIVE"), "R07": ([-3, 1], "KILL"), "R08": ([3, 9], "PROMOTE")}
    assert {table[name]["mde"] for name in ("R01", *given)} == {6}
```

**E4** — the ADR index. `scripts/hygiene.py`, lines 92–113:

```text
ADR_FILE = re.compile(r"^A[0-9]{4}[^/]*\.md$")
ADR_ROW = re.compile(r"^\|.*\]\((?:\./)?(A[0-9]{4}[^)/\s]*\.md)\)\s*\|.*\|\s*(\w*)[^|]*\|\s*$", re.MULTILINE)
ADR_STATUS = re.compile(r"^\*\*Status\*\*: (draft|active)\s*$", re.MULTILINE)
FOUNDING_ADRS = ("A0002", "A0003", "A0004")  # plan of CVN-N018-EA-S03, §3.6


def check_adr_index(root: Path, files: list[str], policy: Policy) -> list[str]:
    prefix = ADR_DIR_REL + "/"
    adrs = {f[len(prefix) :] for f in files if f.startswith(prefix) and ADR_FILE.match(f[len(prefix) :])}
    index_path = root / ADR_DIR_REL / "index.md"
    if not index_path.exists():
        return ["documentation/adr/index.md missing"]
    statuses = dict(ADR_ROW.findall(index_path.read_text(encoding="utf-8")))
    listed = statuses.keys()
    problems = [f"not in index: {a}" for a in sorted(adrs - listed)]
    problems += [f"listed but missing: {a}" for a in sorted(listed - adrs)]
    problems += [f"founding ADR missing: {f}" for f in FOUNDING_ADRS if not any(a.startswith(f + "-") for a in adrs)]
    for adr in sorted(adrs & listed):
        status = ADR_STATUS.search((root / prefix / adr).read_text(encoding="utf-8"))
        if status is None or statuses[adr] != status[1]:
            problems.append(f"status missing, unknown or not that of the index: {adr}")
    return problems
```

**E5** — the limits accepted and refused. `tests/test_charter.py`, lines 42–113:

```text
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
```

Full diff: `git diff --no-ext-diff --no-color --full-index 92119997751046bbf8b1b34bb96713aa334bd7be 5b21099deabaaf33285ad96e2891ce4c10c3f141`, SHA-256 of its output `9a312b543516dceda4ae4adc8f2043ae40afd9e88b168ab5380ca31d71de85c8`. This dossier is not in it: it is added after.

## 7. Question for the committee

1. Does the reader refuse every charter that the plan refuses, and does it accept nothing by default?
2. Are the frozen table and the dummy charter those of the approved plan, and is a silent change of either impossible?
3. Is the `adr_index` check stronger than before, without a new way to pass?
4. Do the Need and the context say correctly what M0 did and did not show, and what the pilot leaves unproved?

---

## Verdict

**Verdict**: pending · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
