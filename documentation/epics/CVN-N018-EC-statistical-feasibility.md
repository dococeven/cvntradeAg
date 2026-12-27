# Epic `CVN-N018-EC` — Statistical feasibility

**Letter**: C · **Milestones**: M1, M2 · **wp**: pending tracker import · **Issue**: #4 · **Status**: open

> Identifiers only (A0011): no tracker address or link.

## Goal

The admission filter and the four verdict boundaries, first on dummy values (M1); then the feasibility study that measures, per family, the minimum detectable effect of the whole procedure on the research data, and qualifies the judge on whole campaigns (M2).

## Out of scope

- The registry, the trial debit and the custody of sealed data — `CVN-N018-ED`

## Stories

| # | Story id | Backlog | Milestone | Story | Exit |
|---|---|---|---|---|---|
| C1 | `CVN-N018-EC-S01` | B004 | M1 | Admission filter before any debit | Admitted only if the prerequisites hold, `E_expected ≥ MDE` and `E_expected ≥ E_min`; otherwise `INFEASIBLE` with reason and remedy, no debit, no performance revealed. Dummy `MDE` until `CVN-N018-EC-S04` |
| C2 | `CVN-N018-EC-S02` | B035 | M1 | The four verdicts | The four acceptance cases of A0004 give the four verdicts; changing the expected effect after admission changes nothing |
| C3 | `CVN-N018-EC-S03` | B041 | M2 | Mechanism isolated from known exposures | A synthetic witness copying the fixed basket shows no excess over it; a smaller loss never validates an absolute gain |
| C4 | `CVN-N018-EC-S04` | B042 | M2 | Judge qualified on whole campaigns (K1) | False promotion per campaign at most 5 %, end-to-end power at the `MDE` at least 80 %, simultaneous 95 % bounds; the stop decision recorded |

Milestones M0 to M4 are defined in the Need, section 6. The backlog reference is the owner's working reference; the Story id is the identifier used everywhere else.

One Story in progress at a time (A0010).

## Exit criteria

- [ ] Minimum detectable effect measured through selection and confirmation, not extrapolated
- [ ] Scenarios, precision and sample sizes frozen before validation
- [ ] Stop decision recorded before any economic campaign (M3). The agentic MVP (M0) runs on synthetic files and does not wait for it

## ADRs

Implements A0004 (invariants 3, 4, 5 and 10).

## Risks

| Risk | Mitigation |
|---|---|
| No family is admissible under its cap | Stop rule: record the remedy; no campaign starts. Agent work beyond M0 is decided by the owner on the M0 result |
| Planted effects unlike real ones | Plant several shapes: persistent, episodic, concentrated |
| Feasibility becomes a search over data | Research data only; screening reveals no candidate performance |
