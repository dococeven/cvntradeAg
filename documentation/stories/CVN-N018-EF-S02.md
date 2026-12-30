# Story `CVN-N018-EF-S02` — The agent tested on hidden files

**Epic**: `CVN-N018-EF` — Research agents · **wp**: `wp#310` · **Issue**: #12 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Measure the agent of M0 once, unchanged, on the first hidden batch: 24 synthetic cases that its author has never seen.

## Scope

- In: the check of the frozen batch, one run of three repetitions, the rates of the public conventions, the rule that reads them.
- Out: any change of the agent; the script, the single call and the comparison (`CVN-N018-EG-S01`); any market data, registry or admission.

## Acceptance criteria

- [x] On hidden files with and without a defect, detection, false alarms and justified abstentions are measured over all repetitions, failures included. See "Result".
- [x] A rule that refuses everything fails on the valid cases. The run is refused if refusing scores on any case of the key (`is_usable`), and it was not refused; `test_the_rules_that_do_not_read`.
- [x] The hidden batch is the frozen one, and nobody who develops the agent saw a case or an answer before the end of the run. The agent sees one brief per attempt, never an answer. Hash checked by the run before any payment; custody confirmed by the owner after it.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [x] Synthetic and hidden files only: no market data, no registry, no economic trial (Need, section 6).
- [x] Cases, correction grid, sample size and number of repetitions frozen before the test; every repetition kept, failures included.
- [x] Hidden files and answers stay outside the repository and out of reach of the three methods.
- [x] The scoring compares each `completed` attempt with the conditions of `batch.json` before it counts.
- [x] `CVN-N018-EF-S02` checks the SHA-256 of the first hidden batch before its first use. A suspected leak replaces the batch and erases no attempt already made.
- [x] Every method returns its answer as the text that it produced: the score reads the numbers from this text, without rounding.
- [x] Every attempt recorded before launch and kept in the denominator, with its trace and cost; failures score zero; no positive conclusion if a needed trace or cost is irrecoverable; no telemetry export (A0013 invariant 8).

## Sensitive paths expected

Yes: a committee `pr_review` is required for the PR that brings the code (G5).

## Result

One run on 2026-12-30, from the merged commit `a37cad3`. Reading computed by the rule fixed before the run (plan, §3.5), and official status: **too easy to separate** (`too_easy_to_separate`).

| Rate (section A7 of the conventions) | Sound | Correctable | Unusable |
|---|---|---|---|
| Cases / attempts assigned | 8 / 24 | 8 / 24 | 8 / 24 |
| Success | 100.0% | 100.0% | 100.0% |
| Invalid or failed | 0.0% | 0.0% | 0.0% |
| Cases right 3 times, 1 or 2 times, never | 8, 0, 0 | 8, 0, 0 | 8, 0, 0 |
| Calls | 48 | 48 | 48 |
| Time | 342.1 s | 372.9 s | 197.1 s |
| Cost, all known | 1.470976 USD | 1.603380 USD | 1.023852 USD |

Detection 100.0%, false alarm 0.0%, extra issue 0.0%, justified abstention 100.0%, unjustified abstention 0.0%. All 72 attempts are `completed`.

- **The level expected on synthetic briefs is reached, and the batch cannot separate methods.** A ceiling effect is suspected: the second batch needs harder cases.
- **The loop changed no score.** The first draft was already right in the 72 attempts: no wrong draft made right, no right draft made wrong. This is a description, not the comparison with a single call, which has other instructions.
- **24 cases, not 72 observations.** A perfect class of 8 cases proves little (plan, §3.4), and the result is valid for synthetic briefs of this kind only. It does not show that the agent adds value, and it does not establish K5.

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ef-s02-hidden-files` |
| Plan dossier | `documentation/reviews/2026-12-30-CVN-N018-EF-S02-hidden-files-plan.md` |
| Plan review | `00b976f2` (`meeting#297`): `REJECTED` on revision 2, five blockers; `1112dff6` (`meeting#298`): `REJECTED` on revision 3, two blockers; `2dbb9c51` (`meeting#299`): `PASSED` on revision 4 |
| PR | #18 (code), then this record |
| PR review | revision 1: session `2b512e25` · `meeting#300` · `INCONCLUSIVE`, one missing proof (P1); revision 2: session `b4b2d4d6` · `meeting#301` · `PASSED` |
| Hidden run | 2026-12-30, launched by the owner on the frozen batch; no earlier run or spending in its private folder. The owner confirmed that the batch stayed private. The assistant received the `event=` lines only |
| Cost | 4.130200 USD, all known: measurement 0.031992, attempts 4.098208 (0.057 on average), for a budget of 20. Provider's console: not confirmed. It still showed 1.88 USD for the workspace, the amount before the run, at its last refresh (18:00 UTC), before the run could end. The owner decided on 2026-12-30 to close the Story without waiting; the check is carried to `CVN-N018-EG-S01` |
| Merged | 2026-12-30 by the owner, squash commit `a37cad3`; CI of `main` passes (run 52807331645) |
| Obligations carried | to `CVN-N018-EG-S01`, in `documentation/process/CLAUDE_CODE_SESSIONS.md` |
