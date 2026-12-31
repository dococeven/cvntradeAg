# Story `CVN-N018-ED-S01` — Trial reservation and sealed data

**Epic**: `CVN-N018-ED` — Judge and registry · **wp**: `wp#316` · **Issue**: #26 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Give the judge a private registry to which lines are only added, which debits a trial before it is evaluated, and one opening of the sealed data, simulated.

## Scope

- In: the registry of a campaign; the refusal of an unanchored charter and the CI check of the anchors; one simulated opening with its access log; the rule for telemetry (A0013).
- Out: replay (`CVN-N018-ED-S02`), equivalent hypotheses (`CVN-N018-ED-S03`), real sealed data (`CVN-N018-ED-S04`), budgets of error and compute (`CVN-N018-EC-S04`).

## Acceptance criteria

- [x] Two requests for the last trial give one atomic debit; a repeated request returns the same state.
- [x] After an interrupted read, a second opening fails and no promotion is possible.

### Carried obligations

The eight obligations copied in section 1 of the plan dossier, from `documentation/process/CLAUDE_CODE_SESSIONS.md`.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5), with the owner checklist for control files.

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ed-s01-registry` |
| Plan dossier | `documentation/reviews/2026-12-31-CVN-N018-ED-S01-registry-plan.md` |
| Plan review | Revision 1: `REJECTED`, session `8d7b7684`, `meeting#313`: two registries possible for one campaign; closing possible before the reader has finished. Revision 2: `PASSED`, session `ca418170`, `meeting#314` |
| Owner's decision | 2026-12-31: judge runs export no telemetry (A0013 amended), with a reminder in `CVN-N018-ED-S05` before the first real campaign |
| PR | #31 |
| PR review | Revision 1: `REJECTED`, session `16ee26d8`, `meeting#315`: errors of the source shown; parameters that change during a request; incomplete lines accepted; a changed line number not seen. Revision 2: `REJECTED`, session `48e65f57`, `meeting#316`: wrong types accepted on reading; an access after a failure hidden by the closing. Revision 3: `REJECTED`, session `60e94b2e`, `meeting#317`: a number refused on reading under another decimal context. Revision 4: `PASSED`, session `8397ce88`, `meeting#318` |
| Merged | 2026-12-31 (by the owner), `11ed903`; CI of `main` green |
