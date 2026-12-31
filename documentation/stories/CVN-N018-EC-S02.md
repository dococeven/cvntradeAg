# Story `CVN-N018-EC-S02` — The four verdicts

**Epic**: `CVN-N018-EC` — Statistical feasibility · **wp**: `wp#315` · **Issue**: #25 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Turn the evidence of a trial into one of four verdicts, by a rule fixed in code.

## Scope

- In: the verdict rule on registered intervals; the verdict when a required absolute return fails, with the amendment of A0004.
- Out: the computation and the level of the intervals (Epic E, `CVN-N018-EC-S04`), the record of a verdict (`CVN-N018-ED-S01`).

## Acceptance criteria

- [x] The four acceptance cases of A0004 give the four verdicts.
- [x] Changing the expected effect after admission changes nothing.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [x] The judge gives the eleven verdicts of `tests/controls/reference_verdicts.json`, which does not change.
- [x] The verdict when a charter requires a positive absolute return and only this condition fails is settled before the rule is written.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ec-s02-four-verdicts` |
| Plan dossier | `documentation/reviews/2026-12-31-CVN-N018-EC-S02-four-verdicts-plan.md` |
| Plan review | Revision 1: `PASSED`, session `f7426fd3`, `meeting#311` |
| Owner's decision | 2026-12-31: `KILL` when a required absolute return is statistically excluded, with the amendment of A0004 (plan, §9) |
| PR | #30 |
| PR review | Revision 1: `PASSED`, session `c18a6482`, `meeting#312` |
| Merged | 2026-12-31 (by the owner), `a623894`; CI green on `main` |
| Process gap | The Story was moved to `Closed` just after a failed `make obs-check` (A0013 invariant 1). The probe passed again the same day, before any other work |
