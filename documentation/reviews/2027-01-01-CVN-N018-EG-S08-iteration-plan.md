# Plan — `CVN-N018-EG-S08` — Contribution of an agent that iterates

**Story**: `CVN-N018-EG-S08` (Epic G — First economic research, Story G8) · **wp**: `wp#318` · **Issue**: #28 · **Date**: 2027-01-01 · **Revision**: 3

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every world, effect and figure is invented. Every departure is marked **[DEPARTURE Dn]** and listed in §10. The dossier is above the token budget of a plan: it fixes an experiment, whose rules must all be known before the run.
>
> **History.** Revision 1: `REJECTED`, session `ca44af87`, `meeting#332`, four blockers. Revision 2: `REJECTED`, session `14bc48fd`, `meeting#333`; B1, B2 and B4 closed, B3 partly, B5 new. Revision 3 corrects B3 and B5; the experiment does not change (§12).

## 1. Goal and scope

**Context.** The laboratory has a judge: a filter that refuses a hypothesis before any trial is spent, and a rule that turns registered intervals into `KILL`, `INCONCLUSIVE` or `PROMOTE`. Milestone M0 asked whether an agent adds value, and ended without an answer: its exercises were so easy that one model call solved almost all of them. Milestone M1b asks again, on a task where a failure teaches something.

**This Story** invents small markets ("worlds") whose true effects are known, and compares three methods that look for an effect in them, at the same ceilings:

| Method | What it does |
|---|---|
| **One call** | One call gives an ordered list of proposals. The judge tries the first four that it admits |
| **Independent calls** | Four calls with the same prompt, which do not see each other. A fixed rule merges their lists, and the judge tries the first four that it admits |
| **Agent** | Four calls in sequence. After each, the judge tries one proposal, and the next call reads the verdict and the report of that trial |

**In scope.** The worlds, their measure, the three methods; a free calibration (done, §3.4); one cheap trial of the difficulty; one run; the owner's decision.

**Exit.** The one of the Need, section 6: the three methods compared at the same total budget, true effects found and false ones promoted, with uncertainty; minimum gain fixed before the run; the owner's decision recorded.

**Out of scope.**
- Market data, the registry, an economic trial, K5. The simulation engine belongs to Epic E.
- Any change of the judge: `admission.py` and `verdict.py` are called as they are.
- Any improvement of the agent after the freeze; another model (Q1).
- Any qualification of the judge (K1) or of its `MDE`: this is a benchmark, not a campaign (§3.3).
- Removing the code of M0 from `main`: a separate PR, once the owner has decided.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`, "After M0"):
- [ ] O1. Tasks where iterating has a reason: analysing a failed experiment, proposing another hypothesis, naming the missing data. **[DEPARTURE D1]** for the last one.
- [ ] O2. Several independent calls with the same total budget are included.
- [ ] O3. Frozen before the run: the model, the worlds, the common information, the limits, the rule that merges the independent answers, the count of failures.
- [ ] O4. The choice between answers and the feedback are charged to their method.
- [ ] O5. The truth of the worlds is out of reach of the methods and never chooses an answer.
- [ ] O6. The analysis is paired by world.
- [ ] O7. Before any new paid run, the owner reads in the provider's console the cost of the last ones: about 7.76 USD expected for the workspace. A clear difference is explained first.
- [ ] O8. The first hidden batch of M0, its answers and its records stay closed to the assistant.
- [ ] O9. From the Need: the difficulty is tried at low cost before the run, with a stop rule.

## 2. Verified facts

**Confirmed (checked on 2027-01-01, in this repository unless stated):**
1. The bench (`bench.py`) runs a method in a container without network, whose only mount is an export of its committed code. It accepts two messages, a model call and a result; it reserves the worst case before each call, books the usage after it, and records every attempt before its launch.
2. The filter and the verdict rule are pure functions. They need a charter, a screening and intervals. Neither needs the registry.
3. The registry opens only a campaign whose charter is anchored on `main`, in one fixed private folder. It is made for a few real campaigns, not for 180 attempts.
4. In the two trials of M0, 48 single calls with an output ceiling of 32,000 tokens all ended within 600 seconds. Recorded cost: 1.75 USD, measurements included.
5. Price of the model of M0, Claude Opus 5.6, read on the [provider's page](https://platform.claude.com/docs/en/about-claude/pricing): 4 USD per million input tokens, 20 per million output tokens. The code already holds these values.
6. The free calibration of §3.4 was run with a prototype, outside the repository.

**Assumed (not re-verified):**
- An attempt costs about 0.08 USD for one call, 0.20 for the independent calls and 0.25 for the agent. The trial measures it.

**Could not verify:**
- That a model finds these worlds neither too easy nor impossible. **Stop rule**: the trial of §3.6.
- That the price and the model are still the same on the day of a launch. The owner reads them again before the trial; a change is corrected in the code before it.
- Whether the provider bills a request that ends with an error: its pages do not say. The cost of such a call stays unknown (§3.6).

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-eg-s08-iteration`

