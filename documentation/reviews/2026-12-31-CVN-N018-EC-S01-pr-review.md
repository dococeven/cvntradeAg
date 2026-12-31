# PR review — `CVN-N018-EC-S01` — PR #29 — Admission filter before any debit

**Story**: `CVN-N018-EC-S01` · **PR**: #29 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-EC-S01-admission-filter-plan.md` · **Date**: 2026-12-31 · **Revision**: 1 · **Size**: 337 lines, ~4,200 tokens
**Reviewed base**: `66d5b7f8b15616f9b5d9462924c3d30d2e321d3b` · **Reviewed content**: commit `b75b9d993681ff79edcdd627432b18c0740fc4f5`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every effect is invented.

## 1. What changed

The first part of the judge: one pure function that says, before any trial is spent, whether a hypothesis may be tried, and gives every reason when it may not. It reads no data, debits nothing and writes no log line. No verdict other than `INFEASIBLE` is computed.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `CLAUDE.md` | +1/−1 | control | One sentence of the status |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +7/−0 | low | Four obligations carried |
| `documentation/process/COMMITTEE_CONTEXT.md` | +3/−2 | control | Version 9, in part 2 of the review file |
| `documentation/reviews/2026-12-31-CVN-N018-EC-S01-admission-filter-plan.md` | +186/−0 | low | The approved plan |
| `documentation/stories/CVN-N018-EA-S03.md` | +3/−2 | low | Closing record of the previous Story |
| `documentation/stories/CVN-N018-EC-S01.md` | +38/−0 | low | Records |
| `src/cvntradeag/admission.py` | +99/−0 | critical | E1, E2 |
| `tests/controls/test_reference.py` | +19/−0 | control | E4; the frozen files do not change |
| `tests/test_admission.py` | +110/−0 | control | E3 |

No control, assertion or validation is removed.

**Maintenance delta**: `production +99/−0 | tests +129/−0 | docs +238/−5 | files +4/−0 | dependencies +0/−0`

## 2. Sensitive paths touched

- `src/cvntradeag/admission.py`: the admission gate (A0004 invariants 1, 2 and 5).
- `tests/controls/test_reference.py`: one test added. `reference_verdicts.json` and `dry_run_charter.toml` do not change, and their hashes are still tested.
- `CLAUDE.md`, `COMMITTEE_CONTEXT.md`: the filter exists, the rest of the judge does not. The context given with this dossier is the updated one, version 9.

## 3. Conformance to the plan

| Plan item | Where | Status |
|---|---|---|
| An empty tuple admits; a closed list of reasons, one remedy each (§3.3) | E1, E2 | done |
| `Screening` without a default; no `MDE` only if the judge is not qualified (§3.3) | E1, E2 | done |
| Every reason, in order; `effect_below_mde` only if the `MDE` means something (§3.3) | E2, E3 | done |
| Equality with the `MDE` and with the cap admits; exact decimals (§3.3) | E2, E3 | done |
| A malformed request is an error that names the field, never its value (§3.4) | E1, E2, E3 | done |
| No budget, registry, file, result or log (§3.5) | The signature and the imports, E1 and E2 | done |
| Obligations for `CVN-N018-ED-S01` and `CVN-N018-EC-S04` (§3.6) | `CLAUDE_CODE_SESSIONS.md` | done |
| Tests 1 to 6 (§7) | E3, E4 | done |
| Broken rules (§7, item 7) | §4 | done |

**Recommendations of the plan review** (session `a44c3471`):

| Recommendation | Treatment |
|---|---|
| Six boundary examples in the tests | All six are in E3 |
| Check finiteness before any comparison; dated source on NaN | Done: the whole request is checked first (E2). The malformed requests are tested with the traps of the decimal context cleared, where a comparison with NaN is false instead of an exception. Source: §4 |
| Bind an admission to one hypothesis, one screening and one charter; keep the justification of a revised effect | Carried to `CVN-N018-ED-S01`: "an admission of A never pays for B" |

## 4. Tests and evidence

- CI on the reviewed content: `qa` and `repo-hygiene` pass (run 52953910581). `guardrails` fails on the missing evidence block alone, as expected before this review.
- CodeRabbit: one minor comment, on the record of the broken rules, asked by the plan and absent from the PR description. Treated: the description now has it, and so does this section. No comment on the code.
- **Control**: on the eleven frozen cases, R01, R03, R04 and R05 are refused, each with the one reason of the plan; the seven others are admitted (E4).
- **Broken rules**: 22 changes were made one at a time in a copy: each comparison removed or moved to the other side of its limit, each check of a type or of finiteness loosened, the order changed. The tests detect all 22; the unbroken copy passes. The first pass detected 21: the test of the prerequisites took their order from the code. It now writes the four names itself.
- **Grid**: the code against a second writing of the rule, on the size of the grid of the plan review. 16 combinations of prerequisites, 2 families, 11 effects and 8 states of the `MDE`: 2,640 well-formed requests, 12 admitted, no difference in the reasons or their order. The 176 requests with a qualified judge and no `MDE` all raise the error. One-shot, not committed.
- **Whole suite, locally**: 450 tests and 133 tests of the scripts.
- **NaN**: the documentation of Python 3.14.11 (`library/decimal`, read on 2026-12-31) says that an ordering comparison with a NaN raises `InvalidOperation`, and is false if this signal is not trapped. The filter compares nothing before it has checked that the numbers are finite.

No test reads real market data or sealed data, calls the network or needs a real key.

**What this does not show.** That a declared prerequisite is true, that the `MDE` is right, or that every debit follows an admission (K2). Owners: Epics B and E, `CVN-N018-EC-S04`, `CVN-N018-ED-S01`.

## 5. Departures from the plan

None.

## 6. Critical excerpts

**E1** — reasons, remedies, error and screening. `src/cvntradeag/admission.py`, lines 1–61:

```text
"""The admission filter of the judge: whether a hypothesis may be tried at all, before any trial is spent (A0004).

It receives no budget, data or result, and writes nothing, not even a log line: a refusal is a verdict (A0008).
"""

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from cvntradeag.charter import Charter


class Reason(StrEnum):
    """In the order in which reasons are given. The first four are the prerequisites, named as in `Screening`."""

    DATA_RIGHTS = "data_rights"
    COVERAGE = "coverage"
    CAUSALITY = "causality"
    JUDGE_QUALIFIED = "judge_qualified"
    MDE_NOT_ABOVE_E_MIN = "mde_not_above_e_min"
    FAMILY_UNKNOWN = "family_unknown"
    EFFECT_ABOVE_CAP = "effect_above_cap"
    EFFECT_BELOW_MDE = "effect_below_mde"


PREREQUISITES = (Reason.DATA_RIGHTS, Reason.COVERAGE, Reason.CAUSALITY, Reason.JUDGE_QUALIFIED)
REMEDIES: Mapping[Reason, str] = MappingProxyType(
    {
        Reason.DATA_RIGHTS: "Establish the right to use the data, then apply again.",
        Reason.COVERAGE: "Establish that the data covers the universe and the periods, then apply again.",
        Reason.CAUSALITY: "Make the strategy pass the causal checks, then apply again.",
        Reason.JUDGE_QUALIFIED: "Qualify the release of the judge, then apply again.",
        Reason.MDE_NOT_ABOVE_E_MIN: "Correct and requalify the judge: its procedure does not test against E_min.",
        Reason.FAMILY_UNKNOWN: "Use a family of the charter, or wait for a charter that declares this one.",
        Reason.EFFECT_ABOVE_CAP: "Justify an effect within the cap, which does not change during the campaign.",
        Reason.EFFECT_BELOW_MDE: "Get more data or a less noisy design, so that the MDE falls. "
        "A larger expected effect needs a new independent justification.",
    }
)


class AdmissionError(ValueError):
    """A malformed request, which is not a refusal. It names the field, never its value (A0007 invariant 1)."""

    def __init__(self, field: str) -> None:
        super().__init__(f"code=admission_request field={field}")
        self.field = field


@dataclass(frozen=True)
class Screening:
    """What the judge established before the trial. Effects are on the scale and horizon of the charter."""

    data_rights: bool
    coverage: bool
    causality: bool
    judge_qualified: bool
    mde: Decimal | None  # for the family; None only if the judge is not qualified
```

**E2** — the checks and the rule. `src/cvntradeag/admission.py`, lines 64–99:

```text
def _require(condition: bool, field: str) -> None:
    if not condition:
        raise AdmissionError(field)


def _is_effect(value: Any) -> bool:
    return type(value) is Decimal and value.is_finite()


def _check_request(family: str, expected_effect: Decimal, screening: Screening) -> None:
    """Before any comparison: that of a NaN raises or is false, depending on the decimal context."""
    _require(type(family) is str and bool(family.strip()), "family")
    _require(_is_effect(expected_effect), "expected_effect")
    for name in PREREQUISITES:
        _require(type(getattr(screening, name)) is bool, name)
    _require(_is_effect(screening.mde) or (screening.mde is None and not screening.judge_qualified), "mde")


def refusal_reasons(
    charter: Charter, family: str, expected_effect: Decimal, screening: Screening
) -> tuple[Reason, ...]:
    """Every reason to refuse, in the order of `Reason`. Empty: admitted. Otherwise the verdict is `INFEASIBLE`."""
    _check_request(family, expected_effect, screening)
    mde, cap = screening.mde, charter.caps.get(family)
    mde_too_low = mde is not None and mde <= charter.e_min
    reasons = [name for name in PREREQUISITES if not getattr(screening, name)]
    if mde_too_low:
        reasons.append(Reason.MDE_NOT_ABOVE_E_MIN)
    if cap is None:
        reasons.append(Reason.FAMILY_UNKNOWN)
    elif expected_effect > cap:
        reasons.append(Reason.EFFECT_ABOVE_CAP)
    # An MDE that is not qualified, or not above E_min, means nothing: a comparison with it would be a false reason.
    if mde is not None and screening.judge_qualified and not mde_too_low and expected_effect < mde:
        reasons.append(Reason.EFFECT_BELOW_MDE)
    return tuple(reasons)
```

**E3** — the tests of the rules. `tests/test_admission.py`, lines 1–110:

```text
"""The rules of the admission filter, at each limit and beside it. The reference cases are in `tests/controls/`."""

from dataclasses import replace
from decimal import Decimal, localcontext
from itertools import product
from pathlib import Path
from typing import Any

import pytest

from cvntradeag.admission import REMEDIES, AdmissionError, Reason, Screening, refusal_reasons
from cvntradeag.charter import load_charter

CHARTER = load_charter(Path(__file__).parent / "controls" / "dry_run_charter.toml")  # E_min 2, cap 10
FAMILY = "dummy-family"
NAMES = ("data_rights", "coverage", "causality", "judge_qualified")
STEP = Decimal("1e-20")
READY = Screening(data_rights=True, coverage=True, causality=True, judge_qualified=True, mde=Decimal(6))
UNQUALIFIED = replace(READY, judge_qualified=False)


def reasons(effect: str | Decimal, screening: Screening = READY, family: str = FAMILY) -> tuple[str, ...]:
    return refusal_reasons(CHARTER, family, Decimal(effect), screening)


def with_mde(mde: str | Decimal) -> Screening:
    return replace(READY, mde=Decimal(mde))


@pytest.mark.parametrize(
    ("effect", "mde", "expected"),
    [
        (Decimal(6), "6", ()),
        (6 - STEP, "6", ("effect_below_mde",)),
        (Decimal(10), "6", ()),
        (10 + STEP, "6", ("effect_above_cap",)),
        (Decimal(10), "10", ()),
        (Decimal(8), 2 + STEP, ()),
        (Decimal(8), "2", ("mde_not_above_e_min",)),
        (Decimal(0), "6", ("effect_below_mde",)),
        (Decimal(-1), "6", ("effect_below_mde",)),
    ],
)
def test_each_limit(effect: Decimal, mde: str | Decimal, expected: tuple[str, ...]) -> None:
    assert reasons(effect, with_mde(mde)) == expected


@pytest.mark.parametrize("holds", list(product([True, False], repeat=4)))
def test_the_prerequisites_that_do_not_hold_are_the_reasons(holds: tuple[bool, ...]) -> None:
    given = dict(zip(NAMES, holds, strict=True))
    screening = Screening(**given, mde=Decimal(6))
    assert reasons("8", screening) == tuple(name for name, value in given.items() if not value)


@pytest.mark.parametrize(
    ("effect", "screening", "family", "expected"),
    [
        ("11", with_mde("12"), FAMILY, ("effect_above_cap", "effect_below_mde")),  # no effect of this family can pass
        ("5", replace(READY, coverage=False), "other", ("coverage", "family_unknown", "effect_below_mde")),
        ("8", READY, "other", ("family_unknown",)),
        ("0", with_mde("2"), FAMILY, ("mde_not_above_e_min",)),
        ("0", UNQUALIFIED, FAMILY, ("judge_qualified",)),
        ("0", replace(UNQUALIFIED, mde=None), FAMILY, ("judge_qualified",)),
        (
            "11",
            replace(UNQUALIFIED, mde=Decimal(1)),
            FAMILY,
            ("judge_qualified", "mde_not_above_e_min", "effect_above_cap"),
        ),
    ],
)
def test_all_the_reasons_that_apply_and_no_false_one(
    effect: str, screening: Screening, family: str, expected: tuple[str, ...]
) -> None:
    assert reasons(effect, screening, family) == expected


BAD_EFFECTS = [Decimal("NaN"), Decimal("sNaN"), Decimal("Infinity"), Decimal("-Infinity"), 87.5, 87, True, "87", None]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        *(("expected_effect", value) for value in BAD_EFFECTS),
        *(("mde", value) for value in BAD_EFFECTS),  # None: the judge is qualified here
        *(("family", value) for value in ("", "  ", None, 87)),
        *((name, value) for name in NAMES for value in (None, 1, "87")),
    ],
)
def test_a_malformed_request_is_an_error_and_not_a_refusal(field: str, value: Any) -> None:
    request: dict[str, Any] = {"family": FAMILY, "expected_effect": Decimal(8), "screening": READY}
    if field in request:
        request[field] = value
    else:
        request["screening"] = replace(READY, **{field: value})
    with localcontext() as context, pytest.raises(AdmissionError) as caught:
        context.clear_traps()  # a comparison with NaN is then false instead of an exception
        refusal_reasons(CHARTER, **request)
    assert caught.value.field == field
    assert str(caught.value) == f"code=admission_request field={field}"


def test_a_malformed_request_comes_before_any_refusal() -> None:
    with pytest.raises(AdmissionError):
        reasons("8", replace(READY, data_rights=False, mde=None), "other")


def test_each_reason_has_a_remedy_without_a_figure() -> None:
    assert list(REMEDIES) == list(Reason)
    assert not any(character.isdigit() for remedy in REMEDIES.values() for character in remedy)
```

**E4** — the control against the frozen table. `tests/controls/test_reference.py`, lines 60–74:

```text
def test_the_filter_refuses_the_infeasible_cases_and_no_other() -> None:
    charter = load_charter(CHARTER)
    (family,) = charter.caps
    expected = {
        "R01": ("effect_below_mde",),
        "R03": ("mde_not_above_e_min",),
        "R04": ("effect_above_cap",),
        "R05": ("data_rights",),
    }
    for case_id, case in cases().items():
        holds = {name: name not in case["missing"] for name in PREREQUISITES}
        screening = Screening(**holds, mde=Decimal(case["mde"]))
        reasons = refusal_reasons(charter, family, Decimal(case["expected_effect"]), screening)
        assert reasons == expected.get(case_id, ())
        assert bool(reasons) == (case["verdict"] == "INFEASIBLE")
```

Full diff: `git diff --no-ext-diff --no-color --full-index 66d5b7f8b15616f9b5d9462924c3d30d2e321d3b b75b9d993681ff79edcdd627432b18c0740fc4f5`, SHA-256 of its output `f806224f159841ea3b65ec189d2a495899216dbbfb22cb5a952e68d080210fae`. This dossier is not in it: it is added after.

## 7. Question for the committee

1. Can a hypothesis be admitted while a prerequisite is false, its family is unknown, or `E_min < MDE ≤ E_expected ≤ cap` does not hold?
2. Are the reasons exactly those that apply, in the order of the plan?
3. Can a malformed request come out as an admission or as a refusal?
4. Do the obligations given to the registry and to the real `MDE` cover what this filter cannot prove?

---

## Verdict

**Verdict**: pending · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
