# Epic `CVN-N018-ED` — Judge and registry

**Letter**: D · **Milestones**: M1 to M4 · **wp**: pending tracker import · **Issue**: #5 · **Status**: open

> Identifiers only (A0011): no tracker address or link.

## Goal

The private append-only registry with atomic budgets, the trace and replay of every decision, the data reader with its own access log, and the gate that blocks any campaign without the K1–K4 evidence.

## Out of scope

- The simulation engine and the strategy contract — `CVN-N018-EE`
- The admission filter, the verdict boundaries and the qualification of the judge — `CVN-N018-EC`

## Stories

| # | Story id | Backlog | Milestone | Story | Exit |
|---|---|---|---|---|---|
| D1 | `CVN-N018-ED-S01` | B005 | M1 | Trial reservation and sealed data | Two requests for the last trial give one atomic debit; a repeated request returns the same state; after an interrupted read, a second opening fails. Simulated until `CVN-N018-ED-S04` |
| D2 | `CVN-N018-ED-S02` | B008 | M1 | Every decision traced and replayed | On a synthetic case, replaying the frozen agent output reproduces the verdict exactly and the metrics within tolerances |
| D3 | `CVN-N018-ED-S03` | B043 | M2 | Variants and negative results linked | A rejected hypothesis renamed is blocked; every evaluated variant has a parent and a debit |
| D4 | `CVN-N018-ED-S04` | B044 | M2 | Confirmation controlled independently of the judge (K4) | A read without approval or log fails; only the frozen batch enters; after a failure following the read, the second access is refused |
| D5 | `CVN-N018-ED-S05` | B046 | M3 | No campaign without the K1–K4 evidence | Removing each proof in turn prevents the start; replacing the judge, the charter or the batch after approval forces requalification |
| D6 | `CVN-N018-ED-S06` | B028 | M4 | Observability tools compared | A trial linked to its calls, costs and latencies; no raw data or sensitive identifier in traces |

Milestones M0 to M4 are defined in the Need, section 6. The backlog reference is the owner's working reference; the Story id is the identifier used everywhere else.

One Story in progress at a time (A0010).

## Exit criteria

- [ ] K2 to K4 pass on synthetic campaigns; the K1 evidence comes from `CVN-N018-EC-S04`
- [ ] Decisive reception test: a too-weak hypothesis, two concurrent requests for the last slot and a confirmation interrupted after reading produce, in order, a refusal without debit, one reservation, one opening and no promotion
- [ ] A reviewer can verify it without the sealed data

## ADRs

Implements A0002 (invariants 4 to 8) and A0004 (invariants 2 and 9).

## Risks

| Risk | Mitigation |
|---|---|
| A flaw no control exercises | Independent recomputation of the decisive statistics |
| Cost assumptions wrong | Report the maximum bearable cost with every verdict |
| Qualification passes by declaring a very large detectable effect | Admission compares it with capped expected effects (A0004 invariant 5) |
