# Epic `CVN-N018-EE` — Strategy contract and simulation

**Letter**: E · **Milestones**: M2, M4 · **wp**: pending tracker import · **Issue**: #6 · **Status**: open

> Identifiers only (A0011): no tracker address or link.

## Goal

The strategy contract in code, its causal reference and truncation tests, the simulation engine with its risk limits, costs and capacity, and the independent recomputation of the statistics.

## Out of scope

- The isolation of agent-written strategy code — `CVN-N018-EF-S03`

## Stories

| # | Story id | Backlog | Milestone | Story | Exit |
|---|---|---|---|---|---|
| E1 | `CVN-N018-EE-S01` | B003 | M2 | Target positions validated | A valid proposal passes; an unknown asset, an invalid weight, a future date or a brokerage instruction is refused and logged |
| E2 | `CVN-N018-EE-S02` | B006 | M2 | Decisions replayed without future data | The vectorised version and the step-by-step reference give the same targets; truncating the future changes no earlier decision |
| E3 | `CVN-N018-EE-S03` | B007 | M2 | Risk limits in simulation | Each limit tested just before, at and after its threshold; a breach blocks the position |
| E4 | `CVN-N018-EE-S04` | B040 | M2 | Net PnL, liquidity and capacity reconciled | A hand-computed portfolio reconciles cash, positions, partial fills, fees and final value; a request above the admissible volume is capped or refused |
| E5 | `CVN-N018-EE-S05` | B045 | M2 | Statistics recomputed by a second route (K3) | In a clean environment an independent computation gives the same verdict; an injected fee or sign error creates a blocking gap |
| E6 | `CVN-N018-EE-S06` | B024 | M4 | Regimes detected without anticipation | The daily diagnosis is unchanged when later dates are removed |
| E7 | `CVN-N018-EE-S07` | B027 | M4 | Simulation engines compared | Same cases replayed; differences in positions, PnL and duration documented before any choice |
| E8 | `CVN-N018-EE-S08` | B051 | M4 | Learning strategies qualified | Only past observations serve preprocessing, selection and tuning; an injected future target fails the control |

Milestones M0 to M4 are defined in the Need, section 6. The backlog reference is the owner's working reference; the Story id is the identifier used everywhere else.

One Story in progress at a time (A0010).

## Exit criteria

- [ ] Every registered family matches its causal reference and passes the truncation test
- [ ] A hand-computed portfolio reconciles with the engine
- [ ] An independent recomputation gives the same verdict

## ADRs

Implements A0003.

## Risks

| Risk | Mitigation |
|---|---|
| Contract too narrow for event strategies | Extend by ADR when a registered hypothesis requires it |
| Cost assumptions wrong | Report the maximum bearable cost and the capacity with every verdict |
