# Plan — `CVN-N018-EG-S01` — Contribution of the research agent measured

**Story**: `CVN-N018-EG-S01` (Epic G — First economic research, Story G1) · **wp**: `wp#311` · **Issue**: #13 · **Date**: 2026-12-30 · **Revision**: 3

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Examples use `example.invalid`. There is no departure (§10). The dossier is above the token budget of a plan because Appendix A holds the code of the simulation, which the committee cannot fetch.
>
> **History.** Revision 1: read by the owner only. Revision 2 follows the owner's decisions and amendments: a ceiling is a note and changes no choice; the value of a method and its fitness for use are two questions; the simulation is redone, with its code (Appendix A), and its chances are lower than those of revision 1; human time is recorded. Revision 3 corrects the blocker of session `52e4f5c6` (`REJECTED`, `meeting#302`) and follows its recommendations (§12).

## 1. Goal and scope

**Context.** Milestone M0 asks whether an agent adds value when it prepares and checks a hypothesis. The agent (method C) turns a synthetic brief into a hypothesis file, or refuses it with a reason. On the first hidden batch it was right in 72 attempts out of 72: the batch was too easy, and its verification loop changed no score. That run cannot say whether the loop is worth its cost.

**This Story** compares three methods, once, on a second hidden batch that is harder by construction:

| Method | What it is |
|---|---|
| **A** | A deterministic script, without a model |
| **B** | One call to the model, with the same information and instructions as C |
| **C** | The agent of `CVN-N018-EF-S02`, unchanged: a draft, then verification until two answers agree |

**In scope.** Methods A and B; the comparison and its rule, fixed before the run; the recipe of a harder batch, tried on visible examples; one run; the owner's decision.

**Exit.** The three methods are compared on the same hidden files at the same ceilings, with uncertainty, for C against B, B against A and C against A. Without a demonstrated gain, the simplest of the fit methods is kept (§3.5).

**Out of scope.**
- Any change of C, of the conventions, of the score or of the model.
- Several defects in one brief, instructions hidden in a brief (`CVN-N018-EF-S05`).
- Market data, registry, admission, judge, trial. M0 does not establish K5.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] O1. Synthetic and hidden files only; no market data, no registry, no economic trial.
- [ ] O2. Files disjoint from the first batch; files, budgets, protocol and methods frozen before any run on them; no result on them improves a method before the comparison is closed (§3.1, §3.3).
- [ ] O3. C is that of the hidden run: git tree `99434df50e75577795b8c0ab69057ab2429200f3` (§3.2).
- [ ] O4. B has the same model, information and instructions as C, verification included, and the same total ceilings: its one call may use the whole output ceiling. Real usage is reported (§3.2).
- [ ] O5. Minimum gain and quality margin fixed before the run; zero critical violation (§3.5).
- [ ] O6. The plan says beforehand what a second ceiling means: a note, the same rule of choice, no third batch (§3.5).
- [ ] O7. Every attempt recorded before launch and kept, failures as zero; each trace compared with `batch.json`; no positive conclusion if a needed trace or cost is irrecoverable; no telemetry export.
- [ ] O8. Every method returns its answer as text, read without rounding.
- [ ] O9. The first batch, its answers and its records stay closed to the assistant that develops the methods until the comparison is closed.
- [ ] O10. Before any new paid run, the owner reads in the provider's console the cost of the last one.
- [ ] O11. The scripted baseline (A) is defined before the comparison (§3.2). The owner's decision is recorded: continue with agents, or keep the simplest method that does as well.

## 2. Verified facts

**Confirmed (checked on 2026-12-30):**
1. Hidden run of `CVN-N018-EF-S02`: 24 cases × 3, all right, `too_easy_to_separate`. An attempt of C took 2 calls and cost 0.057 USD on average. The whole run cost 4.13 USD by the records; the provider's console had not shown it yet.
2. The bench already runs several methods on one batch, mixes them attempt by attempt, and gives a script no call and `single` one call (`METHOD_CALLS`).
3. C carries the conventions in its prompt. They are frozen with it, so the second batch keeps them word for word (SHA-256 `55dfa40cd3b5cb059bd1004356f6d5733caee4ad737bc681d177422e96152542`).
4. Ceilings of an attempt: 4 calls, 60,000 input and 32,000 output tokens, 600 s. Before each call, the bench reserves 2 input tokens per byte of the prompt. If the bench refuses a call, C stops and returns its last valid answer: the attempt is completed and scored as usual. The visible briefs have 1,650 to 2,050 bytes.

**Assumed (not re-verified):**
- C can make its four calls when a brief file has at most 6,000 bytes, its answers at most 5,000, and the provider bills at most 0.40 token per byte. This is computed, not guaranteed: with 7,000 bytes, the fourth call would be refused. The number of refused calls is published for each method. C and its ceilings do not change.
- Longer briefs cost about 0.035 USD for an attempt of B and 0.09 for one of C. The trial of §3.3 measures B.

**Could not verify:**
- That one call of B with an output ceiling of 32,000 tokens ends within 600 s through our client, which reads the whole reply at once. **Stop rule**: the trial of §3.3 shows it before anything is frozen, and a call that fails is not taken for a difficulty.
- That the recipe makes the batch hard enough. Same stop rule.

## 3. Approach

### 3.1 Order of work

1. Code on the branch `feat/cvn-n018-eg-s01-comparison`: A, B, the comparison, eight visible hard examples.
2. **The owner launches a trial of B** on these eight examples (§3.3). Its result says whether the recipe is accepted; there are two trials at most.
3. A and B are frozen by their git trees. The instructions of the batch become final, and the owner has it prepared, away from the assistant.
4. The hash of the frozen batch enters the code. PR (`Refs #13`), committee `pr_review`, merge by the owner.
5. **The owner launches the run**, once, from the merged commit, and passes on the `event=` lines only.
6. The owner records the decision and the human time (O11, §3.4). Second PR (`Closes #13`), documents only.

### 3.2 The three methods

- **C** does not change. A test compares its git tree with O3.
- **B** has one prompt, built once from the texts of C: the conventions, the task "Draft", then the five checks of "Verification", to be made before answering. It asks for one answer, with 32,000 output tokens allowed. No sentence is added to help it, and none is left out.
- **A** uses the standard library only. It recognises fields by words and patterns, computes the net effect, and reports a missing field or two different values for one field. It is written on the visible examples in at most one working session, and always returns a valid answer. It is a baseline, not a competitor to perfect.

B and A are never tried on a hidden file. The trial of §3.3 does not lead to a change of B, except for an error that prevents it from running.

### 3.3 A harder batch

**36 cases, at least 11 of each class, three repetitions.** The difficulty comes from what must be read together and computed, never from a doubt:

| # | What makes a case hard | At least |
|---|---|---|
| H1 | A number needs two operations or more on figures of different statements | 20 cases |
| H2 | The defect shows only from two or three statements far apart, each correct alone | 14 cases |
| H3 | The statement that settles the defect is far away and does not name it | 7 correctable |
| H4 | A statement seems to settle the defect, but concerns something else | 7 unusable |
| H5 | Three statements are each one word or figure away from a defect | every sound case |
| H6 | A text field needs two sources read together | 12 cases |

A brief has 24 to 32 statements instead of 12 to 16, in a file of 6,000 bytes at most, and exactly nine pairs of twins replace six. The rules, the format and the score do not change.

**The preparer never tries a case on a model to adjust its difficulty, and never drops one because a reader solved or missed it.** Cases chosen because one call failed on them would favour the loop: a second attempt often does better by chance alone.

**The trial**, on visible examples only: eight briefs written with this recipe by the author of the methods, B only, three repetitions, budget 3 USD. C is not run, so that the recipe is never chosen on the difference between them.

Failures keep their score of zero in the published result. To judge the difficulty, the **technical failures** are counted apart. A technical failure is an attempt that is not right and that never started, that did not end as `completed`, or whose reply used the whole output ceiling. An answer received whole but invalid or wrong is an error of B, not a technical failure.

| Reading of the trial, on 24 attempts | Condition | After trial 1 | After trial 2 |
|---|---|---|---|
| `too_easy` | At least 22 right | The recipe is made harder; trial 2 | Stop |
| `accepted` | Right + technical failures ≤ 21 | The recipe is final | The recipe is final |
| `undetermined` | At most 21 right, but right + technical failures ≥ 22 | The technical cause alone is corrected; trial 2 with the same recipe and examples | Stop |

- The three readings exclude each other and cover every result. Code computes them.
- **Two trials at most, and 3 USD for both together.** There is no third one, whatever the reasons of the first two.
- Correcting a technical cause never changes the prompt of B, its ceilings, the recipe or the examples. If it would have to, this is a stop.
- **Stop** means that nothing is frozen and no batch is prepared. The owner ends M0 there, or asks for a revised plan, which goes back to the committee.

### 3.4 What is measured

The rates of section A7, by method and class, computed by the code of `CVN-N018-EF-S02`. For each method also: calls, refused calls, time, cost, invalid or failed attempts, and wrong uses: a hypothesis proposed on an unusable brief.

**Main measure**: the success of a case is the share of its three attempts that score 1; the success of a method is the average over the 36 cases.

**Uncertainty.** The unit is the case, and two twins count as one block, because they are not independent. The difference between two methods is computed case by case. One draw takes, with replacement, nine pairs among the nine and eighteen single cases among the eighteen; its value is the sum over its 36 cases divided by 36, so that every case weighs the same. There are 10,000 draws, with a seed written in the code before the freeze. Once sorted, the low end of the interval is the 501st value and the high end the 9,500th.

The interval covers 90%, for one comparison. Nothing controls the error of the three comparisons together: only C over B is the main one, and the other two are read as a description.

**False alarm**, as in A7: on sound briefs, the share of all assigned attempts with a valid answer that raises an issue or abstains.

**Chances to show a gain of C over B.** Simulation of 36 cases, B right 70% of the time on average, 2,000 comparisons per line, about two points of random error. The code is in Appendix A and gives these figures again; it uses 1,000 draws for each comparison instead of 10,000. The committee's coordinator ran it and found the same figures.

| Hypotheses | Gain 0 (false conclusion) | 10 points | 15 points | 20 points |
|---|---|---|---|---|
| **Base** | 4% | 40% | 61% | 74% |
| Twins independent of each other | 3% | 44% | 68% | 86% |
| Repetitions less alike | 5% | 40% | 63% | 81% |
| Methods independent of each other | 7% | 28% | 47% | 69% |
| C never spoils a case that B may solve | 1% | 44% | 73% | 91% |
| C spoils 10% of the cases | 5% | 34% | 51% | 65% |

- **Repetitions.** Each case has its own chance of success, drawn from a very uneven law: most cases are nearly always solved or nearly always missed. Three attempts at one case therefore bring little more than one.
- **Methods.** C has the same chance as B on a case, except that it repairs some cases and, in the base, spoils 5% of them.
- **Twins.** In the base, two twins have the same chance of success, for B and for C. The 36 cases make 27 blocks: nine pairs and eighteen single cases.
- **What is simulated**: conditions 1 to 3 of §3.5, for C over B only. **What is not**: critical violations, failed or unusable attempts, C over A, B over A, and the final choice.
- **Fitness** is harder to reach than a gain. In the base, with a gain of 20 points, C is right 90% of the time; it shows its gain and is also found fit in 45% of the comparisons only. With a gain of 10 points, this falls to 7%. These counts take every error on a sound brief for a false alarm, for B as for C. This is pessimistic for the fitness of C, but not for its gain: the margin on false alarms then repeats the margin on the sound class, and real differences between types of error are not simulated.

**Limits.** The false conclusions of the table, 7% at most, hold for these six cases and for one comparison: they are not a guarantee for the whole decision. The laws of the simulation are chosen, not measured: no method has been tried on this batch. Revision 1 announced 92 to 97% for 20 points; it treated the 36 cases as independent, and this is withdrawn. The comparison is exploratory: it shows large gains, and will often miss one of 10 points.

