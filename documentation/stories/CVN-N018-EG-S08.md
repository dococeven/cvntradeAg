# Story `CVN-N018-EG-S08` — Contribution of an agent that iterates

**Epic**: `CVN-N018-EG` — First economic research · **wp**: `wp#318` · **Issue**: #28 · **State**: In progress

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Say whether an agent that reads why a proposal failed finds more true effects than one model call, and than several independent calls, at the same ceilings.

## Scope

- In: synthetic worlds with known true effects, their measure, three methods, one trial of the difficulty, one run, the owner's decision.
- Out: market data, the registry and any economic trial; the simulation engine (Epic E); any change of the judge; K5.

## Acceptance criteria

- [ ] On synthetic worlds with known true effects, one call, several independent calls and an agent with feedback are compared at the same total budget, with the verdicts of the judge of M1.
- [ ] Every assigned attempt is counted, failures as zero, and the analysis is paired by world.
- [ ] The minimum gain and the reading are fixed before the run.
- [ ] The owner's decision is recorded, with what an agent must do better than a single call, and how it is measured.

### Carried obligations

Those copied in section 1 of the plan dossier, from `documentation/process/CLAUDE_CODE_SESSIONS.md`.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-eg-s08-iteration` |
| Plan dossier | `documentation/reviews/2027-01-01-CVN-N018-EG-S08-iteration-plan.md` |
| Plan review, revision 1 | `REJECTED`, session `ca44af87`, `meeting#332` |
| Plan review, revision 2 | `REJECTED`, session `14bc48fd`, `meeting#333` |
| Plan review, revision 3 | `PASSED`, session `cdedec33`, `meeting#334` |
| Trial 1, launched by the owner | 2027-01-01, commit `c8be378`: `accepted`. Independent calls: 5 found, 13 not found, out of 18. 27 attempts completed, no unknown bill, no lost evidence |
| Cost of trial 1 | 2.77 USD, measurement included: 0.2008 for 6 attempts of one call, 2.3730 for 18 of independent calls, 0.1721 for 3 of the agent |
| PR review, revision 1 | `REJECTED`, session `7d715502`, `meeting#335`, six blockers. Two of them change the prompt and the reading of an answer, which trial 1 had frozen: trial 2, the last one, is needed |
| PR review, revision 2, before trial 2 | `REJECTED`, session `099eaf1c`, `meeting#338`, five blockers, all corrected before any new payment. One changes the reading of a number in an answer, which trial 2 will freeze |
| PR review, revision 3, before trial 2 | `REJECTED`, session `c9fc36e1`, `meeting#341`, one blocker, in the reader of the evidence only |
| PR review, revision 4, before trial 2 | `PASSED`, session `26a15b90`, `meeting#342`. It allowed trial 2 only |
| Trial 2, launched by the owner | 2027-01-01, commit `0ece287`: `accepted`. Independent calls: 4 found, 14 not found, out of 18. 27 attempts completed, no unknown bill, no lost evidence, no technical failure. It is the last trial: what it froze does not change any more |
| Cost of trial 2 | 3.29 USD, measurement included: 0.2044 for 6 attempts of one call, 2.8685 for 18 of independent calls, 0.1920 for 3 of the agent. Both trials: 6.06 USD, for a ceiling of 10 |
| Projection of the run | 19.56 USD, safety of 25% included, for a ceiling of 50. The command computes it again before the run |
