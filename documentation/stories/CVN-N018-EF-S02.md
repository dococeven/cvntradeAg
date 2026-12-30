# Story `CVN-N018-EF-S02` — The agent tested on hidden files

**Epic**: `CVN-N018-EF` — Research agents · **wp**: `wp#310` · **Issue**: #12 · **State**: In progress

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Measure the agent of M0 once, unchanged, on the first hidden batch: 24 synthetic cases that its author has never seen.

## Scope

- In: the check of the frozen batch, one run of three repetitions, the rates of the public conventions, the rule that reads them.
- Out: any change of the agent; the script, the single call and the comparison (`CVN-N018-EG-S01`); any market data, registry or admission.

## Acceptance criteria

- [ ] On hidden files with and without a defect, detection, false alarms and justified abstentions are measured over all repetitions, failures included.
- [ ] A rule that refuses everything fails on the valid cases.
- [ ] The hidden batch is the frozen one, and nobody who develops the agent saw a case or an answer before the end of the run. The agent sees one brief per attempt, never an answer.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [ ] Synthetic and hidden files only: no market data, no registry, no economic trial (Need, section 6).
- [ ] Cases, correction grid, sample size and number of repetitions frozen before the test; every repetition kept, failures included.
- [ ] Hidden files and answers stay outside the repository and out of reach of the three methods.
- [ ] The scoring compares each `completed` attempt with the conditions of `batch.json` before it counts.
- [ ] `CVN-N018-EF-S02` checks the SHA-256 of the first hidden batch before its first use. A suspected leak replaces the batch and erases no attempt already made.
- [ ] Every method returns its answer as the text that it produced: the score reads the numbers from this text, without rounding.
- [ ] Every attempt recorded before launch and kept in the denominator, with its trace and cost; failures score zero; no positive conclusion if a needed trace or cost is irrecoverable; no telemetry export (A0013 invariant 8).

## Sensitive paths expected

Yes: a committee `pr_review` is required for the PR that brings the code (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ef-s02-hidden-files` |
| Plan dossier | `documentation/reviews/2026-12-30-CVN-N018-EF-S02-hidden-files-plan.md` |
| Plan review | `00b976f2` (`meeting#297`): `REJECTED` on revision 2, five blockers; `1112dff6` (`meeting#298`): `REJECTED` on revision 3, two blockers; `2dbb9c51` (`meeting#299`): `PASSED` on revision 4 |
| PR | #18 |
| PR review | revision 1: session `2b512e25` · `meeting#300` · `INCONCLUSIVE`, one missing proof (P1) |
| Hidden run | |
| Cost | |
| Merged | |
