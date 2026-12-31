# Plan — `CVN-N018-EC-S01` — Admission filter before any debit

**Story**: `CVN-N018-EC-S01` (Epic C — Statistical feasibility, Story C1) · **wp**: `wp#313` · **Issue**: #23 · **Date**: 2026-12-31 · **Revision**: 1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every figure of an effect is invented.
>
> **History.** Revision 1: first version.

## 1. Goal and scope

**Context** (for a reader without the repository): cvntradeAg is a laboratory where agents propose trading hypotheses and a deterministic judge, written in code, decides. Milestone M1 builds the judge on dummy data. The previous Story froze the rules of a dummy campaign (the charter) and eleven reference verdicts, before any line of the judge.

**This Story** writes the first part of the judge: the filter that says, before any trial is spent, whether a hypothesis may be tried at all.

**In scope.**
- One pure function: admitted, or refused with every reason that applies and a remedy for each.
- The proof that it agrees with the eleven reference cases, on the question "refused or admitted".

**Exit** (Epic C). Admitted only if the prerequisites hold and `E_expected ≥ MDE > E_min`; otherwise `INFEASIBLE` with reason and remedy, no debit, no performance revealed. The `MDE` is a dummy value until `CVN-N018-EC-S04`.

**Out of scope.**
- The verdicts `KILL`, `INCONCLUSIVE` and `PROMOTE` (`CVN-N018-EC-S02`).
- The record of the decision, the log of screening attempts, the trial debit, the refusal of an unanchored charter (`CVN-N018-ED-S01`).
- The estimate of the `MDE`, the qualification of the judge, the cap on screening compute (`CVN-N018-EC-S04`): nothing is computed here, so there is no compute to cap.
- The checks of data rights and coverage (Epic B) and of causality (Epic E): this filter receives their results.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] The judge gives the verdicts of `tests/controls/reference_verdicts.json`, which does not change. This Story covers the split between refused and admitted; `CVN-N018-EC-S02` covers the rest.

## 2. Verified facts

**Confirmed (read in the repository on 2026-12-31, `main` at `66d5b7f`):**
1. A0004 invariant 1: a trial is admitted only if data rights, coverage and causal checks pass, the judge release is qualified and `E_expected >= MDE > E_min`, on the scale and horizon of the charter. An `MDE` at or below `E_min` shows a release that is not qualified.
2. A0004 invariant 2: a refusal is recorded `INFEASIBLE` with its reason and a remedy, at zero statistical debit, and reveals no candidate performance.
3. A0004 invariant 5: the caps on `E_expected` are set by family by the operator. Agents cannot change them.
4. `load_charter` returns a frozen `Charter` with `e_min` and `caps` as exact decimals. Every cap is above `E_min`. Effects are annual net excess returns over the benchmark, in percentage points.
5. The eleven reference cases, all with `E_min` = 2 and a cap of 10. The last column is not in the frozen table: it is the reason that this plan expects.

   | Case | `E_expected` | `MDE` | Missing | Frozen verdict | Reason expected here |
   |---|---|---|---|---|---|
   | R01 | 4 | 6 | — | `INFEASIBLE` | `effect_below_mde` |
   | R02 | 6 | 6 | — | `PROMOTE` | none: admitted |
   | R03 | 8 | 2 | — | `INFEASIBLE` | `mde_not_above_e_min` |
   | R04 | 12 | 6 | — | `INFEASIBLE` | `effect_above_cap` |
   | R05 | 8 | 6 | data rights | `INFEASIBLE` | `data_rights` |
   | R06 to R11 | 8 | 6 | — | `KILL`, `INCONCLUSIVE` or `PROMOTE` | none: admitted |
6. A0008 invariant 2: the verdict of a candidate never goes in a log field.
7. A comparison of a `Decimal` NaN with `>=` raises an exception in Python; it does not return a truth value. An infinite value compares without error, so it must be refused explicitly.

**Assumed (not re-verified):** nothing.

**Could not verify:**
- That a declared prerequisite is true. The filter trusts its caller, which will be the judge. Owners: Epics B and E, `CVN-N018-EC-S04`. **Stop rule**: no real campaign before the K1–K4 evidence (`CVN-N018-ED-S05`).

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ec-s01-admission-filter`

1. This plan; committee; stop until `PASSED`.
2. The filter and its tests.
3. `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, the carried obligations; then the PR.

### 3.2 File list

| File | Content |
|---|---|
| `src/cvntradeag/admission.py` | The filter (§3.3) |
| `tests/test_admission.py` | Its rules, at each limit and beside it |
| `tests/controls/test_reference.py` | One test added: the filter against the eleven cases. The table and the charter do not change |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md` | The filter exists; the rest of the judge does not |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | The obligations of §3.6 |
| `documentation/stories/CVN-N018-EA-S03.md` | Closing record of the previous Story, which could not change after its review |

### 3.3 The filter

```text
refusal_reasons(charter, family, expected_effect, screening) -> tuple[Reason, ...]
```

An empty tuple means admitted. Anything else means `INFEASIBLE`. `Reason` is a closed list, and `REMEDIES` gives one fixed text for each.

`Screening` holds what the judge established before the trial. It has no default value:

| Field | Type | Meaning |
|---|---|---|
| `data_rights`, `coverage`, `causality`, `judge_qualified` | boolean | The prerequisite was checked and holds |
| `mde` | decimal, or nothing | The `MDE` for this family. Nothing is accepted only if `judge_qualified` is false: a release that is not qualified may have no `MDE` |

| Reason | When | Remedy |
|---|---|---|
| `data_rights`, `coverage`, `causality`, `judge_qualified` | The field is false | Establish the prerequisite, then apply again |
| `mde_not_above_e_min` | `MDE ≤ E_min` | Correct and requalify the judge: its procedure does not test against `E_min` |
| `family_unknown` | The charter has no cap for the family | Use a family of the charter, or wait for a charter that declares this one |
| `effect_above_cap` | `E_expected > cap` | Justify an effect within the cap. The cap does not change during the campaign |
| `effect_below_mde` | `E_expected < MDE` | Get more data or a less noisy design, so that the `MDE` falls. A larger expected effect needs a new independent justification |

- **All the reasons that apply are given**, in the order of the table, so that one refusal is enough to know what is missing.
- **One exception**: `effect_below_mde` is tested only if the judge is qualified and `MDE > E_min`. Otherwise the `MDE` means nothing, and a comparison with it would be a false reason.
- **Equality admits** for `E_expected = MDE` (R02) and for `E_expected = cap`: the cap is the largest effect allowed.
- Every comparison is exact, on decimals. There is no tolerance.

### 3.4 A malformed request is not a refusal

`INFEASIBLE` is a research outcome. A wrong type, an empty family, NaN, an infinite number, or a missing `MDE` with a qualified judge is a defect of the caller (A0007): the function raises an `AdmissionError` that names the field, never its value. It returns neither an admission nor a refusal. A boolean is not a number, and a binary float is refused because it would be rounded before the comparison. A zero or negative expected effect is well formed: it is refused as `effect_below_mde`.

### 3.5 No debit, no performance

- The function receives no budget, registry, file or result, and writes nothing. It has nothing to debit and no performance to reveal. The proof that every debit follows an admission (K2) belongs to `CVN-N018-ED-S01`, which owns the debit.
- It writes no log line: a refusal is a verdict, and A0008 forbids it in a log. The registry will record it.
- A remedy is a fixed text without any figure.

**Known limit.** An agent that reads `effect_below_mde` can apply again with a larger expected effect, up to the cap. A0004 accepts it: an inflated effect can spend a trial, never cause a promotion. The repeated attempts must remain visible, hence the first obligation below.

### 3.6 Obligations added for later Stories

| Story | Obligation |
|---|---|
| `CVN-N018-ED-S01` | Record every screening attempt, admitted or refused, with its inputs, its reasons and the hash of the charter; debit only after an admission under the same hash |
| `CVN-N018-ED-S01` | The expected effect reaches the filter on the scale and horizon of the charter. The hypothesis file of M0 has its own horizon: no implicit conversion |
| `CVN-N018-EC-S04` | Replace the dummy `MDE`; cap the compute of screening (`screening_seconds`); check the power at the proposed effect if power does not always grow with the effect (Need, section 2) |

## 4. ADR check

- **New or changed ADRs**: none.
- **ADRs that apply**: A0004 (invariants 1, 2, 5), A0002 (the decision is code; no model output is a verdict), A0007 (no default, typed errors), A0008 (no verdict in a log), A0009 (synthetic values only).

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | A dummy `MDE` is used for a real campaign | No default value; `CVN-N018-ED-S01` refuses an unanchored charter; no campaign without the K1–K4 evidence |
| R2 | An empty tuple is read as a failure | Its meaning is in the name and in the docstring; the control test covers both sides |
| R3 | The caller declares a prerequisite that does not hold | Out of reach of this function; owners in §2 |
| R4 | A rule is right on the eleven cases and wrong beside them | Tests at each limit and just beside it; each rule is broken in turn |

**Rollback.** Revert the PR: no other code calls the filter yet.

## 7. Test plan

1. **Control**: on the eleven frozen cases, refused if and only if the verdict is `INFEASIBLE`; the reasons are exactly those of §2, item 5.
2. **Limits**: `E_expected` at the `MDE`, at the cap, and one step of 10⁻²⁰ beyond each; `MDE` at `E_min` and one step above.
3. **Prerequisites**: all 16 combinations of the four booleans; the reasons are exactly the false ones.
4. **Several reasons**: together and in order; no `effect_below_mde` when the `MDE` means nothing.
5. **Malformed requests**: each case of §3.4; the field is named, the value is absent from the message.
6. **Remedies**: one for each reason, without a digit.
7. **Broken rules**: each rule is broken in turn in a copy, and a test must fail. One-shot, recorded in the PR.

No test reads real market data or sealed data, calls the network or needs a real key.

## 8. Success criteria

- The exit of §1 is met, and the reference table is unchanged.
- `make lint typecheck test`, the script tests and `pre-commit` pass.

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and its evidence block (G5).

## 9. Questions for the owner

None.

## 10. Departures

None.

## 11. Question for the committee

1. Are the limits right: equality with the `MDE` and with the cap admits, and an unknown family is refused rather than treated as an error?
2. Is it right to give every reason, but to leave out `effect_below_mde` when the judge is not qualified or the `MDE` is not above `E_min`?
3. Is the line between a refusal (`INFEASIBLE`) and a malformed request (§3.4) well placed?
4. Is anything needed in the filter now that §1 or §3.6 leaves to a later Story?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `a44c3471` · **Meeting**: `meeting#308`

**Blockers**: none

**Owner decision**:

**Waiver**:
