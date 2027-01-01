# Story `CVN-N018-ED-S02` — Every decision traced and replayed

**Epic**: `CVN-N018-ED` — Judge and registry · **wp**: `wp#317` · **Issue**: #27 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Prove that a recorded decision can be found again from its record: same hypothesis, new measure, same verdict.

## Scope

- In: the replay of the research decisions of a campaign; the tolerance on the measures; the refusal of a registry written by another judge.
- Out: the real measure (`CVN-N018-EE-S01`, `CVN-N018-EE-S04`, `CVN-N018-EC-S04`), a second route of computation (`CVN-N018-EE-S05`), the dry run (`CVN-N018-EA-S04`).

## Acceptance criteria

- [x] On a synthetic case, replaying the frozen agent output reproduces the verdict exactly and the metrics within tolerances.

### Carried obligations

The obligation copied in section 1 of the plan dossier, from `documentation/process/CLAUDE_CODE_SESSIONS.md`.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ed-s02-replay` |
| Plan dossier | `documentation/reviews/2026-12-31-CVN-N018-ED-S02-replay-plan.md` |
| Plan review | Revision 1: `PASSED`, session `c11f1642`, `meeting#321` |
| Owner's decision (Q1) | 2026-12-31, for M1: 0.000001 percentage point on each bound, included; none on the verdict, so that a smaller difference that changes the verdict fails the replay. Reviewed when real measures arrive. Text drafted by the reviewer and sent by the owner |
| PR | #32 |
| PR review | Revision 1: `REJECTED`, session `6fa5997f`, `meeting#322`: the version came from the files on the disk, and the code that runs could differ (late import, stale bytecode) |
| PR review | Revision 2: `PASSED`, session `26998bd0`, `meeting#325` |
| Merged | 2027-01-01 (by the owner), commit `bcfef58`; CI of `main` green |