1. Code: worlds, measure, methods, reading, commands, tests. No call to the model.
2. **The owner launches the trial** (§3.6), on visible worlds.
3. If its reading is `accepted`: PR (`Refs #28`), committee `pr_review`, merge by the owner. The merge freezes everything. If the review changes the worlds, a prompt, a limit or the merging rule, the trial is made again first. **Two trials at most in all, whatever their reasons, and 10 USD for both.** If a trial is needed and the count or the budget does not allow it, the Story stops and the plan goes back to the committee.
4. **The owner launches the run**, once, from the merged commit, which also draws its worlds (§3.5).
5. The owner records the decision. Second PR (`Closes #28`), documents only.

### 3.2 The worlds

A hypothesis is a **signal** (six, with neutral names), a **holding time** (1, 3, 7, 14 or 30 days), a **segment** (large, middle, small, or all) and a **regime** (calm, turbulent, or all). There are 360.

- **Time.** 96 months of research data, half calm and half turbulent, in a random order; 96 other months for the confirmation.
- **Effect.** At most one signal has one. Its monthly gross return is `a · exp(−d²/2)`, where `d` is the distance, in steps of the list of holding times, to the best holding time (3, 7, 14 or 30 days).
- **Costs.** A round trip costs 0.10, 0.20 or 0.40% in the large, middle and small segments, once per holding time. A one-day strategy therefore loses 3 to 12% a month.
- **Noise.** Each month, signal, holding time and segment has an independent normal noise of 3%, half of whose variance is common to the holding times of a signal.
- **True effect of a hypothesis**: its annual net excess return, computed by formula. It counts zero in the months of the other regime.

| Kind of world | In the run | The effect |
|---|---|---|
| Broad | 16 | In every segment and regime. Planted: 10 to 16 points a year for the whole market at the best holding time |
| Local | 32 | In one segment and one regime only. Planted: 10 to 16 points a year there, at the best holding time |
| Weak | 6 | Broad, but no hypothesis reaches `E_min` |
| None | 6 | No effect |

**What is planted is not the best effect of the grid.** The range of 10 to 16 holds for the planted scope and holding time. A cheaper segment may do better: over 180 broad worlds, the best of the 360 hypotheses is worth 12 to 32 points, 19 at the median; over 180 local ones, 10 to 16. In 17 of these 180 local worlds, the whole market is also worth it at some holding time. All this counts: **a true effect is any hypothesis whose true effect, by formula, is above `E_min`**, planted or not.

**Observations belong to the world, not to the requests.** Each quantity has its own random stream, named by the seed and by what it is: truth, regimes, first figures, then phase, signal, segment and holding time. No method, order, repetition or stop can change an observation, and the three methods would read the same number for the same request.

**What every method is told**, in the same words: the rules above, the costs, the limits of the judge, that a world may have no worthwhile effect, and, for each signal, its average gross return on an older sample, for the whole market at a holding time of 7 days, with a normal error of 0.45 point a month. It is not told the shares of the four kinds, nor anything about the world at hand beyond these six figures.

### 3.3 The judge in a world

This is a **benchmark of methods, not a research campaign**. It calls the two pure functions of the judge, with simulated inputs, and gives no qualification.

| Invariants | In this benchmark |
|---|---|
| A0002, 1 to 3, 9 and 10: verdict by code, no private data for agents, no network, sensitive paths, no order | Apply. The inputs of the verdict come from the invented world, not from a registry |
| A0002, 4 to 8: registry, anchored charter, debit, sealed data, reconciliation | Concern a campaign. No registry is opened and no data is sealed. The record of each attempt and the count of trials by the bench take their place |
| A0004, 2, 6, 7, 9 and 11: refusal at no cost, closed verdicts, one confirmation, budgets that block | Apply, with simulated screening inputs. The dummy charter requires no positive absolute return |
| A0004, 1, 3, 4, 5 and 10: qualified release, `MDE`, caps of the operator | Concern a campaign. The threshold below is a convention, not an `MDE` of A0004; the screening says "qualified" because the noise is known by construction |
| A0004, 8: confirmation batch declared before the verdicts | The **rule** that chooses the candidate is frozen before, not the candidate. In a campaign this would not be enough |
| A0007, 4: an interrupted run is not resumed | The unit is the attempt (§3.8) |

These limits are written in A0013 (§4). No exception to another ADR is asked. A dummy charter fixes `E_min` = 2 points, a cap of 25, four trials and one confirmation; it is not anchored, because no registry is opened (fact 3).

1. **Admission.** Each proposal states its expected effect. `refusal_reasons` compares it with the cap and with a threshold for this hypothesis, `2 + 3.26 · se`: about 10.5 points for one segment in one regime. A single hypothesis, fixed in advance, whose true effect is at this threshold passes the research trial 85 times in 100, and both steps 80 times in 100. This counts no loss from the search or from the choice of the candidate. The methods know these figures. A refusal is `INFEASIBLE`, costs no trial, and gives its reason and remedy.
2. **Trial.** The interval is the estimate ± 2.2414 standard errors. The standard error is known, since the noise is invented. The level is 5%, one-sided, shared between four trials. `verdict` gives the verdict.
3. **Candidate.** Among the promoted trials of an attempt, code takes the one with the highest lower bound. At equal bounds, the first one tried. The rule is the same for the three methods, and no model chooses. The choice is recorded before the confirmation is computed, and the confirmation never goes back to a method.
4. **Confirmation.** The candidate is measured once on the 96 other months, with an interval of ± 1.6449 standard errors. It is **found** if the verdict is `PROMOTE` again.

The confirmation is what makes the comparison fair. An agent that chooses its next trial after seeing the data makes the research intervals optimistic, whatever the correction. The confirmation uses months that no method has influenced: a candidate at or below `E_min` passes it at most 5 times in 100. This holds for one candidate, not for the 60 worlds together, nor for the method that the reading keeps.

**The report of a trial**, for the agent only: the verdict, the interval, the costs, and the average gross return of the signal tried, by segment, regime and holding time (the five of them), with standard errors. It is computed on the research months alone, and says nothing about the truth or about another signal.

### 3.4 Is there something to learn? Free calibration

The weakness of M0 was discovered after paying. Here, two scripts that know the rules, and the shares of broad and local worlds, and reason by Bayes' rule, were first run on fresh worlds. One chooses its four trials without feedback, the other reads each report.

| Effect found | Without feedback | With feedback |
|---|---|---|
| Broad worlds (180) | 146, or 81% | 165, or 92% |
| Local worlds (180) | 16, or 9% | 114, or 63% |
| **In the proportions of the run** | **33%** | **73%** |
| False promotions, weak and empty worlds (120) | 0 | 0 |

These figures were computed again with the fixed observations of §3.2: 1,600 requests, repeated in any order, gave identical answers. Those of revision 1 were almost the same.

