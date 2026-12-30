# Plan — `CVN-N018-EF-S02` — The agent tested on hidden files

**Story**: `CVN-N018-EF-S02` (Epic F — Research agents, Story F2) · **wp**: `wp#310` · **Issue**: #12 · **Date**: 2026-12-30 · **Revision**: 4

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Examples use `example.invalid`. Every departure is marked **[DEPARTURE Dn]** and listed in §10.
>
> **History.** Revision 1: first version, not reviewed by the committee. Revision 2, after the owner's reading: a budget of 20 USD checked before each attempt instead of a reservation of 64 USD; the checks of the batch before any paid call, in one command; the agent unchanged until `CVN-N018-EG-S01`, whatever the result. Revision 3 corrects the five blockers of session `00b976f2` and nothing else (§12). Revision 4 corrects two statements on a leak, after session `1112dff6` (§13).

## 1. Goal and scope

**Context.** Milestone M0 asks whether an agent adds value when it prepares and checks a hypothesis. The agent (method C) turns a synthetic brief into a hypothesis file, or refuses it with a reason. `CVN-N018-EF-S01` delivered it with eight visible examples, written by its author: 24 attempts out of 24 were right, and its verification never corrected a draft. These results show that it works, not how well.

**This Story** measures the agent once, unchanged, on 24 hidden cases that another AI model prepared and that the agent's author has never seen.

**In scope.**
- The check of the frozen batch, then one run: 24 cases × 3 repetitions.
- The rates of section A7 of the public conventions, computed by code.
- A rule, fixed now, that says what each result leads to.

**Exit.** On hidden files with and without a defect, detection, false alarms and justified abstentions are measured over all repetitions. A rule that refuses everything fails on the valid cases.

**Out of scope.**
- Any change of the agent, its prompts, the model, the ceilings or the score.
- Methods A and B, the value of the loop against a single call, the second batch: `CVN-N018-EG-S01`.
- Resistance to instructions placed in a brief: `CVN-N018-EF-S05`.
- Market data, registry, admission, judge, trial.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] O1. Synthetic and hidden files only: no market data, no registry, no economic trial.
- [ ] O2. Cases, grid, sample size and repetitions frozen before the test; every repetition kept, failures included (§3.2, §3.4).
- [ ] O3. Hidden files and answers outside the repository and out of reach of the method (§3.3).
- [ ] O4. The score compares each `completed` attempt with the conditions of `batch.json` first: code of `CVN-N018-EF-S01`, unchanged.
- [ ] O5. The SHA-256 of the batch are checked before its first use; a suspected leak replaces the batch and erases no attempt (§3.2, §3.3).
- [ ] O6. The answer of a method is a text, read without rounding: code of `CVN-N018-EF-S01`, unchanged.
- [ ] O7. Every attempt recorded before launch and kept, with trace and cost; no positive conclusion if a needed trace or cost is irrecoverable; no telemetry export (§3.5).

## 2. Verified facts

**Confirmed (checked on 2026-12-30):**
1. The agent, the client and the score are merged: squash commit `372455d`, CI of `main` green with 247 code tests. Committee session `c1c82f75`, `PASSED`.
2. Batch 1 was frozen at 11:35 UTC, before the agent's branch was created: 24 cases, `answers.json`, `conventions.md` and `grid.md`, 27 files in all. The SHA-256 of `MANIFEST.sha256` is `424f7843376f1fdfed49667593ec600f6ba32d2be7fc120939656a41fb704d79`. The agent's `conventions.md` is the frozen one; a test compares its hash.
3. The public instructions asked for at least 7 cases of each class, sound, correctable and unusable, and for at least six pairs of near-identical cases ("twins"). What was asked is known, not what was delivered: the split is not known to the author of this plan, and the code checks it (§3.2).
4. A blind reader, a third provider's model, agreed with the key on 24 cases out of 24.
5. In the final run of `CVN-N018-EF-S01`, an attempt cost 0.057 USD on average and 0.073 at most, took 20 s at most, and none of the 24 failed.
6. Its highest possible cost under the ceilings is 0.88 USD. The key belongs to a dedicated workspace whose monthly limit at the provider is 40 USD. The limit of the whole organisation, which other uses share, left less than that when the owner last read it, and more than 20 USD.
7. The bench refuses a private folder that lies in a git tree. The commands print outcomes, counts and costs, never a brief or an answer.

**Assumed (not re-verified):**
- The hidden briefs have about the length of the visible ones, so the cost per attempt is similar.

**Could not verify:**
- That the key of the batch has the exact shape that the score expects: nobody who develops the agent may read it. **Owner Story**: this one. **Stop rule**: the command checks the shape before any call (§3.2); a refusal costs nothing, consumes nothing and brings the plan back.

## 3. Approach

### 3.1 Order of work

1. Code of §3.6 on the branch `feat/cvn-n018-ef-s02-hidden-files`, tested on the visible examples with a stub model.
2. First PR (`Refs #12`), with its committee `pr_review`. The owner merges it.
3. **The owner launches the run** from the merged commit, in their own terminal: one command, which checks the batch, then measures, then runs (§3.2).
4. The owner gives the assistant the lines that start with `event=`, and nothing else.
5. Second PR (`Closes #12`), documents only: aggregates, reading by the rule of §3.5, cost.

The code is reviewed before it touches the batch, because a batch serves once.

### 3.2 One frozen run

`make m0 ARGS="run --cases <batch folder> --root <private folder> --key <key file>"` does, in this order, and stops with a code at the first refusal:

| # | Step | Paid | Refusal |
|---|---|---|---|
| 1 | The SHA-256 of `MANIFEST.sha256` is the constant committed in the code; the folder holds exactly the files that it lists; each has its hash | No | `batch_changed` |
| 2 | Every case has an entry in the key and the reverse; for each entry, the answer that the key describes is valid and scores 1, and "always abstain" and "always propose" without an issue score as §3.4 says | No | `key_unusable` |
| 3 | There are 24 cases, and at least 7 of each class: sound, correctable, unusable. The class follows from the key by section A3. The refusal does not say which class is short | No | `batch_unbalanced` |
| 4 | No earlier hidden run exists under the private folder | No | `hidden_run_exists` |
| 5 | The spending recorded under the private folder, plus a measurement (0.20 USD) and one attempt (0.88 USD), fits in the budget of §3.7 | No | `budget_exceeded` |
| 6 | The measurement of `CVN-N018-EF-S01`: 18 real calls, on visible or generated texts only, with the same key and model. Each must succeed and stay within the reservation committed in the code | At most 0.20 USD | `measurement_failed`, `bound_broken` |
| 7 | With the real cost of the measurement counted, one attempt still fits in the budget | No | `budget_exceeded` |
| 8 | The batch is assigned, 72 attempts written before the first call, then run | §3.7 | |

A stop at steps 1 to 7 leaves the batch unused. After `measurement_failed`, the owner repairs the cause and launches the command again, **with the same private folder**: earlier runs and spending are looked for there only. `batch_changed`, `key_unusable`, `batch_unbalanced`, `bound_broken` and `budget_exceeded` bring this plan back. The number of twins is not checked; no rule of this plan depends on it. Nothing is paid before the batch and its key are known to be good. The separate command `measure` disappears.

Model `claude-opus-5-6`, effort `medium`, 4 calls, 60,000 input and 32,000 output tokens, 600 s: the ceilings of `CVN-N018-EF-S01`.

**One run, whatever happens.** An attempt that fails, or that an interruption or the budget leaves unstarted, scores 0 and stays in the denominator. Once step 8 has begun, nothing is relaunched or resumed.

**The score can be computed again.** `make m0 ARGS="score --cases … --batch …"` reads the records and calls no model. It does steps 1 to 3 again and refuses with `batch_changed` if the cases are not those of the records. `run` ends with the same function. If the score itself proves wrong after the run, a correction goes through a `pr_review`, and both results are published.

### 3.3 Custody

| Who | May see |
|---|---|
| The agent, in its container | One brief at a time, and its own files. No key, no other case, no network |
| The owner | Everything; they run the commands |
| The assistant that develops the agent | The `event=` lines only |
| The provider | The briefs and the answers of the agent; never the key of the batch. Its terms announce deletion [within 30 days](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data), with exceptions such as a flagged breach of its usage policy (page dated 2026-07-01, read on 2026-12-30). The content is synthetic |

- The batch stays where the owner keeps it since the freeze, in a folder denied to the assistant.
- The records hold the briefs and the answers of the agent. They go to a new folder named `m0-hidden`, outside any git tree, readable by the owner's account only. `.claude/settings.json` gains two rules that deny this name to the assistant, for reading and for shell commands. The assistant therefore cannot launch the command either.
- **[DEPARTURE D1]** As for the batch itself (accepted for `CVN-N018-EF-S01`), this is a rule of access on one machine, not a technical barrier. An unexpected error may also print a fragment of a case: this is why only the `event=` lines are passed on.
- These lines give, per attempt, the number of the case, the outcome, the time and the number of calls. The line that says whether an attempt is right is removed: results appear by class only, after the last attempt.
- The owner confirms the custody of the batch just before the launch, and again when they pass on the lines of the run.
- **A leak is suspected before the assignment** (step 8): the command is not launched, or is stopped. The batch is replaced; the new manifest and its hash come through a revised plan.
- **A leak is suspected after the assignment**, and may have happened before the last attempt ended, or its time is uncertain: the owner stops the run if it is still active. All 72 assignments, the individual records and the detail of the costs are kept, in private. The second PR publishes only the approved aggregates, the number of assignments, the total cost, a notice of the incident that identifies no case, and the sole official status `Unusable`. No brief, answer, individual assignment or trace is published. The run is never resumed or repeated. Another batch needs a new documented decision of the owner and a revised plan; the original records stay.
- **An incident is known to have happened only after the last attempt ended**: it is documented under the custody rules until the comparison of `CVN-N018-EG-S01` is closed. It does not invalidate the finished measurement.
- **After the run**, the records and the batch stay closed to the assistant until the comparison of `CVN-N018-EG-S01` is closed (§3.5).

### 3.4 What is measured

The rates are those of section A7 of the public conventions, frozen with the batch (`src/cvntradeag/agent/conventions.md`, SHA-256 `55dfa40cd3b5cb059bd1004356f6d5733caee4ad737bc681d177422e96152542`). The table below reproduces its rows. Its text says:

> The unit of analysis is the case. For each method, first compute the share over all assigned repetitions of a case, then the plain average of these shares over the cases concerned. Every case weighs the same. Nothing is rounded before the final display, in percent with one decimal.
>
> The denominator of each share is the number of attempts assigned to that case, whatever became of them. The last rate is always shown with the others: a method that fails often raises few false alarms.

| Rate | Cases | Attempts counted |
|---|---|---|
| Success | Each class separately | Score 1 |
| Detection | Correctable and unusable | Valid, and an issue matches, whatever the decision |
| False alarm | Sound | Valid, and an issue or `abstain` |
| Extra issue | Correctable and unusable | Valid, and an issue does not match |
| Justified abstention | Unusable | Score 1 |
| Unjustified abstention | Sound and correctable | Valid, and `abstain` |
| Invalid or failed | Each class separately | Invalid answer, error, timeout or lost trace |

**Also reported**, per class: the number of cases; how many are right 3 times, 1 or 2 times, never; attempts by outcome, where `not_started` is a line of its own although the last rate includes it; calls, time and cost, known and unknown.

**Effect of the loop, described only.** For each completed attempt, the first draft is scored as well. Two counts follow: wrong draft made right, right draft made wrong. They never enter a rate. They do not replace the comparison with method B, whose single call has other instructions and may use the whole output ceiling.

**Two rules that do not read**, computed on the key without any call:

| Rule | Sound | Correctable | Unusable |
|---|---|---|---|
| Always abstain, no issue | 0; false alarm 100% | 0 | 0: the defect is not named |
| Always propose the right fields, no issue | 100% | 0 | 0 |

The first line is the exit criterion: refusing everything fails on the valid cases. It must hold on this batch, or the run is refused (§3.2).

**Uncertainty.** The unit is the case, not the attempt: 24 cases, not 72 observations. With so few cases, even a perfect class proves little. An illustration: suppose that the n cases of a class are independent and that each has the same probability p of being right 3 times out of 3. All n are then right with probability pⁿ. The smallest p that leaves this at least 5% likely solves pⁿ = 0.05, so p = 0.05^(1/n):

| Cases in the class | 7 | 8 | 9 | 10 |
|---|---|---|---|---|
| 0.05^(1/n) | 65% | 69% | 72% | 74% |

