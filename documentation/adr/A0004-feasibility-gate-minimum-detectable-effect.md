# A0004 — Feasibility gate: no trial without a minimum detectable effect

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Revised the same day after review: qualification of the judge at campaign level, verdict boundaries, `KILL` in place of `REJECT`, stop rule. Amended 2026-12-27 (plan revision 2): the `MDE` is a total effect, above `E_min` by construction; power and false promotion defined. Amended 2026-12-31 by `CVN-N018-EC-S02`, on the owner's decision and in the wording of the committee (session `f7426fd3`): invariant 6, `KILL` when a required absolute return is excluded.

## Context

The pilot of 2026-12-26 learned after its trials that its judge reliably promoted only a net edge near +100 % per year on thirteen months of data; eight of twelve verdicts were inconclusive. Its controls looked reassuring and proved little: 0 false promotion in 200 random strategies bounds the rate at 1.49 % per draw, and 20 promotions in 24 planted signals guarantee no more than 65.8 % power (exact one-sided 95 % bounds). Neither figure describes the risk of promoting at least one of twelve correlated, selected candidates.

## Decision

Before any trial, the judge estimates the minimum detectable effect of the whole procedure and admits a hypothesis only if its expected effect can be measured. The judge itself is qualified at campaign level before it may render a verdict. Verdicts follow registered boundaries tied to the economic threshold.

| Quantity | Meaning | Authority |
|---|---|---|
| `E_min` | Smallest worthwhile true effect after costs | Operator, before screening |
| `E_expected` | Plausible true effect, with its rationale; affects admission only | Proposer, under the family cap |
| `MDE` | Smallest tested true effect, counted from zero and not from `E_min`, at which the whole procedure reaches `PROMOTE` with the required power | Judge, without confirmation data |

## Invariants

1. A trial is admitted only if data rights, coverage and causal checks pass, the judge release is qualified and `E_expected >= MDE > E_min`, all three on the scale and horizon named in the charter. Since `PROMOTE` must clear `E_min` (invariant 6), an `MDE` at or below `E_min` shows a procedure that does not test against `E_min`: the release is not qualified. Checked by the registry state machine.
2. A hypothesis that fails admission is recorded `INFEASIBLE` with its reason and a remedy, at zero statistical debit. Screening attempts are logged, compute-capped and reveal no candidate performance.
3. A judge release is qualified only if, in each declared null and mixed scenario, the probability of at least one false promotion per campaign is at most 5 %, and end-to-end power at the declared `MDE` is at least 80 %. Power is the probability of promoting the candidate that carries the planted effect; promoting another candidate does not count. Evidence: fresh simulated campaigns that preserve time and asset dependence, with simultaneous 95 % bounds. A false promotion is the promotion of a candidate whose true effect is at or below `E_min`, or that truly fails any other economic condition the charter makes mandatory, such as a positive absolute return (invariant 11). The scenarios include candidates exactly at `E_min`, and each mandatory condition failed on its own. Scenarios, precision and sample sizes are frozen before validation.
4. `MDE` is measured with planted effects on the campaign's research data and universe, through selection, multiple comparisons and confirmation. It is never extrapolated from another period and never uses confirmation data.
5. Plausibility caps on `E_expected` are set per family by the operator, versioned, and frozen before each campaign. Agents cannot change them.
6. The verdict set is closed: `INFEASIBLE`, `KILL`, `INCONCLUSIVE`, `PROMOTE`. After admission, `KILL` requires the registered upper bound of at least one required effect to be strictly below its threshold. The threshold is `E_min` for the net excess return and, only where invariant 11 requires a positive absolute return, zero for the net absolute return. Equality neither excludes nor clears that effect. `KILL` closes only the claim tested; absence of evidence is never `KILL`. `PROMOTE` requires the registered bound to clear `E_min` and every other registered criterion; it is compared with `E_min`, never with `MDE` or `E_expected`.
7. `INCONCLUSIVE` closes the hypothesis unless one research extension on additional data was funded and statistically accounted for before the first look. An extension adds observations only. There is no second confirmation look. A change of strategy, benchmark or decision rule is a new registration.
8. Promotion in research permits confirmation only. The confirmation batch is declared before research verdicts are known and frozen before the single opening (A0002 invariant 7). A candidate picked after the verdicts is a new registration.
9. Three budgets exist and block when exhausted: trials, statistical error allocation, compute.
10. If, after the feasibility study, no family has an `MDE` at or below its cap, the campaign does not start. The registry records the data or design that would change this.
11. The charter states whether positive absolute return is required (A0003 invariant 9).

Acceptance cases for invariant 6, with `E_min` = 2 and `MDE` = 6 points of annual net excess return: expected 4 gives `INFEASIBLE` before the trial; an interval of −1 to +5 gives `INCONCLUSIVE`; −3 to +1 gives `KILL`; +3 to +9 gives `PROMOTE`.

## Alternatives rejected

- Controls on isolated strategies — they bound a per-draw rate, not the campaign's risk.
- Square-root-of-time extrapolation of the detectable effect — the market of 2020 differs from that of 2026 in universe, liquidity and correlations.
- A committee review of each expected effect — an inflated expected effect can spend a trial, never cause a promotion; a cap is enough.
- `KILL` on a non-significant result — it confuses lack of power with evidence of absence.

## Consequences

Fewer trials, each interpretable. Qualification has a cost: about 300 simulated campaigns per scenario allow at most 5 to 8 campaigns with a false promotion and require 252 to 259 detections, so the judge must be calibrated near 88 to 90 % power, not 80 %. Some attractive ideas will be refused until deeper data exists, which turns data acquisition into an explicit, costed decision. The pilot's controls remain regression fixtures. Residual risk: planted effects that do not resemble the shape of a real one.

## Rollback

Supersede; an `INFEASIBLE` entry may be re-registered under the new rule.

## References

- [ADR index](index.md)
- `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` (sections 2 to 4, K1)
- Pilot report, 2026-12-26: positive and negative controls
- Data audit, 2026-12-26: dated inventories of the two venues
- Exact binomial limits (Clopper–Pearson); Morris, White and Crowther, 2019, on the design of simulation studies