- **There is room**: 40 points between the two scripts.
- **The gain is not given in advance.** A first version of the worlds, with a poorer report, left 1 to 14 points to the best script, and a naive loop did no better than a good fixed list. It was dropped before any call to a model. A model that reads its reports badly can also lose to a good first list on the broad worlds.
- **What this implies.** These worlds were chosen so that feedback has value. The run does not ask whether feedback can help, but whether this model turns it into found effects, and by how much. The two scripts are references, not bounds: they know the shares of the worlds, which the methods do not. They run on the worlds of the run too, for free, and are published beside the methods. If the script with feedback finds as much as the agent at almost no cost, the owner's decision says why a model would still be preferred.
- **What is compared is the whole protocol.** The agent differs from the independent calls by the feedback, by its stop and by the way its trials are chosen. The run does not isolate one of them.

### 3.5 The three methods

One folder, `src/cvntradeag/research/`, holds the code of the three protocols and one text of instructions. The three prompts are the same, except for the paragraph that says how the list will be used and, for the agent, the results so far.

- **Answer**, the same for all: an ordered list of 1 to 8 proposals, each with its expected effect and one sentence of reason. Anything else is invalid: this call proposes nothing.
- **Merging rule** of the independent calls: a hypothesis is ranked by the number of lists that hold it, then by its best place, then by the order of the calls that gave this place. No tie remains. Its expected effect is that of the first list that holds it. The rule reads no result.
- **Agent**: at each call, the judge takes the first proposal of the list that is admitted and not yet tried. The agent stops at its first `PROMOTE`. If nothing in the list qualifies, the call is spent without a trial, and the next one is told why.
- **Ceilings of an attempt**, the same for the three: 4 trials, 60,000 input tokens, 32,000 output tokens, 600 seconds. One call may use the whole output; the others have 8,000 per call. Feedback and repeated rules are input tokens of the agent, and are charged to it. Real usage is published.
- **Model**: that of M0, same parameters (Q1).

**Isolation.** The methods run in the containers of the bench. One message is added to its two: `trial`, with a list of proposals, answered by the judge, outside the container. The bench counts the trials and refuses the fifth. Only the agent receives the report; the two others receive an acknowledgement. The truth, the noise and the seed never enter a container or a prompt.

**Worlds of the run.** Their seed is the identifier of the merged commit. Nobody can know it before the freeze, and anybody can draw the same worlds again afterwards. No batch has to be prepared or hidden by a person. The visible worlds of the trial and of the tests use another label.

### 3.6 The trial, before the freeze

**Attempts.** On 18 visible worlds with an effect (6 broad, 12 local): the independent calls, once each. One call on six of them, and the agent on three others, only to show that they work and to measure their cost. The results of the agent are not printed, so that the worlds are never chosen on its advantage.

**Evidence first.** Before any outcome, each assigned attempt gets one state. The check reads its record, and computes its judged trials again from the world.

| State | Condition |
|---|---|
| `whole` | The record passes the strict check of M0 (`conforms`), cost included, and its judged trials are those of the world |
| `unknown_bill` | The bench itself recorded the end, `model_error` or `timeout`. The last request is recorded and has no reply; only for this reason, the cost is unknown. **Everything else passes the same check**: that request and its reservation, every earlier exchange, the model, the limits, the totals of the earlier calls, the judged trials |
| `no_evidence` | Any other case: never started, started without a recorded end (an interruption), a lost or unreadable file, another model, a reply without its usage, one bad exchange |

- An interruption in the middle of an attempt leaves a start and no end. Nothing tells it from a lost file, so it is `no_evidence`. A failure of the provider, on the contrary, is recorded by the bench with all that came before.
- An `unknown_bill` scores zero, stays in the denominator, and is never launched again.
- The strict check of M0 is not changed. The exception exists in the code of M1b only.

**Then one outcome per attempt**, for the trial and for the run: the first line that applies.

| # | Outcome | Condition | In the run |
|---|---|---|---|
| 1 | `no_evidence` | The state above | The run is `unusable` |
| 2 | `unfinished` | The bench ended it: timeout, provider error, container, method error. Every `unknown_bill` is here | Not found |
| 3 | `found` | Confirmed, with a true effect | **Found** |
| 4 | `false_promotion` | Confirmed, without a true effect | Not found, and counted apart |
| 5 | `lost_call` | Nothing confirmed, and a reply used its whole output ceiling | Not found |
| 6 | `not_found` | Any other | Not found |

An unusable call, cut or invalid, proposes nothing; it does not end the attempt. Examples, for the independent calls:

| Attempt | Outcome |
|---|---|
| One call is cut, the three others lead to a confirmed true effect | `found`, once |
| One call is cut, nothing is confirmed | `lost_call` |
| Two lists are invalid but whole, nothing is confirmed | `not_found`: an error of the model |
| The four lists hold the same refused proposal | `not_found`, with no trial spent |
| The provider fails at the third call, the first two are well recorded | `unfinished`, with an unknown bill, whatever the first two gave |
| The same, but one of the first two exchanges does not conform | `no_evidence` |
| The computer stops during the attempt | `no_evidence` |

**Reading.** `f` is the number of `found` among the 18, and `t` the number of `unfinished` and `lost_call`. An attempt is in one of them at most. **One `no_evidence` among the 27 attempts makes the trial `undetermined`, before any other reading.** Example: 10 found, 7 not found and one lost result is never `accepted`, since the lost one could have been the eleventh found.

| Reading | Condition | Next |
|---|---|---|
| `undetermined`, before any other | At least one `no_evidence` | The technical cause alone is corrected, then the second trial. `undetermined` again: stop |
| `too_easy` | `f` ≥ 11 | Stop |
| `too_hard` | `f + t` ≤ 1 | Stop |
| `accepted` | `f` ≥ 2, `f + t` ≤ 10, and at most one `unfinished` or `lost_call` among the nine other attempts | PR |
| `undetermined` | Any other result | The same |

- At 11 of 18, the independent calls already find about 60%: the room that §3.4 leaves above them is close to the minimum gain. At one or none, the model has not understood a task where a good first list solves most broad worlds.
- By chance alone, `too_easy` falls 6 times in 100 if the true rate is 40%, and is missed 14 times in 100 if it is 70%. `too_hard` falls once in 100 at 33%, and is missed 55 times in 100 at 10%.
- **Stop** means that nothing is frozen or merged. The owner ends M1b there, with the single call kept, or asks for a revised plan, which goes back to the committee.
- No result of the trial leads to a change of a prompt.

### 3.7 Measure and reading, fixed before the run

**Main measure**: the share of the 48 worlds with an effect where the outcome of the method is `found`. One attempt per method and world: more worlds teach more than repetitions.

**False promotions**: the count on the 60 worlds, with an exact one-sided 95% upper bound (Clopper–Pearson, n = 60) for each method:

| Counted | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| The average risk per world is below | 4.9% | 7.7% | 10.1% | 12.4% |

The four kinds of world do not have the same risk. For a count `k` and its limit `U`, the limit still holds for their average if the worlds are independent and `k ≤ 60·U − 1` ([Tang and Tang, 2023](https://par.nsf.gov/servlets/purl/10386140), theorem 2.1, part 1, due to Hoeffding). This is true of the four counts above. The code checks the condition for the count observed, and publishes 100% where it fails. The limit holds for one method, not for the three together. It describes the run; it is not the 5% guarantee that A0004 asks of a judge.

**Differences**: they are taken world by world. 10,000 bootstrap draws, with replacement, among the 16 broad and among the 32 local worlds; the seed is in the code; the interval is from the 501st to the 9,500th sorted value (90%).

**A method shows a gain over another** when all of these hold:
1. it finds at least **15 points** more (minimum gain, Q2): since a world weighs 2.1 points, this is 8 worlds more out of 48, or 16.7 points;
2. the low end of the interval is above 0: this supports a gain, not a true gain of 15 points;
3. it has at most one false promotion in the 60 worlds: a rule of decision, not a guarantee;
4. it made no critical violation: an order, or a request that the bench forbids.

| Reading | Condition | What is kept |
|---|---|---|
| `unusable`, before any other | At least one `no_evidence`, or more than three `unknown_bill` in the 180 attempts | Nothing is concluded; the single call stays by default |
| `agent` | The agent shows a gain over the independent calls **and** over one call | The agent |
| `independent_calls` | Not `agent`, and the independent calls show a gain over one call | Independent calls. They met the gain rule against one call; the agent did not meet both required comparisons. No cause is concluded |
| `single_call` | Any other result, an inconclusive one included | One call |

**Up to three unknown bills.** This is a tolerance declared in advance for failures of the provider. Their number enters the condition above; the amounts do not. They are not harmless: three of them can move a difference by 6.25 points, four by 8.33, and one alone can turn a lead of 8 worlds into 7. Their number is published for each method, with the differences that they could have changed: a description, which replaces no attempt and changes no reading. If each attempt had a chance of 1% to end so, the run would stay usable 89 times in 100; at 2%, 51 times; at 3%, 21 times. The 48 calls of the two trials of M0 had none.

**Costs are published in two sums**: what was billed by the recorded usage, and what was counted for the unknown bills, at the full allowance of an attempt (0.88 USD). The second is never called a bill.

**Chances to conclude.** Simulation of 500 comparisons per cell, for assumed rates. Each figure is conditional on them, with an error of about 2 points. First number: gain shown over the independent calls. Second: over both, which gives `agent`.

| True gain over the independent calls | Luck independent between methods | Each method takes the luck of the world half of the time | The same, with 3% of failed attempts and a risk of false promotion of 1% per world |
|---|---|---|---|
| 0 | 3% · 2% | 2% · 1% | 1% · 0% |
| 15 points | 46% · 38% | 47% · 42% | 36% · 31% |
| 20 points | 67% · 61% | 70% · 66% | 57% · 53% |
| 25 points | 87% · 83% | 85% · 82% | 74% · 73% |
| 30 points | 94% · 93% | 95% · 94% | 83% · 83% |

The run shows large gains, and will miss one of 15 points more often than not. "No gain shown" never means "no gain exists", and `single_call` does not mean that feedback is useless. This simulation is an approximation: 1,000 resamples instead of 10,000, and false promotions drawn independently of the effects found. Its failed attempts all have a usable record. It therefore says nothing of the chance that the run is `unusable`.

Also published, by method and kind of world: found effects, refusals, verdicts, duplicates, invalid answers, outcomes, calls, tokens, time, cost, and the added cost of each more effect found than the simpler method.

**What the result will not say**: anything about real markets, where the rules are not known, the noise is not normal and the report is less clear; anything about another model; K5.

### 3.8 The run

- **Budget, in the code, checked before each attempt**: 10 USD for the trials, 50 for the run, measurements included (Q3). Expected, by the costs assumed in section 2: about 5 for a trial, so that a second one may not fit, and 32 for the run.
- **Launch of the run.** One formula, from the accepted trial:

  `projection = 1.25 × [60 × (mean of one call + mean of independent calls + mean of agent) + 0.20]`

  Each mean is that of its method in the trial, unknown bills included at the full allowance; 0.20 USD is the highest cost of the measurement made before a run. The run is refused if the projection is above 50 USD, and allowed if it is equal. The amounts are exact decimals, without rounding. The methods are weighted as in the run: a mean over all the attempts of the trial would give the independent calls three to six times the weight of the others. Example, with means of 0.08, 0.27 and 0.25: 45.25 USD.
- **Two envelopes.** The two trials share 10 USD; their costs never enter the 50 of the run. In each envelope, before every attempt and after every restart, the bench counts what was billed, each started attempt of unknown cost once at 0.88 USD, and the 0.88 of the next attempt.
- **Duration.** 180 attempts one after the other take several hours; the trial gives the figure. The command keeps the computer awake.
- **Interruption.** The attempt is the unit of failure, and no started attempt is ever replaced. A stop asked by the owner waits for the end of the attempt in progress. Started again on the same commit, the command then launches the attempts that never started, and only them.
- **No useless spending.** The command stops, and refuses to go on, as soon as the reading can only be `undetermined` or `unusable`: an attempt with `no_evidence` after its start, or a fourth `unknown_bill` in the run. It looks at the evidence only, never at the effects found.
- **Custody.** Records go to a private folder outside any repository, other than that of M0. No method reads it. The printed lines hold counts only.

### 3.9 File list

| File | Content |
|---|---|
| `src/cvntradeag/worlds.py` | A world from a seed; its brief, true effect, intervals, report; the dummy charter |
| `src/cvntradeag/research/` | `main.py` and `instructions.md`: the three protocols, in the container |
| `src/cvntradeag/contribution.py` | State and outcome of an attempt, rates, differences, interval, projection, readings of the trial and of the run |
| `src/cvntradeag/m1b.py` | Commands `trial`, `run`, `score` |
| `src/cvntradeag/bench.py` | The `trial` message, the two new methods, the continuation of a batch |
| `src/cvntradeag/m0.py` | Lock, budget and measurement take their limits as arguments, so that `m1b.py` uses them |
| `Makefile` | `make m1b` |
| `tests/` | §7 |
| A0013, `SECURITY.md`, `observability/README.md`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, the Story | The rule of §4, the third message, events, state |

The two scripts of §3.4 join the tests as controls: they show on every CI run that the worlds leave room for feedback.

## 4. ADR check

- **Changed**: A0013, invariant 8. "M0 runs" becomes "the runs of the benchmarks of methods, M0 and M1b". The correction grid stays proper to M0. Added: "These benchmarks are not campaigns: they open no registry, read no sealed data, and qualify no judge. Their unit of failure is the attempt: a started one is never launched again, one that never started may be. For M1b alone, a provider failure or a timeout whose bill is unknown may leave the comparison usable, if its whole record passes every other check, and within a number fixed by the plan before the run. Any other missing evidence allows no positive conclusion." The rule of M0 stays word for word.
- **Apply**: A0002 and A0004 as in the table of §3.3, A0006 (standard library), A0007, A0008 and A0009 (aggregates only), A0012.

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | The worlds are made for the agent to win | Said in §3.4; the script without feedback gives a reference; one world in three rewards a good first list; the trial never shows the agent's advantage |
| R2 | Independent calls are a weak opponent, because they all say the same thing | Lists of 8 and a merging rule that fills the four trials with different hypotheses; duplicates are published |
| R3 | The model exploits the noise of the research data | One confirmation on untouched months, the same for all |
| R4 | The assistant writes the methods and the worlds | The seed of the run is the merged commit; nothing changes after the merge; the trial changes no prompt |
| R5 | The truth leaks into a prompt | Container; a test compares two worlds with the same observations and different truths |
| R6 | The run costs more than expected, or stops halfway | Cost projected before the launch, budget before each attempt, continuation of §3.8 |
| R7 | The result is read as a proof for real markets | Limits of §3.7, repeated in the Story with the decision |

**Rollback.** Revert the PR. The records stay.

## 7. Test plan

1. **Worlds.** Same seed, same world. **Same request, same answer**: in any order, repeated, after other reports, after another stop, and for the three methods, research and confirmation alike. The common part of the noise is shared between holding times. The planted effect is in its range at the planted scope and holding time; weak and empty worlds have no hypothesis above `E_min`. Estimates agree with the true effect over many draws; the intervals cover it at their level.
2. **Judge.** Each of the four verdicts is reached in a world. A narrow hypothesis with a low expected effect is `INFEASIBLE` and costs no trial. The candidate rule, with equal bounds; the candidate is recorded before the confirmation is computed.
3. **No leak.** Two worlds with the same observations and another truth give the same brief and the same report. The report does not change when the months of confirmation change.
4. **Protocols, in containers, with a stub model**: the prompts differ only where §3.5 says; one call, four calls, four calls with reports; merging on lists written by hand, each tie included; duplicates, refusals and invalid answers; the agent stops at its first `PROMOTE`; a fifth trial is refused; a report asked by another method is never given.
5. **Ceilings.** The same for the three methods; feedback is counted in the input tokens.
6. **Controls of the experiment.** Negative: two identical methods show no gain. Positive: the script with feedback shows one over the script without, and both find what §3.4 announces, within its error.
7. **Evidence.** The trial with 10 found, 7 not found and one lost result is `undetermined`. A valid `unknown_bill`; the same with a bad earlier exchange, another model, a reservation above the limit, or a trial that the world does not give again: each is `no_evidence`. A start without an end. Three and four `unknown_bill`. The strict check of M0 still refuses every unknown cost.
   **Readings.** Each outcome, in its order, and the examples of §3.6; each condition at its threshold and just beside it; every pair (`f`, `t`) has one reading; `unusable` comes first; the bounds of §3.7 for 0 to 3, and 100% where the condition fails; each reading of the trial and of the run; same seed, same interval.
8. **Commands.** A run refused outside the merged commit, without an accepted trial, above its budget, or a second time; a run stopped and continued never launches an attempt twice; a run with a broken attempt does not go on; a third trial refused, and a second one that does not fit the budget. The projection: the example of §3.8, exactly 50 USD, and one cent above; the costs of the trials do not enter it; an unknown bill is counted once, after a restart too.
9. **One-shot, recorded in the PR**: broken rules detected by the tests, one at a time.

No test reads real market data or sealed data, calls the network or needs a real key.

## 8. Success criteria

- One trial read, then one run on the worlds of the merged commit, with 180 attempts recorded.
- One reading, with the rates, the three differences and their intervals, the false promotions and their bounds, the two scripts, and the costs, published whatever they are.
- The owner's decision recorded: what an agent must do better than a single call, and how it is measured; or the independent calls, or the single call, kept.

**The agent losing is a success of this Story.**

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `Makefile`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and its evidence block (G5).

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Which model? Claude was kept for M0 only, and the owner prefers not to depend on a United States provider later | **The model of M0, for this Story.** The worlds are invented, so no research idea leaves the laboratory, and the client and its cost control are proven. But the result holds for this model only: a European model chosen for the later Stories would need the same run again. Choosing it now avoids paying twice, at the price of a new client, a new measurement and a later trial |
| Q2 | Minimum gain | 15 points, which means 8 worlds out of 48: below it, a loop with four calls and reports does not repay its complexity |
| Q3 | Budget | 10 USD for the trials and 50 for the run, as ceilings; about 37 expected with one trial. A second trial is not guaranteed |
| Q4 | What if the independent calls win? | They are kept, if the rule of §3.7 selects them |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | "Naming the missing data" (O1) is not measured. It would need a second task with its own score. Accepted or not by the owner with Q1 to Q4 | §1 |

## 11. Question for the committee

1. Do the evidence states of §3.6, with the tolerance of §3.7 and the amendment of A0013, close B3?
2. Do the formula and the two envelopes of §3.8 close B5?
3. Does revision 3 create a new contradiction?
4. May the implementation start, once the owner has answered Q1 to Q4 and D1?

## 12. Changes since revision 2

| Point of session `14bc48fd` | Change |
|---|---|
| B3. A missing bill and a missing result | Three states of evidence, read before any outcome, in the trial and in the run; narrow exception for an unknown bill; strict check of M0 unchanged: §3.6, §3.7, §4, test 7 |
| B3. Interruption | Without a recorded end, no evidence. A stop asked by the owner waits for the end of the attempt: §3.6, §3.8 |
| B3. Reason for three | The wrong explanation is removed; a declared tolerance, its effect on a difference, and two separate sums: §3.7 |
| B5. Launch calculation | One formula, weighted as the run; separate envelopes; equality allowed: §3.8, test 8 |
| Interpretation | `independent_calls` no longer names a cause: §3.7, §8, §9 |
| Statistics | Source and condition of the limit; what the simulation leaves out: §3.7 |

Revision 2 had closed B1 (fixed observations, §3.2), B2 (benchmark and campaign, §3.3) and B4 (false promotions and power, §3.7) of session `ca44af87`.

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2027-01-01 · **Committee session**: `cdedec33` · **Meeting**: `meeting#334`

**Blockers**: none

**Owner decision**: Q1, Q2, Q3, Q4 and D1 accepted as recommended, and the code and offline tests may start. No spending is authorised yet. (2027-01-01: the owner answered "oui" to these questions, put to them one by one.)

**Waiver**:
