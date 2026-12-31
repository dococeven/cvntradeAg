# Plan — `CVN-N018-EC-S02` — The four verdicts

**Story**: `CVN-N018-EC-S02` (Epic C — Statistical feasibility, Story C2) · **wp**: `wp#315` · **Issue**: #25 · **Date**: 2026-12-31 · **Revision**: 1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every figure of an effect or an interval is invented.
>
> **History.** Revision 1: first version, with the owner's answer to Q1 (§9).

## 1. Goal and scope

**Context** (for a reader without the repository): cvntradeAg is a laboratory where agents propose trading hypotheses and a deterministic judge, written in code, decides. Milestone M1 builds the judge on dummy data. Its first part, the admission filter, says whether a hypothesis may be tried. Eleven reference verdicts were frozen before any line of the judge.

**This Story** writes the second part: the rule that turns the evidence of a trial into one of four verdicts, `INFEASIBLE`, `KILL`, `INCONCLUSIVE` or `PROMOTE`.

**In scope.**
- One pure function that returns the verdict.
- The rule when the charter also requires a positive absolute return, which A0004 leaves open (§3.3), and the amendment of A0004 that states it.
- The proof on the eleven reference cases, and on twelve new cases for the absolute return.

**Exit** (Epic C). The four acceptance cases of A0004 give the four verdicts; changing the expected effect after admission changes nothing.

**Out of scope.**
- The computation of the intervals (Epic E), and their level, their correction for selection and multiple comparisons, and the measured error rates (`CVN-N018-EC-S04`). This rule receives registered intervals.
- The record of a verdict, the debit, the confirmation batch and the research extension (`CVN-N018-ED-S01`, `CVN-N018-ED-S04`).
- An invalid run: an integrity failure blocks the verdict (A0007 invariant 5). It is not a fifth verdict.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] The judge gives the eleven verdicts of `tests/controls/reference_verdicts.json`, which does not change. R02 and R08 differ by the expected effect alone: a change of it after admission changes nothing.
- [ ] Settle, before writing the verdict rule, the verdict when a charter requires a positive absolute return and only this condition fails.

## 2. Verified facts

**Confirmed (read in the repository on 2026-12-31, `main` at `b302c1c`):**
1. A0004 invariant 6: the verdict set is closed. "`KILL` requires the registered bound to exclude `E_min` and closes only the claim tested; absence of evidence is never `KILL`. `PROMOTE` requires the registered bound to clear `E_min` and every other registered criterion; it is compared with `E_min`, never with `MDE` or `E_expected`."
2. A0004 invariant 11: the charter states whether a positive absolute return is required. In code: `Charter.absolute_return_required`, a boolean without a default. The dummy charter says `false`.
3. A0004 invariant 3: promoting a candidate that truly fails a mandatory condition, such as a positive absolute return, is a false promotion.
4. The Need, section 3: `KILL` when "the registered rejection rule excludes a required effect. Close only the claim tested". `INCONCLUSIVE` when "neither boundary is met"; it can be reopened by one funded research extension.
5. A0003 invariant 9: excess and absolute return are reported separately. A smaller loss than the benchmark is never a profit.
6. The reference cases, with `E_min` = 2 and no absolute return required. A bound equal to `E_min` neither clears nor excludes it (R09, R10):

   | Case | Interval of the excess return | Verdict |
   |---|---|---|
   | R01, R03, R04, R05 | none: refused before the trial | `INFEASIBLE` |
   | R02, R08 | +3 to +9 | `PROMOTE` |
   | R06 | −1 to +5 | `INCONCLUSIVE` |
   | R07 | −3 to +1 | `KILL` |
   | R09 | −3 to +2 | `INCONCLUSIVE` |
   | R10 | +2 to +8 | `INCONCLUSIVE` |
   | R11 | +2.5 to +5 | `PROMOTE` |

7. A0001 invariant 2: a `draft` ADR may be amended in place; its History line and the index record it. A0004 is `draft`.
8. `refusal_reasons` (`admission.py`) returns a tuple of `Reason`; empty means admitted. A malformed request raises `AdmissionError`, with the field and never the value.

**Assumed (not re-verified):** nothing.

**Could not verify:**
- That an interval given to the rule has the registered level and accounts for selection. Owner: `CVN-N018-EC-S04`. **Stop rule**: no real campaign before the K1–K4 evidence (`CVN-N018-ED-S05`).

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ec-s02-four-verdicts`

1. This plan; committee; stop until `PASSED`.
2. The amendment of A0004, then the rule and its tests.
3. `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, the carried obligations; then the PR.

### 3.2 File list

| File | Content |
|---|---|
| `src/cvntradeag/verdict.py` | The rule (§3.3, §3.4) |
| `src/cvntradeag/admission.py` | Its error and its two input checks become shared by the two parts of the judge: `AdmissionError` becomes `RequestError`, with the code `judge_request`. The filter does not change otherwise |
| `tests/test_verdict.py`, `tests/test_admission.py` | The rule, at each limit and beside it; the new name of the error |
| `tests/controls/test_reference.py` | One test added: the eleven verdicts, from the filter and the rule together. The table and the charter do not change |
| `documentation/adr/A0004-…`, `documentation/adr/index.md` | The amendment of §3.5 |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md` | The verdict rule exists; the summary of A0004 |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | The obligations of §3.7 |
| `documentation/stories/CVN-N018-EC-S01.md` | Closing record of the previous Story |

### 3.3 The rule

Each **required effect** has a threshold and a registered interval:

| Required effect | Threshold | When |
|---|---|---|
| Annual net excess return over the benchmark | `E_min` | Always |
| Annual net absolute return | 0 | Only if the charter requires it |

| Verdict | Condition, in this order |
|---|---|
| `INFEASIBLE` | The filter gave at least one reason |
| `KILL` | For **at least one** required effect, the whole interval is below the threshold |
| `PROMOTE` | For **every** required effect, the whole interval is above the threshold |
| `INCONCLUSIVE` | Otherwise |

- **An observed loss proves nothing by itself.** The rule never reads an observed return. The interval is about the true expected effect, for the absolute return as for the excess: the loss is shown only if the upper bound is strictly below zero.
- "Below" and "above" are strict: a bound equal to the threshold proves neither, for both effects, as in R09 and R10.
- `KILL` and `PROMOTE` cannot both hold, because a lower bound is below its upper bound. Their order has no consequence.

**The open question: the excess clears `E_min`, but the absolute return is shown to be negative.** Example: +3 to +9 over the benchmark, −12 to −4 in absolute terms, under a charter that requires a gain. The strategy loses less than the market, and it loses. Verdict: `KILL`, accepted by the owner on 2026-12-31 (§9).

- The claim of that charter has two parts. The evidence excludes one of them, so it excludes the claim. The Need says exactly this ("a required effect").
- `INCONCLUSIVE` would say that the data could not decide, although it did. It would also allow an extension to be paid for a claim already excluded.
- `KILL` closes only the claim tested. The same strategy under a charter that does not require an absolute return is another claim, with a new registration.
- It does not make promotion easier: `PROMOTE` needs every condition, whatever `KILL` does.
- Its cost: a second way to reject a good strategy by chance. No limit of the charter bounds that error by itself. It lowers the power. `CVN-N018-EC-S04` measures both (§3.7).

New cases, which cover the nine combinations of a cleared, undecided or excluded excess and absolute return, and the bounds at a threshold. All are admitted, with `E_min` = 2 and an absolute return **required**:

| Case | Excess | Absolute | Verdict | What it proves |
|---|---|---|---|---|
| A01 | +3 to +9 | +1 to +7 | `PROMOTE` | Both clear |
| A02 | +3 to +9 | −12 to −4 | `KILL` | The open question |
| A03 | +3 to +9 | −2 to +6 | `INCONCLUSIVE` | One condition undecided is enough to block a promotion |
| A04 | +3 to +9 | 0 to +6 | `INCONCLUSIVE` | A bound at zero does not clear it |
| A05 | +3 to +9 | −6 to 0 | `INCONCLUSIVE` | A bound at zero does not exclude it |
| A06 | −3 to +1 | +4 to +9 | `KILL` | A gain does not save an excluded excess |
| A07 | −1 to +5 | −12 to −4 | `KILL` | One excluded effect is enough |
| A08 | −1 to +5 | +1 to +7 | `INCONCLUSIVE` | The excess remains undecided |
| A09 | −3 to +1 | −12 to −4 | `KILL` | Both excluded |
| A10 | +2 to +8 | +1 to +7 | `INCONCLUSIVE` | The limit of R10 holds with two effects |
| A11 | −3 to +1 | −2 to +6 | `KILL` | An excluded excess, whatever the absolute return |
| A12 | −1 to +5 | −2 to +6 | `INCONCLUSIVE` | Both undecided |

### 3.4 The function

```text
verdict(charter, reasons, evidence) -> Verdict
```

| Argument | Type | Rule |
|---|---|---|
| `charter` | `Charter` | Gives `e_min` and `absolute_return_required` |
| `reasons` | tuple of `Reason` | The answer of the filter, as recorded at admission |
| `evidence` | `Evidence`, or nothing | Two fields without a default: `excess`, an `Interval`, and `absolute`, an `Interval` or nothing |

An `Interval` has two finite decimals, `lower` and `upper`, with `lower < upper`. A malformed request raises `RequestError` before any verdict, with the field and never the value (A0007):

- an argument, a field or a bound of the wrong type, the outer objects included; NaN or an infinite bound; an interval that is reversed or has no width;
- evidence with a refusal: a refused hypothesis has no result to show (A0004 invariant 2);
- no evidence for an admitted hypothesis;
- an absolute interval missing when the charter requires it, **or present when it does not**: it would otherwise be ignored in silence.

**The expected effect.** The function receives neither the expected effect nor the `MDE`. Once the hypothesis is admitted, they cannot change the verdict. A changed expected effect is a new request to the filter, never a new verdict.

It receives no budget, data or model output, and writes nothing, not even a log line: a verdict never goes in a log (A0008).

### 3.5 Amendment of A0004, invariant 6

One sentence changes. Now: "`KILL` requires the registered bound to exclude `E_min` and closes only the claim tested". Proposed:

> `KILL` requires a registered bound to exclude a required effect, and closes only the claim tested: `E_min` for the net excess return and, where the charter requires a positive absolute return (invariant 11), zero for the absolute return. A bound equal to a threshold neither excludes nor clears it.

The History line and the index name this Story and the owner's decision. A0004 stays `draft`. No other invariant changes.

### 3.6 What the rule does not prove

A verdict is as good as the intervals it receives. The rule cannot see whether they cover the truth at the registered level, whether the candidate was selected among others, or whether this is the first look. A dummy interval gives a dummy verdict.

### 3.7 Obligations added for later Stories

| Story | Obligation |
|---|---|
| `CVN-N018-ED-S01` | Record the verdict with its two inputs: the reasons as recorded at admission, never computed again, and the evidence. The record says which required effect was excluded |
| `CVN-N018-EC-S04` | Measure the **joint power**: the probability that every condition of `PROMOTE` holds at once, for a candidate that truly meets them all |
| `CVN-N018-EC-S04` | Measure the **false rejection**: how often `KILL` falls on a candidate that truly meets every required effect. A0004 sets no limit for it; the Story reports it and proposes one if needed |
| `CVN-N018-EC-S04` | Keep the **dependence** between the excess and the absolute return in the simulations, and include candidates that fail the absolute condition alone, such as a defensive strategy in a falling market |
| Epic E | Compute both intervals from the same simulated positions and costs, on the same calendar |

## 4. ADR check

- **Changed ADR**: A0004, invariant 6 (§3.5).
- **ADRs that apply**: A0002 (the verdict is code; no model output), A0003 (excess and absolute return apart), A0004 (invariants 3, 6, 11), A0007 (no default, typed errors), A0008 (no verdict in a log), A0009 (synthetic values only), A0001 (amendment of a `draft` ADR).

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | A real verdict is given on dummy intervals | No default; no campaign without the K1–K4 evidence |
| R2 | The absolute condition rejects a good strategy by chance | False rejection and joint power measured by `CVN-N018-EC-S04` (§3.7) |
| R3 | A caller gives the reasons of another hypothesis | Out of reach of this function; `CVN-N018-ED-S01` binds an admission to one hypothesis |
| R4 | The shared error weakens the filter | Its tests stay, with the new name and code only; its broken rules are run again |

**Rollback.** Revert the PR: no other code calls the rule yet.

## 7. Test plan

1. **Control**: on the eleven frozen cases, the filter then the rule give the frozen verdict. R02 and R08, which differ by the expected effect alone, give the same one.
2. **Absolute return**: the twelve cases of §3.3.
3. **Limits**: each bound at its threshold and one step of 10⁻²⁰ on each side, for both effects.
4. **A refusal**: `INFEASIBLE` for each of the eight reasons alone.
5. **Malformed requests**: each case of §3.4, lookalike objects included; the field is named, the value is absent, and the traps of the decimal context are cleared.
6. **Broken rules**: each rule, and each check of an input, is broken in turn in a copy, in both parts of the judge; a test must fail. One-shot, recorded in the PR.
7. **Second writing**: a grid of intervals around both thresholds, against the rule written another way. One-shot, recorded in the PR.

No test reads real market data or sealed data, calls the network or needs a real key.

## 8. Success criteria

- The exit of §1 is met, and the reference table is unchanged.
- `make lint typecheck test`, the script tests and `pre-commit` pass.

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and its evidence block (G5).

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | A strategy beats its benchmark but is shown to lose money, under a charter that requires a gain. Which verdict? | **Answered on 2026-12-31: `KILL`**, with the amendment of A0004. The owner's condition: an observed loss is not enough; the upper bound must be strictly below zero, and a bound equal to zero stays inconclusive for this condition. `CVN-N018-EC-S04` must measure the joint power and the false rejection, and account for the dependence between the two effects (§3.7) |

## 10. Departures

None. The amendment of A0004 (§3.5) is a change of the ADR, not a departure from it.

## 11. Question for the committee

1. Is `KILL` the right verdict when the absolute return alone is excluded (A02), and does the amendment of A0004 say it without opening another door?
2. Are the limits right for the absolute return: a bound equal to zero is `INCONCLUSIVE` (A04, A05)?
3. Is it right to refuse, as malformed, an interval without width, evidence with a refusal, and an absolute interval that the charter does not require?
4. Are the three obligations given to `CVN-N018-EC-S04` the right ones, and is anything needed in the rule now that §1 or §3.7 leaves to a later Story?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `f7426fd3` · **Meeting**: `meeting#311`

**Blockers**: none

**Owner decision**:

**Waiver**:
