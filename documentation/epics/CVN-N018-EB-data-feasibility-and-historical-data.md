# Epic `CVN-N018-EB` — Data feasibility and historical data

**Letter**: B · **Milestones**: M2, M4 · **wp**: pending tracker import · **Issue**: #3 · **Status**: open

> Identifiers only (A0011): no tracker address or link.

## Goal

Research and control data sets built locally from free spot archives, with dated coverage, documented biases and usage rights, and disjoint research and confirmation periods.

## Out of scope

- Market capitalisations — bought on an approved feasibility case with verified retention and replay rights
- Order books and tick data — deferred with execution research
- Futures and funding — separate Need or Epic

## Stories

| # | Story id | Backlog | Milestone | Story | Exit |
|---|---|---|---|---|---|
| B1 | `CVN-N018-EB-S01` | B002 | M2 | Universe and dates of the first campaign | Market, liquidity, dates, frequency, retention and replay rights fixed; every period already seen excluded from confirmation |
| B2 | `CVN-N018-EB-S02` | B037 | M2 | Versioned archives and availability dates | Two revisions of a file stay replayable; a time-unit mismatch is detected; a future version is invisible at decision time |
| B3 | `CVN-N018-EB-S03` | B038 | M2 | Point-in-time investable universe | The reference set with listing, renaming, delisting, suspension and price gap gives the expected list and exclusion reasons at each date |
| B4 | `CVN-N018-EB-S04` | B039 | M2 | Map of the periods already exposed | A date consumed under another name or venue stays excluded; no training target overlaps the test period |
| B5 | `CVN-N018-EB-S05` | B016 | M4 | Time-stamped news and revisions | A dispatch corrected after the decision stays invisible at that date |
| B6 | `CVN-N018-EB-S06` | B050 | M4 | Prospective cohort without a broker | Each prediction and its version recorded before the deadline; silences and delays stay in the denominator |

Milestones M0 to M4 are defined in the Need, section 6. The backlog reference is the owner's working reference; the Story id is the identifier used everywhere else.

One Story in progress at a time (A0010).

## Exit criteria

- [ ] Every instrument has a permanent identifier and dated membership
- [ ] Daily gaps, publication delays and reused symbols are detected
- [ ] Usage rights recorded with their date for each source
- [ ] Research and confirmation periods are disjoint, or the reason to stop is documented

## ADRs

Relies on A0002 (invariant 7) and A0003 (invariants 5 and 6).

## Risks

| Risk | Mitigation |
|---|---|
| The control venue lacks instruments delisted before late 2022 | Use it as a control within its qualified period only |
| Universe too narrow in early years | Research starts when the eligible universe reaches the charter's minimum breadth |
| Too little fresh data for confirmation | Document it; continue technical controls and defer the economic conclusion |
| Archive terms change | Record the terms' date; re-check before each campaign |
