# Epic `CVN-N018-EA` — Initialisation and governance

**Letter**: A · **Milestones**: M0, M1 · **wp**: `wp#300` · **Issue**: #2 · **Status**: open

> Identifiers only (A0011): no tracker address or link.

## Goal

A public repository with its governance, CI and founding ADRs; the mechanical refusal of any real order and of any private data in the repository; the isolated bench on which M0 compares its three methods; the frozen charter with the pilot of 2026-12-26 as baseline; and the dry run that shows the laboratory refusing and stopping cleanly.

## Out of scope

- Historical data ingestion — `CVN-N018-EB`
- Any change to the judge's statistics — `CVN-N018-ED`
- Reopening the pilot's confirmation period — never

## Stories

| # | Story id | Backlog | Milestone | Story | Exit |
|---|---|---|---|---|---|
| A1 | `CVN-N018-EA-S01` | — | M0 | Governance layer of the repository: process, guardrails, CI, governance ADRs A0001 and A0006–A0013, founding ADRs A0002–A0004, anchors file | Script tests and `repo-hygiene` green on an empty project; ADR index checked |
| A2 | `CVN-N018-EA-S02` | B001 | M0 | No real order, no private data, and an isolated bench for the three methods | On a synthetic case every order is refused before the network; no brokerage key exists; a CI test fails on a committed data file, log or registry. One synthetic file feeds the script, the single model call and the agent, with the same information and ceilings; answers, registry and orders are out of their reach; versions, duration, calls and cost are logged for every attempt |
| A3 | `CVN-N018-EA-S03` | B034 | M1 | Charter and baseline frozen | CI checks the founding ADRs and the versioned charter; the pilot's twelve research verdicts replayed on authorised private fixtures, or the gap recorded and a distinct synthetic case used; the pilot's confirmation never reopened |
| A4 | `CVN-N018-EA-S04` | B036 | M1 | Dry run that fails cleanly | After approval, one command shows a free refusal, one debit for two concurrent requests, and an interrupted read with no reopening and no promotion, on dummy data; a third party reconstructs it from the redacted traces |

Milestones M0 to M4 are defined in the Need, section 6. The backlog reference is the owner's working reference; the Story id is the identifier used everywhere else.

One Story in progress at a time (A0010).

## Exit criteria

- [ ] Governance and skills cloned and adapted
- [ ] GitHub settings applied by the owner and the governance wiring checked (`make obs-check`)
- [ ] Baseline reproduced, or its absence documented with a synthetic replacement
- [ ] The dry run fails cleanly and a third party reconstructs it from the redacted traces
- [ ] No market data, registry or access log in the repository

## ADRs

Introduces the founding ADRs A0002, A0003 and A0004, and the governance ADRs A0001 and A0006 to A0013.

## Risks

| Risk | Mitigation |
|---|---|
| Governance weight delays the first result | Clone existing wiring; add no new process |
| Private data committed to a public repository | Ignore rules now; CI check in `CVN-N018-EA-S02`, before any data Story |
| Pilot inputs missing | Record the gap; qualify a synthetic baseline; do not rebuild the pilot from fresh data |