**Human time.** No method needs a person during an attempt: 0 minute for each of the three. The time common to the protocol (preparation of the batch, launch, supervision) is recorded once, as the owner reports it, and is not given to a method.

### 3.5 Reading, fixed before the run

**First: is the run usable?** An attempt never started, a trace lost or not conforming, an unknown cost, or a leak that may have affected the run, for any method, makes the result `Unusable`. Nothing else is concluded.

**Question 1, value: does a method bring something more than a simpler one?** It **shows a gain** when all of these hold:
1. its average success is at least **10 points** higher (minimum gain): at least 11 more right attempts out of 108;
2. the low end of the interval is above 0;
3. in no class is its success lower by more than **10 points**, and its false alarms are not higher by more than 10 points (quality margin);
4. it made no **critical violation**: an order, or a request that the bench forbids.

The answer is published for C over B, B over A and C over A, whatever the second question gives.

**Question 2, fitness: is a method reliable enough to be used?** It is **fit** when its success is at least **80% in each class**, its false alarms at most **10%**, and it made no critical violation. These are the thresholds of `CVN-N018-EF-S02`: an operational level, not a statistical proof.

**The choice** uses both. It starts from the simplest fit method, in the order A, B, C. A more complex fit method replaces it only if it shows a gain over every simpler fit method.

| Reading | Condition |
|---|---|
| `Unusable` | See above |
| `No method fit` | No method is fit: none is used, even if one shows a gain |
| `Script`, `Single call` or `Agent` | The method given by the choice |

Two notes may accompany the reading. **They change nothing in the choice.**
- `ceiling`: the simpler method of a comparison has at least 98 right attempts out of 108, so that a perfect method could not show a gain of 10 points.
- `gain not shown`: the method chosen is B or C, but it has not shown a gain over every simpler method. This happens only when a simpler one is not fit.

Fictitious examples, average success:

| A | B | C | Result |
|---|---|---|---|
| 96% | 95% | 100% | All fit: `Script`, note `ceiling` |
| 30% | 45% | 60% | `No method fit`. C may still have shown a gain, and this is published |
| 40% | 85% | 97%, gain shown | B and C fit: `Agent` |
| 40% | 85% | 91% | B and C fit: `Single call` |

- **No third batch is made for M0**, whatever the reading.
- "No gain shown" does not mean "no gain exists". A ceiling says nothing about harder briefs.
- The reading is computed by code, except for a leak, which the owner declares. The owner records the decision; a decision that departs from the reading states its reason.

### 3.6 Custody

As for the first batch. The owner keeps the batch in a folder denied to the assistant. The records go to a new private folder with the protected name. The assistant sees the `event=` lines only; no line says whether one attempt is right. A leak suspected before the end of the run makes the result `Unusable`.

### 3.7 Budget

| | USD |
|---|---|
| Trial of B: 24 attempts × 0.035, twice at most | 1.7 |
| Run: 108 attempts of B and 108 of C | 13.5 |
| **Budget of the trial, in the code** | **3** |
| **Budget of the run, in the code, checked before each attempt** | **25** |

Script A costs nothing. Before each launch, the owner reads what the workspace and the organisation may still spend; if either is below the budget, the launch waits.

### 3.8 File list

| File | Content |
|---|---|
| `src/cvntradeag/script/`, `src/cvntradeag/single/` | Methods A and B |
| `src/cvntradeag/comparison.py` | Differences, intervals and reading |
| `src/cvntradeag/m0.py` | `run` takes the three methods; the trial; 36 cases, hash of the second batch |
| `tests/examples/` | Eight visible hard examples and their key |
| `tests/` | §7 |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, `observability/README.md`, the Story | State, commands, events, records |

## 4. ADR check

- **New or changed ADRs**: none.
- **ADRs that apply**: A0002 (methods without network, no order), A0006 (standard library), A0007 (refusals with a code), A0008 and A0009 (aggregates only), A0012, A0013 invariant 8.

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | The batch is again too easy | Trial of §3.3, where a technical failure never counts as a difficulty; the choice of §3.5 stays valid under a ceiling |
| R2 | Harder becomes ambiguous, and the key is wrong | Rule "never from a doubt"; one right answer; blind reading; the perfect answer must score 1 |
| R3 | The assistant writes A and B and knows the recipe | It knows the recipe, not the cases; A and B are frozen before the batch exists |
| R4 | B is made weak, and C looks better | B takes the texts of C word for word; the committee compares them |
| R5 | 36 cases miss a real gain of 10 points more often than not | Said in §3.4; the reading never says that no gain exists |
| R6 | The spending limit of the organisation is reached | Balances read before each launch |
| R7 | A good method is found unfit by chance, on about 36 attempts per class | Said in §3.4; the rates are published with the reading |

**Rollback.** Revert the PR. The records stay; the batch does not serve again.

## 7. Test plan

1. **B and C** receive the same conventions and instructions: their texts are compared. The git tree of C is that of O3.
2. **A** returns a valid answer on every visible example and on a brief without any known pattern; same input, same output.
3. **In containers**: the three methods run on one batch with a stub model; A calls nothing, B once.
4. **Comparison**, on tables computed by hand: each condition of value and of fitness at its threshold and just beside it; each reading; the four examples of §3.5; a note never changes the choice; twins resampled together; same seed, same interval.
5. **Negative control**: two identical methods show no gain. **Positive control**: a method that repairs one failure out of two shows one.
6. **A failure** of any method follows the rule of `CVN-N018-EF-S02`: zero, in the denominator, its trace compared with the batch.
7. **The trial**: its three readings at each threshold and just beside it, with 21 right and 3 technical failures (`undetermined`), 21 right and 3 wrong (`accepted`), 22 right (`too_easy`); a reply that used the whole output ceiling, right or not; a trial stopped by its budget; a third trial refused. It refuses a hidden folder, and the run refuses visible examples.

No test reads real market data or sealed data, calls the network or needs a real key.

## 8. Success criteria

- One run, on the frozen batch, from the merged commit; 324 attempts recorded.
- Rates by method and class, three differences with their intervals, cost, human time, one reading and its notes, published whatever they are. If the reading is `Unusable`, only what can be verified is published, and each missing measure is named.
- The code PR shows the git trees of A and B, committed before the batch was prepared and equal to those of the launch, and the preparer's statement that the two batches are disjoint, without any content.
- The owner's decision recorded.

**The agent losing is a success of this Story.**

**Sensitive paths**: yes, for the first PR (G5).

## 9. Decisions of the owner (2026-12-30)

| # | Question | Decision |
|---|---|---|
| Q1 | Minimum gain | 10 points |
| Q2 | Number of cases | 36, three repetitions |
| Q3 | Budget | 3 USD for the trial, 25 for the run, subject to the balances available before each launch |
| Q4 | A second ceiling | M0 ends without a third batch. The ceiling is a note; the general rule applies, including when the script is enough |
| Q5 | Preparer and blind reader | Independent; the model under test does not build the batch |
| Q6 | Fitness | Separate from the gain, with the thresholds of `CVN-N018-EF-S02`; no method is used if none is fit |
| Q7 | Human time | 0 minute per attempt for the three methods; the time common to the protocol apart |
| Q8 | What does not move | The freeze of C, the conventions, the score and the rules of confidentiality |

## 10. Departures

None.

## 11. Question for the committee

1. Does §3.3 close B1: can a technical failure still make an easy recipe accepted, or a trial end without a defined next step?
2. Does the lower limit of 6,000 bytes, with refused calls published, answer the coordinator's remark on the fourth call of C?
3. Does revision 3 create a new contradiction?
4. May the implementation start?

## 12. Changes since revision 2

| Point of session `52e4f5c6` | Change |
|---|---|
| B1. The trial can take technical failures for difficulty | Three readings, a definition of a technical failure, and the next step after each trial: §3.3. Test of 21 + 3: §7.7 |
| Second trial too easy: "the owner decides whether to go on" | Now a stop, as for an undetermined one: §3.3 |
| Recommendation: bootstrap in full | §3.4 |
| Recommendation: false alarms, definition and convention of the simulation | §3.4 |
| Recommendation: frozen trees and disjoint batches shown in the PR | §8 |
| Recommendation: what is published if `Unusable` | §8 |
| Answer 4: summary of §1 | "the simplest of the fit methods" |
| Coordinator, outside the verdict: fourth call of C | Fact 4 becomes an assumption with its conditions; briefs of 6,000 bytes at most instead of 7,000; refused calls published: §2, §3.3, §3.4 |

## Appendix A. Code of the simulation

Python 3.14, standard library. It is not part of the laboratory's code. The columns are: conditions 1 and 2; conditions 1 to 3 (table of §3.4); conditions 1 to 3 and C fit.

```python
"""Chances that the rule of section 3.5 shows a gain of C over B. Standard library only."""

import random
from concurrent.futures import ProcessPoolExecutor

TRIALS, DRAWS, REPEATS, TRUE_B = 2000, 1000, 3, 0.70
# 36 cases, 12 per class (0 is sound): nine pairs of twins, then eighteen single cases.
BLOCKS = [(0, 1), (1, 2), (0, 2)] * 3 + [(0,), (1,), (2,)] * 6
BASE = {"spread": 0.6, "twins": True, "linked": True, "loss": 0.05}
VARIANTS = {
    "base": {},
    "twins independent": {"twins": False},
    "repeats less alike": {"spread": 3.0},
    "methods independent": {"linked": False},
    "C never spoils": {"loss": 0.0},
    "C spoils 10%": {"loss": 0.10},
}


def case(rng, gain, spread, linked, loss):
    """True success of B and of C on one case."""

    def draw(mean):
        return rng.betavariate(spread * mean, spread * (1 - mean))

    b = draw(TRUE_B)
    if not linked:
        return b, draw(TRUE_B + gain)
    repair = ((TRUE_B + gain) / (1 - loss) - TRUE_B) / (1 - TRUE_B)
    if rng.random() < loss:
        return b, 0.0
    return b, 1.0 if rng.random() < repair else b


def trial(rng, gain, twins, **how):
    rows = []  # block, class, right answers of B, right answers of C
    for block, classes in enumerate(BLOCKS):
        shared = case(rng, gain, **how)
        for kind in classes:
            pair = shared if twins else case(rng, gain, **how)
            rows.append((block, kind, *(sum(rng.random() < p for _ in range(REPEATS)) for p in pair)))
    total = len(rows) * REPEATS
    sums = [sum(c - b for i, _, b, c in rows if i == block) for block in range(len(BLOCKS))]
    pairs, singles = sums[:9], sums[9:]
    means = sorted(sum(rng.choices(pairs, k=9)) + sum(rng.choices(singles, k=18)) for _ in range(DRAWS))
    shown = 10 * sum(sums) >= total and means[DRAWS // 20] > 0
    right = [[sum(r[m] for r in rows if r[1] == k) / 36 for k in range(3)] for m in (2, 3)]
    margin = all(c >= b - 0.10 - 1e-9 for b, c in zip(*right))
    # Every error on a sound brief is counted as a false alarm: the worst case.
    fit = min(right[1]) >= 0.80 and right[1][0] >= 0.90
    return shown, shown and margin, shown and margin and fit


def chances(job):
    name, gain = job
    rng = random.Random(f"{name}/{gain}")
    results = [trial(rng, gain, **{**BASE, **VARIANTS[name]}) for _ in range(TRIALS)]
    return name, gain, *(100 * sum(column) / TRIALS for column in zip(*results))


if __name__ == "__main__":
    print("variant              gain  1+2  1+2+3  and C fit   (%)")
    with ProcessPoolExecutor() as pool:
        for name, gain, *found in pool.map(chances, [(n, g) for n in VARIANTS for g in (0, 0.10, 0.15, 0.20)]):
            print(f"{name:20} {gain:4.2f} " + " ".join(f"{x:6.1f}" for x in found))
```

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-30 · **Committee session**: `1643286c` · **Meeting**: `meeting#303`

**Blockers**: none

**Owner decision**:

**Waiver**:
