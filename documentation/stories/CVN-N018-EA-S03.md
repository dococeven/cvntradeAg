# Story `CVN-N018-EA-S03` — Charter and baseline frozen

**Epic**: `CVN-N018-EA` — Initialisation and governance · **wp**: `wp#312` · **Issue**: #21 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Fix, before any judge is written, the rules that it will read (a campaign charter) and the answers that it must give (a reference table), and settle what remains of the pilot of 2026-12-26.

## Scope

- In: the strict reader of a charter, a dummy charter for M1, the reference table, the CI check of the founding ADRs, the recorded gap of the pilot; the entry of `CVN-N018-EG-S08` in the Need.
- Out: admission (`CVN-N018-EC-S01`), verdicts (`CVN-N018-EC-S02`), registry, anchors and refusal of an unanchored charter (`CVN-N018-ED-S01`), the charter of a real campaign (M3).

## Acceptance criteria

- [x] CI checks the founding ADRs and the versioned charter: `adr_index` (`scripts/hygiene.py`); `tests/controls/test_reference.py`, `tests/test_charter.py`.
- [x] The pilot's twelve research verdicts are replayed on authorised private fixtures, or the gap is recorded and a distinct synthetic case is used: the second branch, see "Gap of the pilot".
- [x] The pilot's confirmation is never reopened: no file of the pilot was opened in this Story.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`, "After M0":

- [x] `CLAUDE.md` and `documentation/process/COMMITTEE_CONTEXT.md` say that M0 is over, and that the script and the single call are not on `main`.

## Gap of the pilot

The twelve verdicts of the pilot of 2026-12-26 are **not replayed**. The owner confirmed on 2026-12-31 that the recorded verdicts exist, in the original report, but could not confirm the exact version of the judge, the exact data with their checksums, nor the right to keep and use them. The verdicts are therefore neither confirmed nor contradicted here. The pilot is not rebuilt, and its confirmation is not reopened. The eleven synthetic cases of the plan (§3.5) are used instead.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ea-s03-charter-baseline` |
| Plan dossier | `documentation/reviews/2026-12-31-CVN-N018-EA-S03-charter-baseline-plan.md` |
| Plan review | Revision 1: `PASSED`, session `9c98ca7a`, `meeting#304` |
| PR | #22 |
| PR review | Revision 1: `REJECTED`, session `03608e27`, `meeting#305`: two gaps of the ADR index check. Revision 2: `REJECTED`, session `9bb15c6e`, `meeting#306`: two narrower gaps of the same check. Revision 3: `PASSED`, session `a55b3787`, `meeting#307` |
| Merged | 2026-12-31 (by the owner), `66d5b7f`; CI green on `main` |
