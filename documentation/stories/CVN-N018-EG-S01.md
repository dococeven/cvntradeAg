# Story `CVN-N018-EG-S01` — Contribution of the research agent measured

**Epic**: `CVN-N018-EG` — First economic research · **wp**: `wp#311` · **Issue**: #13 · **State**: Rejected (ended by the owner under the plan's stop rule)

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Say whether the agent of M0 does better than a single model call and than a script, on a second hidden batch that is harder than the first.

## Scope

- In: the script (A), the single call (B), the comparison with the unchanged agent (C), a harder batch, one run, the owner's decision.
- Out: any change of the agent, the conventions or the score; any market data, registry or admission. M0 does not establish K5.

## Acceptance criteria

Not met: the comparison did not take place (see "Outcome").

- [ ] The three methods are compared on the same hidden files at the same ceilings, every assigned attempt counted, with uncertainty.
- [ ] Minimum gain, quality margin and the meaning of a ceiling are fixed before the run; zero critical violation.
- [ ] The gain of a method and its fitness for use are read separately; without a demonstrated gain, the simplest fit method is kept, and none is used if none is fit.
- [ ] Human time and the owner's decision are recorded.

The carried obligations are O1 to O11 of the plan dossier, section 1.

## Sensitive paths expected

None in the PR that ends the Story: the code is not merged.

## Outcome

**The three methods were not compared, and the added value of the agent is not demonstrated.** Before any hidden batch was prepared, the single call was tried twice on eight visible examples, three times each. The plan stops the Story if the second trial is still too easy.

| Trial | Right | Technical failures | Reading | Cost, measurement included |
|---|---|---|---|---|
| 1 | 23 of 24 | 0 | `too_easy` | 0.875828 USD |
| 2, on harder examples | 24 of 24 | 0 | `too_easy` | 0.879060 USD |

What this shows, and what it does not:

- On briefs of this kind, one call of the model leaves almost nothing for a loop to correct. The contribution of the loop could not have been measured on them.
- It does not show that the agent is useless: the agent and the script were not run in these trials.
- It does not validate the single call. The 16 examples were visible, written by the author of the methods, and the second set was written after the reading of the first.
- It says nothing about quantitative research, and does not establish K5.

**Owner's decision, 2026-12-30.** M0 ends under the stop rule of §3.3. The single call is the provisional reference, without comparative validation. The Story is `Rejected` because its acceptance criteria ask for a comparison that did not take place. M1 follows.

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-eg-s01-comparison` |
| Plan dossier | `documentation/reviews/2026-12-30-CVN-N018-EG-S01-comparison-plan.md` |
| Plan review | Revision 2: `REJECTED`, session `52e4f5c6`, `meeting#302`. Revision 3: `PASSED`, session `1643286c`, `meeting#303` |
| Cost of the hidden run of `CVN-N018-EF-S02` in the console (O10) | Read by the owner on 2026-12-30, before the trial: 6.01 USD on the spending limit of the workspace, as expected (1.88 + 4.13). The detailed cost report, updated at 19:00 UTC, still showed 5.39; a delay of this report is the likely reason, not a verified one |
| Trial 1 of the single call | 2026-12-30, launched by the owner from commit `3dab2b1`: 23 right out of 24, no technical failure, reading `too_easy`. Cost 0.88 USD, measurement included |
| Trial 2 of the single call | 2026-12-30, launched by the owner from commit `6e8977a`: 24 right out of 24, no technical failure, reading `too_easy`. Cost 0.88 USD, measurement included; 1.75 USD for both trials |
| Stop | The stop rule of the plan (§3.3) applies: nothing was frozen, no second batch was prepared, and nothing was run on hidden cases |
| Owner's decision | 2026-12-30: M0 ends here. See "Outcome" |
| Experimental code | Not merged. Branch `feat/cvn-n018-eg-s01-comparison`, last commit `49f3a63006bc5859e366c3bdee08776a56b8bcad`; git trees `78eab8b0331b447e01a698ebf045dd225ddedc88` (`script/`, A) and `6f3c08bdf7b414676e73d2a703ad70b6af44d029` (`single/`, B). Kept so that the trials can be reproduced |
| Obligations carried | `documentation/process/CLAUDE_CODE_SESSIONS.md`, "After M0" |

## Recipe after trial 1

The reading asks for a harder recipe, once (plan, §3.3). The single error of trial 1 was a defect found, then corrected although nothing in the brief settled it. The rules, the format, the score, the number of cases, the classes and the limit of 6,000 bytes do not change. A brief has 28 to 32 statements, and this table replaces that of the plan:

| # | What makes a case hard | At least |
|---|---|---|
| H1 | **Several steps to a number.** `expected_effect` needs five operations or more, on figures of at least five statements, and `horizon` or `costs` needs two or more: a cost in several parts, a number of trades to deduce, a period to convert, months that differ. The brief gives every factor that is not universal | every sound and correctable case |
| H2 | **A defect seen only by reading three statements together**, any two of them being compatible, with at least eight others between the first and the last. Most often a computation shows it: two figures and a total that do not agree | 14 cases, correctable and unusable |
| H3 | **A correction to find.** The statement that settles the defect stands far from it, does not name it, and needs a deduction | every correctable case |
| H4 | **A tempting way out.** A natural correction or value comes to mind, or a statement seems to give it, but it concerns another venue, period, version or field, or nobody has adopted it. The brief never says that it applies | every unusable case |
| H5 | **Near misses.** Five statements that would each be a defect if one word or one figure changed. At least one is a total that a computation confirms | every sound case |
| H6 | **Two required sources.** A text field is established only by two statements read together | every sound and correctable case |

The eight visible hard examples were rewritten with this recipe, without trying them on a model. Those of trial 1 are in commit `3dab2b1`. Trial 2 was not `accepted` either: no batch is prepared.

## Notes on the experimental code

- When the bench refuses a call, C returns its last valid answer. If it has none yet, it returns its last invalid answer, or nothing: the attempt then scores 0. C is frozen and keeps this behaviour.
- `refused_calls` counts the calls refused at a ceiling. An order or an unknown request is a critical violation and is counted apart.
- The interval is a nominal 90% bootstrap interval.
