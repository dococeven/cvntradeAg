# Story `CVN-N018-EC-S01` — Admission filter before any debit

**Epic**: `CVN-N018-EC` — Statistical feasibility · **wp**: `wp#313` · **Issue**: #23 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Say, before any trial is spent, whether a hypothesis may be tried at all, and why not when it may not.

## Scope

- In: the admission filter, with its reasons and remedies, on a dummy `MDE`.
- Out: the three other verdicts (`CVN-N018-EC-S02`), the record and the debit (`CVN-N018-ED-S01`), the estimate of the `MDE` (`CVN-N018-EC-S04`).

## Acceptance criteria

- [x] Admitted only if the prerequisites hold and `E_expected ≥ MDE > E_min`: `admission.py`, `tests/test_admission.py`.
- [x] Otherwise `INFEASIBLE`, with its reason and a remedy, no debit and no performance revealed.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [x] The judge gives the verdicts of `tests/controls/reference_verdicts.json`, which does not change: here, the split between refused and admitted. The rest belongs to `CVN-N018-EC-S02`.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ec-s01-admission-filter` |
| Plan dossier | `documentation/reviews/2026-12-31-CVN-N018-EC-S01-admission-filter-plan.md` |
| Plan review | Revision 1: `PASSED`, session `a44c3471`, `meeting#308` |
| PR | #29 |
| PR review | Revision 1: `REJECTED`, session `d3ba362e`, `meeting#309`: a screening or a charter of the wrong type could give a decision. Revision 2: `PASSED`, session `63a9c7f1`, `meeting#310` |
| Merged | 2026-12-31 (by the owner), `b302c1c`; CI green on `main` |