This batch was built, not drawn at random, and its twins are not independent: the supposition does not hold here, and these figures are not confidence bounds for this batch. They only show how little a perfect class of this size could prove. The three repetitions show how stable the agent is on one case; they add no case. The results are valid for synthetic briefs of this kind only.

### 3.5 Reading of the result, fixed before the run

The rates are compared without rounding. The first line whose condition holds gives the only reading:

| Order | Reading | Condition | Meaning |
|---|---|---|---|
| 1 | **Unusable** | At least one attempt was never started, has no complete trace that conforms to `batch.json`, or has an unknown cost; or a leak that may affect the run is suspected (§3.3) | No conclusion on performance, positive or negative (A0013 invariant 8). The rates are published; attempts that failed, are missing or do not conform score 0, the others keep their score |
| 2 | **Too easy to separate** | Success at least 95% in each class, and false alarm at most 10% | The level expected is reached, but a ceiling effect is suspected: the instructions of the second batch ask for harder cases |
| 3 | **Sufficient** | Success at least 80% in each class, and false alarm at most 10% | The level expected on synthetic briefs is reached |
| 4 | **Insufficient** | Any other result | Published as such |

- **A failure alone does not make the result unusable.** With a complete trace and a known cost, for example a timeout between two calls, it scores 0 and the reading is given. A call that fails, by a network cut for example, has no known cost: the client cannot tell whether the provider billed it. The result is then unusable.
- The code computes this reading, except for a leak, which only the owner can declare. A suspected leak under §3.3 overrides any automatic reading, even one already computed: the only official status is then `Unusable`, even if the 72 traces are complete and every cost is known.
- **In every case, the agent goes unchanged to `CVN-N018-EG-S01`**, even after an insufficient or unusable result. The value of the loop against a script and a single call is measured before anyone improves it. Batch 1 opens only afterwards; it is then a development set and never measures again.
- The levels are decision thresholds on the observed rates, chosen before the run. They are not a statistical test: with 7 to 10 cases per class, one more wrong case can change the reading.
- With the usual 8 cases in a class, 80% means at most 4 wrong attempts out of 24, and 10% of false alarms at most 2.
- No reading says that the agent adds value, or that K5 holds.

### 3.6 File list

| File | Content |
|---|---|
| `src/cvntradeag/m0.py` | `run` takes the folder of cases and does §3.2; `score`; rates and counts. The development run, the option `--final` and the command `measure` are removed: `run` does the measurement itself |
| `src/cvntradeag/bench.py` | `run_batch` asks its caller, before each attempt, whether the attempt may start; if not, it stops the batch as it does today when a reservation is exceeded |
| `src/cvntradeag/answers.py` | The answer that a key describes, moved from the test helpers because §3.2 needs it; detection and extra issue |
| `tests/test_m0.py`, `tests/test_answers.py`, `tests/test_bench.py`, `tests/conftest.py` | §7 |
| `.claude/settings.json` | Two deny rules for the name `m0-hidden` (§3.3) |
| `CLAUDE.md`, `observability/README.md`, `COMMITTEE_CONTEXT.md` | Commands, events, state |
| `documentation/stories/`, this dossier, `CLAUDE_CODE_SESSIONS.md` | Records; obligations of the next Story |

`m0.py` has about 350 lines, for a review threshold of 400. If the rates take it above, they go to a module of their own.

**Unchanged**: `src/cvntradeag/agent/`, `attempts.py`, `client.py`, the examples. A test already ties the conventions to their hash; the PR shows that the git tree of the agent is that of commit `372455d`.

### 3.7 Budget

| | USD |
|---|---|
| Measurement, at most | 0.20 |
| Hidden run, expected: 72 × 0.057 | 4.1 |
| Hidden run, if every attempt costs the highest seen: 72 × 0.073 | 5.3 |
| **Budget of the Story, in the code, measurement included** | **20** |
| For information, theoretical maximum of the run: 72 × 0.88 | 63.36 |

- **Before each attempt**, the program adds what the records say was spent, an unknown cost counting for its maximum, and the highest cost of an attempt, 0.88 USD. Above 20 USD, the attempt does not start: the batch stops with `budget_exhausted`, every record is kept, the attempts left score 0, and the result is unusable (§3.5).
- The budget is therefore held by our own code, not by the provider's limits. It allows about 0.26 USD per attempt on average, more than three times the highest cost seen. The theoretical maximum is not reserved: stopping early is an accepted, unlikely outcome.
- **Just before the launch, the owner reads in the console what the workspace and the organisation may still spend.** If either is below 20 USD, the run waits. The program cannot read these amounts with its key. No limit at the provider changes.
- The run needs about 15 minutes; the limit is 600 s per attempt.
- The budget is counted in the new private folder. The spending of `CVN-N018-EF-S01` (1.89 USD) belongs to its own budget.

## 4. ADR check

- **New or changed ADRs**: none.
- **ADRs that apply**: A0002 (1: scores computed by code; 2: the agent reads its brief only); A0007 (every refusal has a code); A0008 (no case, answer or key in a log); A0009 (no hidden case, answer or record in the repository; aggregates approved by the owner on the PR); A0012 (4); A0013 (8).

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | A bad key, no network or an exhausted limit burns the whole batch in a minute | The measurement just before the run makes 18 real calls with the same key and model; the owner has read what may still be spent (§3.7) |
| R2 | The machine sleeps or loses the network during the run | The owner keeps it awake and connected. The attempts concerned score 0; those whose call failed have no known cost, which makes the result unusable (§3.5, line 1) |
| R3 | The assistant sees a case through a record, an error or a message | §3.3; the author of the agent changes nothing between the freeze of the code and the end of the run |
| R4 | The shape of the key is not the expected one | Checked before any call; the code that says so names no case |
| R5 | A perfect score is read as a proof | §3.4 shows how little it proves; §3.5 calls it "too easy to separate" |
| R6 | The thresholds are discussed after the result | They are in this plan, reviewed before the run |
| R7 | The model changes behind its name since the visible run | The returned name is checked at each call; the measurement checks the token bound again |
| R8 | Attempts cost far more than the visible ones and the budget stops the run | More than three times the highest cost seen is allowed on average; a stop is recorded and makes the result unusable |
| R9 | The batch delivered does not have the three classes that were asked for | Checked before any call (§3.2, step 3) |
| R10 | A leak is suspected once the batch is assigned | Private records kept, approved aggregates only, sole official status `Unusable`, no conclusion on performance, no resumption (§3.3) |

**Rollback.** Revert the code. A run cannot be undone: its records are kept and the batch has served.

## 7. Test plan

No test calls a model, reads the hidden batch or needs a real key. A synthetic batch of 24 cases is built from the visible examples, copied under other names, with its own manifest.

1. **Frozen batch**: accepted when intact; refused, before any container, if one brief, the key or the manifest changes, or if a file is missing or added.
2. **Key**: refused if an entry is missing, added or misshapen (wrong type, absent field, `required` outside `allowed`), or if refusing everything would score; the log then holds the code only. **Composition**: a valid key with 23 or 25 cases, with 6 cases in one class, or without one class, is refused; 7 in the smallest class is accepted.
3. **Order**: a refusal at steps 1 to 5 calls no model and leaves the private folder as it was; a failed measurement or a broken bound assigns no batch and leaves a later launch possible; a second hidden run is refused; `score` refuses cases that are not those of the records.
4. **Budget**: an attempt that fits exactly starts, one that passes by the smallest amount does not; an unknown cost counts for its maximum; the measurements count; when past measurements leave less than a measurement and an attempt, or the real cost of the measurement leaves less than an attempt, no batch is assigned; after a stop, the records are intact and the attempts left are `not_started`, in the denominator.
5. **Rates**: a hand-computed table of attempts, compared with the text of A7 in the first PR, covers each of its rows, with classes of unequal size, a case that is right once out of three, invalid answers and each kind of failure. A case with failures keeps its denominator of 3.
6. **Two rules that do not read**: their rates on the visible examples are those of §3.4.
7. **Loop counts**: draft wrong then right, right then wrong, both right; an attempt that failed after a right draft counts nowhere.
8. **Reading**: each of the four, at each threshold and just beside it, on rates that are not rounded; a perfect result gives `Too easy to separate` only. With rates otherwise sufficient: an error with a complete trace and a known cost leaves the reading; an unknown cost, a lost or non-conforming trace, or an attempt never started gives `Unusable`.
9. **Output**: a run of the real agent in its container, with a stub model, prints no text of a brief, of an answer or of the key.
10. **One-shot proofs**: the git tree of the agent in the first PR; in the second, the aggregates, the commit of the run and the cost seen in the provider's console.

## 8. Success criteria

- The run was launched once, on the frozen batch, from the merged commit.
- The rates of §3.4 are published for the 72 attempts, with the one official status of §3.5, whatever it is. If a leak is declared, even after the result is computed, the second PR gives `Unusable` only.
- Refusing everything scores 0 on the sound and correctable cases.
- O1 to O7 each have a named test or proof. `guardrails`, `repo-hygiene` and `qa` pass.

**A bad result of the agent is a success of this Story.**

**Sensitive paths**: yes, for the first PR: committee `pr_review` and evidence block (G5). The second PR changes documents only.

## 9. Decisions of the owner (2026-12-30)

| # | Subject | Decision |
|---|---|---|
| Q1 | Budget | Revision 1 changed: 72 attempts kept, 20 USD in the code, checked before each attempt, subject to what may still be spent at the launch; the provider's limits stay as they are |
| Q2 | Thresholds of §3.5: 80% of success in each class, 10% of false alarms at most, 95% for "too easy" | Accepted, as operational thresholds and not as a statistical proof |
| Q3 | The owner launches the command once, from the merged commit, and passes on only the `event=` lines | Accepted |
| Q4 | D1 for the records, as for the batch | Accepted for M0, with its residual risk |
| Q5 | The batch is checked before the paid measurement | Asked by the owner (§3.2) |
| Q6 | The agent stays unchanged until `CVN-N018-EG-S01`, even after a bad result | Asked by the owner (§3.5) |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | The records of the hidden run are protected from the assistant by a rule of access, not by a technical barrier | §3.3 |

## 11. Question for the committee

Differential review, limited to the changes listed in §13:

1. B3: after a leak, does everything that holds a brief, an answer or a trace stay private (§3.3)?
2. B4: is `Unusable` the only official status after such a leak, in §3.3, §3.5, R10, §8 and §12?

## 12. Session `00b976f2`: findings and treatment

`REJECTED` on revision 2 (`584035f`, `meeting#297`, 2026-12-30T15:50:23Z). The budget, the 72 attempts, the thresholds, the order of work and the freeze of the agent were accepted and do not change.

| Finding | Treatment |
|---|---|
| B1. Composition not checked before the batch is consumed | Step 3 of §3.2: 24 cases, at least 7 of each class; test 2 |
| B2. Assignment possible although no attempt can start | Steps 5 and 7 of §3.2: a measurement and an attempt must fit before any payment, and an attempt again before the assignment; test 4 |
| B3. Leak after the assignment | §3.3: two periods, one rule for each; after the assignment, private records kept, approved aggregates only, sole official status `Unusable`, no resumption (wording of revision 4); R10 |
| B4. Readings that overlap, contradiction with R2 | §3.5: four exclusive readings in a fixed order, on rates that are not rounded; a failure with a known cost keeps the reading, a call that failed does not; R2 says the same; test 8 |
| B5. Facts without a dated reference | §3.3: the provider's page, its date and the date of reading. §3.4: the figures are derived from pⁿ = 0.05 under stated suppositions, and no coverage is claimed for this batch |
| Recommendations: same private folder; class of `not_started`; A7 compared and `score` on the right batch | §3.2; §3.4; §3.2, tests 3 and 5 |

## 13. Session `1112dff6`: findings and treatment

`REJECTED` on revision 3 (`2dc3111`, `meeting#298`, 2026-12-30T15:57:25Z). B1, B2 and B5 are closed. The protocol, the budget, the thresholds and the files do not change.

| Finding | Treatment |
|---|---|
| B3. After a leak, the plan asked to publish the records, which hold briefs and answers | §3.3: they stay private; the second PR publishes approved aggregates, the number of assignments, the total cost and a notice |
| B4. After a leak, "no reading" in §3.3 and `Unusable` in §3.5 | `Unusable` is the only official status and overrides an automatic reading: §3.3, §3.5, R10, §8, §12 |
| Recommendation: an incident known to be later than the last attempt | §3.3: it does not invalidate the measurement; if the time is uncertain, the rule of a leak during the run applies |

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
