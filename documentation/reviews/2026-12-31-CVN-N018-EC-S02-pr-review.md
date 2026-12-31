# PR review — `CVN-N018-EC-S02` — PR #30 — The four verdicts

**Story**: `CVN-N018-EC-S02` · **PR**: #30 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-EC-S02-four-verdicts-plan.md` · **Date**: 2026-12-31 · **Revision**: 1 · **Size**: 431 lines, ~6,100 tokens
**Reviewed base**: `b302c1c0f36b3976e5c223f8ab946bf4af2cbea6` · **Reviewed content**: commit `ed4fafd1d7770b7f3e87343f1073bdf744f608ad`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every effect and interval is invented.

## 1. What changed

The second part of the judge: one pure function that turns the answer of the filter and the registered intervals into one of four verdicts. A0004 now says when `KILL` applies if the charter also requires a positive absolute return. Nothing computes the intervals yet.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `CLAUDE.md` | +1/−1 | control | One sentence of the status |
| `documentation/adr/A0004-feasibility-gate-minimum-detectable-effect.md` | +2/−2 | critical | E2 |
| `documentation/adr/index.md` | +2/−0 | control | E2 |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +9/−0 | low | Six obligations carried |
| `documentation/process/COMMITTEE_CONTEXT.md` | +5/−4 | control | Version 10, in part 2 of the review file |
| `documentation/reviews/2026-12-31-CVN-N018-EC-S02-four-verdicts-plan.md` | +236/−0 | low | The approved plan |
| `documentation/stories/CVN-N018-EC-S01.md` | +3/−2 | low | Closing record of the previous Story |
| `documentation/stories/CVN-N018-EC-S02.md` | +40/−0 | low | Records |
| `src/cvntradeag/admission.py` | +12/−12 | critical | E3 |
| `src/cvntradeag/verdict.py` | +68/−0 | critical | E1 |
| `tests/controls/test_reference.py` | +5/−1 | control | E5; the frozen files do not change |
| `tests/test_admission.py` | +4/−4 | control | The name and the code of the error |
| `tests/test_verdict.py` | +119/−0 | control | E4 |

No control, assertion or validation is removed.

**Maintenance delta**: `production +80/−12 | tests +128/−5 | docs +298/−9 | files +4/−0 | dependencies +0/−0`

## 2. Sensitive paths touched

- `src/cvntradeag/verdict.py`: the verdict rule (A0004 invariants 6 and 11).
- `src/cvntradeag/admission.py`: names, and the code and docstring of the error. The error and the two input checks are now shared by the two parts of the judge (E3).
- `tests/controls/test_reference.py`: one existing test is extended and renamed (E5). `reference_verdicts.json` and `dry_run_charter.toml` do not change, and their hashes are still tested.
- `CLAUDE.md`, `COMMITTEE_CONTEXT.md`: the rule exists; the summary of A0004. The context given with this dossier is the updated one, version 10.

## 3. Conformance to the plan

| Plan item | Where | Status |
|---|---|---|
| `KILL` if one required effect is excluded; `PROMOTE` if all are cleared; otherwise `INCONCLUSIVE` (§3.3) | E1 | done |
| Strict limits: a bound equal to a threshold proves nothing, for both effects (§3.3) | E1, E4 | done |
| The twelve cases A01 to A12 (§3.3) | E4 | done; compared with the table of the plan by script |
| The absolute interval is present if, and only if, the charter requires it (§3.4) | E1, E4 | done |
| A malformed request is an error that names the field, never its value (§3.4) | E1, E4 | done |
| No expected effect, `MDE`, budget, data or model output received; nothing written (§3.4) | The signature and the imports, E1 | done |
| Amendment of A0004, invariant 6, its History line and the index (§3.5) | E2 | done, in the wording of the plan review (§5) |
| Obligations for later Stories (§3.7) | `CLAUDE_CODE_SESSIONS.md` | done, with R2 below |
| Tests 1 to 5 (§7) | E4, E5 | done |
| Broken rules and second writing (§7, items 6 and 7) | §4 | done |

**Recommendations of the plan review** (session `f7426fd3`):

| Recommendation | Treatment |
|---|---|
| R1: a more explicit wording of the amendment | Adopted as proposed, on the owner's decision (E2) |
| R2: tell the promotion at the first look from the final one | Carried to `CVN-N018-EC-S04`: `KILL` instead of `INCONCLUSIVE` changes nothing at the first look, and can lower the final promotion, because it closes the way to a funded extension |

## 4. Tests and evidence

- CI on the reviewed content: `qa` and `repo-hygiene` pass (run 52963044104). `guardrails` fails on G3 and G5 alone, both for the missing evidence block, as expected before this review.
- CodeRabbit: its check passes on the reviewed content. Its one comment asks for the evidence block of this review: nothing to correct before it.
- **Control**: the filter then the rule give the eleven frozen verdicts (E5). R02 and R08, which differ by the expected effect alone, both give `PROMOTE`.
- **Broken rules**: 54 changes were made one at a time in a copy, 28 in the verdict rule and 26 in the filter: a comparison moved to the other side of its limit, a condition or a check of an input removed or loosened. The tests detect all 54; the unbroken copy passes.
- **Second writing of the rule**: 462 combinations of intervals around both thresholds, 21 with the excess alone and 441 with both effects. No difference.
- **The filter is unchanged**: its grid of 2,640 well-formed requests gives the same answers as a second writing, 12 admitted, and its 176 requests with a qualified judge and no `MDE` still raise the error. The change of the name and code of its error is the only change of its tests.
- **Whole suite, locally**: 555 tests and 133 tests of the scripts.

No test reads real market data or sealed data, calls the network or needs a real key.

**What this does not show.** That an interval covers the truth at the registered level, accounts for selection, or belongs to the hypothesis that was admitted. The rule checks that the charter is a `Charter`, not its values: `load_charter` does. Owners: `CVN-N018-EC-S04`, Epic E, `CVN-N018-ED-S01`.

## 5. Departures from the plan

Two differences of form. Neither changes the rule.

- **Amendment of A0004.** The plan (§3.5) proposed one sentence. The text is the longer wording recommended by the plan review (R1), which the owner confirmed.
- **Control test.** The plan (§3.2) said "one test added". The existing test of the eleven cases is extended instead, because it already builds the answer of the filter for each case. All its assertions are kept; one is added, on the exact verdict.

## 6. Critical excerpts

**E1** — the rule, the whole module. `src/cvntradeag/verdict.py`, lines 1–68:

```text
"""The verdict rule of the judge: the registered intervals of a trial, turned into one of four verdicts (A0004).

It receives no observed return, expected effect, `MDE` or model output, and writes nothing, not even a log line (A0008).
A verdict is as good as its intervals: their level, and what they correct for, are not checked here.
"""

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from cvntradeag.admission import Reason, is_finite, require
from cvntradeag.charter import Charter


class Verdict(StrEnum):
    INFEASIBLE = "INFEASIBLE"
    KILL = "KILL"
    INCONCLUSIVE = "INCONCLUSIVE"
    PROMOTE = "PROMOTE"


@dataclass(frozen=True)
class Interval:
    """The registered bounds on a true effect, on the scale of the charter."""

    lower: Decimal
    upper: Decimal


@dataclass(frozen=True)
class Evidence:
    excess: Interval  # annual net return over the benchmark
    absolute: Interval | None  # annual net return; None if, and only if, the charter does not require it to be positive


def _check_interval(interval: Interval, field: str) -> None:
    require(type(interval) is Interval, field)
    require(is_finite(interval.lower), f"{field}.lower")
    require(is_finite(interval.upper), f"{field}.upper")
    require(interval.lower < interval.upper, field)


def _check_request(charter: Charter, reasons: tuple[Reason, ...], evidence: Evidence | None) -> None:
    require(type(charter) is Charter, "charter")
    require(type(reasons) is tuple and all(type(reason) is Reason for reason in reasons), "reasons")
    if evidence is None:
        require(bool(reasons), "evidence")
        return
    require(type(evidence) is Evidence and not reasons, "evidence")  # a refused hypothesis has no result to show
    _check_interval(evidence.excess, "excess")
    require((evidence.absolute is not None) == charter.absolute_return_required, "absolute")
    if evidence.absolute is not None:
        _check_interval(evidence.absolute, "absolute")


def verdict(charter: Charter, reasons: tuple[Reason, ...], evidence: Evidence | None) -> Verdict:
    """The verdict on a hypothesis, from the answer of the filter at admission and the evidence of its trial."""
    _check_request(charter, reasons, evidence)
    if evidence is None:
        return Verdict.INFEASIBLE
    required = [(evidence.excess, charter.e_min)]
    if evidence.absolute is not None:
        required.append((evidence.absolute, Decimal(0)))
    if any(interval.upper < threshold for interval, threshold in required):
        return Verdict.KILL
    if all(interval.lower > threshold for interval, threshold in required):
        return Verdict.PROMOTE
    return Verdict.INCONCLUSIVE
```

**E2** — the amendment of A0004 and the index.

```diff
diff --git a/documentation/adr/A0004-feasibility-gate-minimum-detectable-effect.md b/documentation/adr/A0004-feasibility-gate-minimum-detectable-effect.md
index 638df46..8397f6f 100644
--- a/documentation/adr/A0004-feasibility-gate-minimum-detectable-effect.md
+++ b/documentation/adr/A0004-feasibility-gate-minimum-detectable-effect.md
@@ -4,7 +4,7 @@
 **Date**: 2026-12-26
 **Introduced by**: `CVN-N018-EA-S01`
 **Supersedes**: none · **Superseded by**: none
-**History**: New. Revised the same day after review: qualification of the judge at campaign level, verdict boundaries, `KILL` in place of `REJECT`, stop rule. Amended 2026-12-27 (plan revision 2): the `MDE` is a total effect, above `E_min` by construction; power and false promotion defined.
+**History**: New. Revised the same day after review: qualification of the judge at campaign level, verdict boundaries, `KILL` in place of `REJECT`, stop rule. Amended 2026-12-27 (plan revision 2): the `MDE` is a total effect, above `E_min` by construction; power and false promotion defined. Amended 2026-12-31 by `CVN-N018-EC-S02`, on the owner's decision and in the wording of the committee (session `f7426fd3`): invariant 6, `KILL` when a required absolute return is excluded.

 ## Context

@@ -27,7 +27,7 @@ Before any trial, the judge estimates the minimum detectable effect of the whole
 3. A judge release is qualified only if, in each declared null and mixed scenario, the probability of at least one false promotion per campaign is at most 5 %, and end-to-end power at the declared `MDE` is at least 80 %. Power is the probability of promoting the candidate that carries the planted effect; promoting another candidate does not count. Evidence: fresh simulated campaigns that preserve time and asset dependence, with simultaneous 95 % bounds. A false promotion is the promotion of a candidate whose true effect is at or below `E_min`, or that truly fails any other economic condition the charter makes mandatory, such as a positive absolute return (invariant 11). The scenarios include candidates exactly at `E_min`, and each mandatory condition failed on its own. Scenarios, precision and sample sizes are frozen before validation.
 4. `MDE` is measured with planted effects on the campaign's research data and universe, through selection, multiple comparisons and confirmation. It is never extrapolated from another period and never uses confirmation data.
 5. Plausibility caps on `E_expected` are set per family by the operator, versioned, and frozen before each campaign. Agents cannot change them.
-6. The verdict set is closed: `INFEASIBLE`, `KILL`, `INCONCLUSIVE`, `PROMOTE`. `KILL` requires the registered bound to exclude `E_min` and closes only the claim tested; absence of evidence is never `KILL`. `PROMOTE` requires the registered bound to clear `E_min` and every other registered criterion; it is compared with `E_min`, never with `MDE` or `E_expected`.
+6. The verdict set is closed: `INFEASIBLE`, `KILL`, `INCONCLUSIVE`, `PROMOTE`. After admission, `KILL` requires the registered upper bound of at least one required effect to be strictly below its threshold. The threshold is `E_min` for the net excess return and, only where invariant 11 requires a positive absolute return, zero for the net absolute return. Equality neither excludes nor clears that effect. `KILL` closes only the claim tested; absence of evidence is never `KILL`. `PROMOTE` requires the registered bound to clear `E_min` and every other registered criterion; it is compared with `E_min`, never with `MDE` or `E_expected`.
 7. `INCONCLUSIVE` closes the hypothesis unless one research extension on additional data was funded and statistically accounted for before the first look. An extension adds observations only. There is no second confirmation look. A change of strategy, benchmark or decision rule is a new registration.
 8. Promotion in research permits confirmation only. The confirmation batch is declared before research verdicts are known and frozen before the single opening (A0002 invariant 7). A candidate picked after the verdicts is a new registration.
 9. Three budgets exist and block when exhausted: trials, statistical error allocation, compute.
diff --git a/documentation/adr/index.md b/documentation/adr/index.md
index 8007bbb..b5a8555 100644
--- a/documentation/adr/index.md
+++ b/documentation/adr/index.md
@@ -4,6 +4,8 @@ One file per decision (A0001). ADRs remain `draft` until an owner decision, reco

 A0002 to A0004 are the founding decisions of the laboratory. A0001 and A0006 to A0013 are the governance decisions shared with the owner's other governed repositories, where they carry the same numbers; they are adapted to a laboratory that runs locally and has no service. A0005 is unassigned.

+Amended while `draft`: A0004, invariant 6, on 2026-12-31 by `CVN-N018-EC-S02`.
+
 CI checks that this list equals the set of `A*.md` files (`adr_index`); a PR that changes an ADR also changes this index and `documentation/process/COMMITTEE_CONTEXT.md` (G4).

 | ADR | Title | Status |
```

**E3** — the change of the filter.

```diff
diff --git a/src/cvntradeag/admission.py b/src/cvntradeag/admission.py
index dbdb55f..c95da59 100644
--- a/src/cvntradeag/admission.py
+++ b/src/cvntradeag/admission.py
@@ -42,11 +42,11 @@ REMEDIES: Mapping[Reason, str] = MappingProxyType(
 )


-class AdmissionError(ValueError):
-    """A malformed request, which is not a refusal. It names the field, never its value (A0007 invariant 1)."""
+class RequestError(ValueError):
+    """A malformed request to the judge: not a refusal, not a verdict. It names the field, never its value (A0007)."""

     def __init__(self, field: str) -> None:
-        super().__init__(f"code=admission_request field={field}")
+        super().__init__(f"code=judge_request field={field}")
         self.field = field


@@ -61,24 +61,24 @@ class Screening:
     mde: Decimal | None  # for the family; None only if the judge is not qualified


-def _require(condition: bool, field: str) -> None:
+def require(condition: bool, field: str) -> None:
     if not condition:
-        raise AdmissionError(field)
+        raise RequestError(field)


-def _is_effect(value: Any) -> bool:
+def is_finite(value: Any) -> bool:
     return type(value) is Decimal and value.is_finite()


 def _check_request(charter: Charter, family: str, expected_effect: Decimal, screening: Screening) -> None:
     """Before any comparison: that of a NaN raises or is false, depending on the decimal context."""
-    _require(type(charter) is Charter, "charter")
-    _require(type(screening) is Screening, "screening")
-    _require(type(family) is str and bool(family.strip()), "family")
-    _require(_is_effect(expected_effect), "expected_effect")
+    require(type(charter) is Charter, "charter")
+    require(type(screening) is Screening, "screening")
+    require(type(family) is str and bool(family.strip()), "family")
+    require(is_finite(expected_effect), "expected_effect")
     for name in PREREQUISITES:
-        _require(type(getattr(screening, name)) is bool, name)
-    _require(_is_effect(screening.mde) or (screening.mde is None and not screening.judge_qualified), "mde")
+        require(type(getattr(screening, name)) is bool, name)
+    require(is_finite(screening.mde) or (screening.mde is None and not screening.judge_qualified), "mde")


 def refusal_reasons(
```

**E4** — the tests of the rule. `tests/test_verdict.py`, lines 1–119:

```text
"""The verdict rule, at each limit and beside it. The eleven reference cases are in `tests/controls/`."""

from dataclasses import replace
from decimal import Decimal, localcontext
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from cvntradeag.admission import Reason, RequestError
from cvntradeag.charter import Charter, load_charter
from cvntradeag.verdict import Evidence, Interval, verdict

CHARTER = load_charter(Path(__file__).parent / "controls" / "dry_run_charter.toml")  # E_min 2, no absolute return
WITH_ABSOLUTE = replace(CHARTER, absolute_return_required=True)
STEP = Decimal("1e-20")
Bounds = tuple[int | Decimal, int | Decimal]


def interval(bounds: Bounds) -> Interval:
    return Interval(*map(Decimal, bounds))


@pytest.mark.parametrize(
    ("excess", "absolute", "expected"),
    [
        pytest.param((3, 9), (1, 7), "PROMOTE", id="A01"),
        pytest.param((3, 9), (-12, -4), "KILL", id="A02"),
        pytest.param((3, 9), (-2, 6), "INCONCLUSIVE", id="A03"),
        pytest.param((3, 9), (0, 6), "INCONCLUSIVE", id="A04"),
        pytest.param((3, 9), (-6, 0), "INCONCLUSIVE", id="A05"),
        pytest.param((-3, 1), (4, 9), "KILL", id="A06"),
        pytest.param((-1, 5), (-12, -4), "KILL", id="A07"),
        pytest.param((-1, 5), (1, 7), "INCONCLUSIVE", id="A08"),
        pytest.param((-3, 1), (-12, -4), "KILL", id="A09"),
        pytest.param((2, 8), (1, 7), "INCONCLUSIVE", id="A10"),
        pytest.param((-3, 1), (-2, 6), "KILL", id="A11"),
        pytest.param((-1, 5), (-2, 6), "INCONCLUSIVE", id="A12"),
        pytest.param((3, 9), (STEP, 6), "PROMOTE", id="just above zero"),
        pytest.param((3, 9), (-STEP, 6), "INCONCLUSIVE", id="just below zero"),
        pytest.param((3, 9), (-6, -STEP), "KILL", id="all just below zero"),
        pytest.param((3, 9), (-6, STEP), "INCONCLUSIVE", id="not all below zero"),
        pytest.param((-3, 1), (-6, 0), "KILL", id="equality is local to one effect"),
    ],
)
def test_a_required_absolute_return(excess: Bounds, absolute: Bounds, expected: str) -> None:
    assert verdict(WITH_ABSOLUTE, (), Evidence(interval(excess), interval(absolute))) == expected


@pytest.mark.parametrize(
    ("excess", "expected"),
    [
        ((2, 8), "INCONCLUSIVE"),
        ((2 + STEP, 8), "PROMOTE"),
        ((2 - STEP, 8), "INCONCLUSIVE"),
        ((-3, 2), "INCONCLUSIVE"),
        ((-3, 2 - STEP), "KILL"),
        ((-3, 2 + STEP), "INCONCLUSIVE"),
    ],
)
def test_the_limits_of_the_excess_alone(excess: Bounds, expected: str) -> None:
    assert verdict(CHARTER, (), Evidence(interval(excess), None)) == expected


@pytest.mark.parametrize("charter", [CHARTER, WITH_ABSOLUTE], ids=["excess", "both"])
@pytest.mark.parametrize("reason", list(Reason))
def test_any_reason_of_the_filter_is_infeasible(reason: Reason, charter: Charter) -> None:
    assert verdict(charter, (reason,), None) == "INFEASIBLE"


GOOD = interval((3, 9))
EVIDENCE = Evidence(GOOD, GOOD)
BAD_BOUNDS: list[Any] = [
    Decimal("NaN"),
    Decimal("sNaN"),
    Decimal("Infinity"),
    Decimal("-Infinity"),
    87.5,
    87,
    True,
    "87",
    None,
]
BAD_INTERVALS: list[Any] = [
    None,
    vars(GOOD),
    SimpleNamespace(**vars(GOOD)),
    (Decimal(3), Decimal(9)),
    interval((9, 3)),
    interval((3, 3)),
]


@pytest.mark.parametrize(
    ("field", "change"),
    [
        *(("charter", {"charter": value}) for value in (None, SimpleNamespace(**vars(WITH_ABSOLUTE)))),
        *(("reasons", {"reasons": value, "evidence": None}) for value in (None, [Reason.COVERAGE], ("coverage",))),
        ("reasons", {"reasons": []}),
        *(("evidence", {"evidence": value}) for value in (None, vars(EVIDENCE), SimpleNamespace(**vars(EVIDENCE)))),
        ("evidence", {"reasons": (Reason.COVERAGE,)}),  # a refusal with a result
        *(("excess", {"evidence": replace(EVIDENCE, excess=value)}) for value in BAD_INTERVALS),
        *(("absolute", {"evidence": replace(EVIDENCE, absolute=value)}) for value in BAD_INTERVALS),
        ("absolute", {"charter": CHARTER}),  # given, and not required: it would be ignored in silence
        *(
            (f"{effect}.{bound}", {"evidence": replace(EVIDENCE, **{effect: replace(GOOD, **{bound: value})})})
            for effect in ("excess", "absolute")
            for bound in ("lower", "upper")
            for value in BAD_BOUNDS
        ),
    ],
)
def test_a_malformed_request_is_an_error_and_not_a_verdict(field: str, change: dict[str, Any]) -> None:
    request: dict[str, Any] = {"charter": WITH_ABSOLUTE, "reasons": (), "evidence": EVIDENCE} | change
    with localcontext() as context, pytest.raises(RequestError) as caught:
        context.clear_traps()  # a comparison with NaN is then false instead of an exception
        verdict(**request)
    assert str(caught.value) == f"code=judge_request field={field}"
```

**E5** — the control against the frozen table.

```diff
diff --git a/tests/controls/test_reference.py b/tests/controls/test_reference.py
index 0c275c1..2b48d7e 100644
--- a/tests/controls/test_reference.py
+++ b/tests/controls/test_reference.py
@@ -10,6 +10,7 @@ import pytest
 from cvntradeag.admission import PREREQUISITES, Screening, refusal_reasons
 from cvntradeag.answers import parse
 from cvntradeag.charter import load_charter
+from cvntradeag.verdict import Evidence, Interval, verdict

 HERE = Path(__file__).parent
 CHARTER, REFERENCE = HERE / "dry_run_charter.toml", HERE / "reference_verdicts.json"
@@ -57,7 +58,7 @@ def test_the_four_cases_of_a0004_are_there() -> None:
     assert {table[name]["mde"] for name in ("R01", *given)} == {6}


-def test_the_filter_refuses_the_infeasible_cases_and_no_other() -> None:
+def test_the_judge_gives_the_reviewed_reasons_and_verdicts() -> None:
     charter = load_charter(CHARTER)
     (family,) = charter.caps
     expected = {
@@ -72,3 +73,6 @@ def test_the_filter_refuses_the_infeasible_cases_and_no_other() -> None:
         reasons = refusal_reasons(charter, family, Decimal(case["expected_effect"]), screening)
         assert reasons == expected.get(case_id, ())
         assert bool(reasons) == (case["verdict"] == "INFEASIBLE")
+        bounds = case["interval"]
+        evidence = Evidence(Interval(*map(Decimal, bounds)), None) if bounds else None
+        assert verdict(charter, reasons, evidence) == case["verdict"]
```

Full diff: `git diff --no-ext-diff --no-color --full-index b302c1c0f36b3976e5c223f8ab946bf4af2cbea6 ed4fafd1d7770b7f3e87343f1073bdf744f608ad`, SHA-256 of its output `d145b994d7d7696fbc5153a46024515180933ae8d2471a76953b0a86c6202ffc`. This dossier is not in it: it is added after.

## 7. Question for the committee

1. Can the rule give `PROMOTE` when a required effect is not cleared, or `KILL` when none is excluded?
2. Can a malformed request come out as a verdict, or an absolute interval be ignored in silence?
3. Does the text of A0004 say exactly what the code does, limits included?
4. Is the filter accepted with `CVN-N018-EC-S01` unchanged, apart from the shared names?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `c18a6482` · **Meeting**: `meeting#312`

**Blockers**: none

**Owner decision**:

**Waiver**:
