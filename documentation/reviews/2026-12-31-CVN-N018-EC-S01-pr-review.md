# PR review — `CVN-N018-EC-S01` — PR #29 — Admission filter before any debit

**Story**: `CVN-N018-EC-S01` · **PR**: #29 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-EC-S01-admission-filter-plan.md` · **Date**: 2026-12-31 · **Revision**: 2 (differential) · **Size**: 139 lines, ~2,100 tokens
**Reviewed base**: `66d5b7f8b15616f9b5d9462924c3d30d2e321d3b` · **Reviewed content**: commit `947baa47f22862e6709e1a800088013053f76a74`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every effect is invented.

**Previous review**: revision 1, session `d3ba362e`, `meeting#309`, `REJECTED`, with dossier digest `26a54ba26dc8cb9f73dd7eb9275a293ee1f716b292fd3586fcfe29a8cc9b4412` and reviewed head `90048248ee1e1f75acca98bd11e754d9a920b441`.

| Finding of `d3ba362e` | Treatment |
|---|---|
| **B1** A screening or a charter of the wrong type can give an admission, a refusal or an `AttributeError` | Closed, with the two checks that the review proposed. They come first, before any attribute is read (E1) |
| Regression cases asked for: lookalike, dictionary and missing screenings; lookalike and missing charters | Done, plus a dictionary in place of the charter: seven cases (E2). Each asserts the exact field and the exact message |

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EC-S01.md` | +1/−0 | low | Record of the first review |
| `src/cvntradeag/admission.py` | +4/−2 | critical | E1: the two checks and the argument they need |
| `tests/test_admission.py` | +6/−2 | control | E2 |

No control, assertion or validation is removed. The test of the malformed requests keeps its 34 cases and gains 7; the charter is now one of the arguments that it varies.

**Maintenance delta** since revision 1: `production +4/−2 | tests +6/−2 | docs +1/−0 | files +0/−0 | dependencies +0/−0`.

**Unchanged since revision 1**: the rule, the reasons, their order and their remedies; the control on the eleven frozen cases; the frozen files; `CLAUDE.md`, `COMMITTEE_CONTEXT.md` (version 9) and the obligations carried. The accepted findings on them are inherited.

## 2. Tests and evidence

- **The seven new cases fail on the code of revision 1 and pass on the corrected code.** Run of the new test file on the filter of `b75b9d9`: 7 failed, all of them the new cases, and 68 passed. On the corrected filter, all 75 pass.
- **Valid requests give the same answers.** The grid of revision 1, run again on the corrected code against a second writing of the rule: 2,640 well-formed requests, 12 admitted, no difference in the reasons or their order; the 176 requests with a qualified judge and no `MDE` raise the error. With `t` = 10⁻²⁰, the effects are −1, 0, 2, 6−t, 6, 6+t, 8, 10−t, 10, 10+t, 12, and the states of the `MDE` are none, −1, 0, 2, 2+t, 6, 10, 12.
- **Broken rules**: the 22 changes of revision 1, and 4 on the new checks (each one removed, each one replaced by a test of the attributes). The tests detect all 26; the unbroken copy passes.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass (run 52958159135). `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: its check passes on the reviewed content, with no new comment. Its one earlier comment, on the record of the broken rules in the PR description, is treated.
- **Whole suite, locally**: 457 tests and 133 tests of the scripts.

**Limit.** The filter checks that the charter is a `Charter`, not its values: `load_charter`, the strict reader accepted with `CVN-N018-EA-S03`, checks them. Code that builds a `Charter` by hand bypasses that reader. `CVN-N018-ED-S01` will only accept a charter whose hash is anchored.

No test reads real market data or sealed data, calls the network or needs a real key.

## 3. Departures from the plan

None.

## 4. Critical excerpts

**E1** — the checks and the rule, complete. `src/cvntradeag/admission.py`, lines 64–101:

```text
def _require(condition: bool, field: str) -> None:
    if not condition:
        raise AdmissionError(field)


def _is_effect(value: Any) -> bool:
    return type(value) is Decimal and value.is_finite()


def _check_request(charter: Charter, family: str, expected_effect: Decimal, screening: Screening) -> None:
    """Before any comparison: that of a NaN raises or is false, depending on the decimal context."""
    _require(type(charter) is Charter, "charter")
    _require(type(screening) is Screening, "screening")
    _require(type(family) is str and bool(family.strip()), "family")
    _require(_is_effect(expected_effect), "expected_effect")
    for name in PREREQUISITES:
        _require(type(getattr(screening, name)) is bool, name)
    _require(_is_effect(screening.mde) or (screening.mde is None and not screening.judge_qualified), "mde")


def refusal_reasons(
    charter: Charter, family: str, expected_effect: Decimal, screening: Screening
) -> tuple[Reason, ...]:
    """Every reason to refuse, in the order of `Reason`. Empty: admitted. Otherwise the verdict is `INFEASIBLE`."""
    _check_request(charter, family, expected_effect, screening)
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

**E2** — the test of the malformed requests. `tests/test_admission.py`, lines 79–104:

```text
BAD_EFFECTS = [Decimal("NaN"), Decimal("sNaN"), Decimal("Infinity"), Decimal("-Infinity"), 87.5, 87, True, "87", None]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        *(("expected_effect", value) for value in BAD_EFFECTS),
        *(("mde", value) for value in BAD_EFFECTS),  # None: the judge is qualified here
        *(("family", value) for value in ("", "  ", None, 87)),
        *((name, value) for name in NAMES for value in (None, 1, "87")),
        *(("charter", value) for value in (None, vars(CHARTER), SimpleNamespace(**vars(CHARTER)))),
        *(("screening", value) for value in (None, vars(READY), SimpleNamespace(**vars(READY)))),
        ("screening", SimpleNamespace(**vars(READY) | {"coverage": False})),  # would otherwise be a refusal
    ],
)
def test_a_malformed_request_is_an_error_and_not_a_refusal(field: str, value: Any) -> None:
    request: dict[str, Any] = {"charter": CHARTER, "family": FAMILY, "expected_effect": Decimal(8), "screening": READY}
    if field in request:
        request[field] = value
    else:
        request["screening"] = replace(READY, **{field: value})
    with localcontext() as context, pytest.raises(AdmissionError) as caught:
        context.clear_traps()  # a comparison with NaN is then false instead of an exception
        refusal_reasons(**request)
    assert caught.value.field == field
    assert str(caught.value) == f"code=admission_request field={field}"
```

Differential diff: `git diff --no-ext-diff --no-color --full-index b75b9d993681ff79edcdd627432b18c0740fc4f5 947baa47f22862e6709e1a800088013053f76a74 -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-EC-S01-pr-review.md'`, SHA-256 of its output `b697687191a084f859c1bddc46bac938d538c99cfe96312ff603bf8c1690ab33`. Only this dossier is excluded: revision 1 of it is between the two commits.

## 5. Question for the committee

1. Is B1 closed: can an object of the wrong type still come out as an admission, a refusal or an untyped error?
2. Do well-formed requests keep the answers accepted by the first review?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `63a9c7f1` · **Meeting**: `meeting#310`

**Blockers**: none

**Owner decision**:

**Waiver**:
