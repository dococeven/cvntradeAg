# Plan — `CVN-N018-EF-S02` — The agent tested on hidden files

**Story**: `CVN-N018-EF-S02` (Epic F — Research agents, Story F2) · **wp**: `wp#310` · **Issue**: #12 · **Date**: 2026-12-30 · **Revision**: 1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Examples use `example.invalid`. Every departure is marked **[DEPARTURE Dn]** and listed in §10.
>
> **History.** Revision 1: first version.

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
3. The public instructions asked for at least 7 cases of each class, sound, correctable and unusable, and for at least six pairs of near-identical cases ("twins"). The split is not known to the author of this plan.
4. A blind reader, a third provider's model, agreed with the key on 24 cases out of 24.
5. In the final run of `CVN-N018-EF-S01`, an attempt cost 0.057 USD on average and 0.073 at most, took 20 s at most, and none of the 24 failed.
6. Its highest possible cost under the ceilings is 0.88 USD. The key belongs to a dedicated workspace whose monthly limit at the provider is 40 USD.
7. The bench refuses a private folder that lies in a git tree. The commands print outcomes, counts and costs, never a brief or an answer.

**Assumed (not re-verified):**
- The hidden briefs have about the length of the visible ones, so the cost per attempt is similar.

**Could not verify:**
- That the key of the batch has the exact shape that the score expects: nobody who develops the agent may read it. **Owner Story**: this one. **Stop rule**: the command checks the shape before any call (§3.2); a refusal costs nothing, consumes nothing and brings the plan back.

## 3. Approach

### 3.1 Order of work

1. Code of §3.6 on the branch `feat/cvn-n018-ef-s02-hidden-files`, tested on the visible examples with a stub model.
2. First PR (`Refs #12`), with its committee `pr_review`. The owner merges it.
3. **The owner launches the run** from the merged commit, in their own terminal: a measurement, then the hidden run.
4. The owner gives the assistant the lines that start with `event=`, and nothing else.
5. Second PR (`Closes #12`), documents only: aggregates, reading by the rule of §3.5, cost.

The code is reviewed before it touches the batch, because a batch serves once.

### 3.2 One frozen run

`make m0 ARGS="run --cases <batch folder> --root <private folder> --key <key file>"` does, in this order, and stops with a code at the first refusal:

| Step | Refusal |
|---|---|
| The SHA-256 of `MANIFEST.sha256` is the constant committed in the code; the folder holds exactly the files that it lists; each has its hash | `batch_changed` |
| Every case has an entry in the key and the reverse; for each entry, the answer that the key describes is valid and scores 1, and "always abstain" and "always propose" without an issue score as §3.4 says | `key_unusable` |
| No earlier hidden run exists under the private folder | `hidden_run_exists` |
| A measurement that kept the bound exists under it: it proves on the same day that key, network, model name and token bound still hold | `not_measured` |
| The budget of §3.7 holds | `budget_exceeded` |

Only then is the batch assigned: 72 attempts, written before the first call. Model `claude-opus-5-6`, effort `medium`, 4 calls, 60,000 input and 32,000 output tokens, 600 s: the ceilings of `CVN-N018-EF-S01`.

**One run, whatever happens.** An attempt that fails, or that an interruption leaves unstarted, scores 0 and stays in the denominator. Nothing is relaunched or resumed. The first refusals above leave the batch unused.

**The score can be computed again.** `make m0 ARGS="score --cases … --batch …"` reads the records and calls no model. `run` ends with the same function. If the score itself proves wrong after the run, a correction goes through a `pr_review`, and both results are published.

### 3.3 Custody

| Who | May see |
|---|---|
| The agent, in its container | One brief at a time, and its own files. No key, no other case, no network |
| The owner | Everything; they run the commands |
| The assistant that develops the agent | The `event=` lines only |
| The provider | The briefs and the answers of the agent, kept 30 days; never the key of the batch |

- The batch stays where the owner keeps it since the freeze, in a folder denied to the assistant.
- The records hold the briefs and the answers of the agent. They go to a new folder named `m0-hidden`, outside any git tree, readable by the owner's account only. `.claude/settings.json` gains two rules that deny this name to the assistant, for reading and for shell commands. The assistant therefore cannot launch the command either.
- **[DEPARTURE D1]** As for the batch itself (accepted for `CVN-N018-EF-S01`), this is a rule of access on one machine, not a technical barrier. An unexpected error may also print a fragment of a case: this is why only the `event=` lines are passed on.
- These lines give, per attempt, the number of the case, the outcome, the time and the number of calls. The line that says whether an attempt is right is removed: results appear by class only, after the last attempt.
- The owner confirms the custody of the batch just before the run. If a leak is suspected before the end of the run, the batch is replaced and the attempts made are kept.
- **After the run**, the records and the batch stay closed to the assistant until the owner decides on the reading of §3.5.

### 3.4 What is measured

The rates are those of section A7, frozen with the batch: for each case, the share over its 3 repetitions; then the plain average over the cases of the class. The denominator is always the number of attempts assigned.

| Rate | Cases | Attempts counted |
|---|---|---|
| Success | Each class separately | Score 1 |
| Detection | Correctable and unusable | Valid, and an issue matches, whatever the decision |
| False alarm | Sound | Valid, and an issue or `abstain` |
| Extra issue | Correctable and unusable | Valid, and an issue does not match |
| Justified abstention | Unusable | Score 1 |
| Unjustified abstention | Sound and correctable | Valid, and `abstain` |
| Invalid or failed | Each class separately | Invalid answer, error, timeout or lost trace |

**Also reported**, per class: the number of cases; how many are right 3 times, 1 or 2 times, never; attempts by outcome; calls, time and cost, known and unknown.

**Effect of the loop, described only.** For each completed attempt, the first draft is scored as well. Two counts follow: wrong draft made right, right draft made wrong. They never enter a rate. They do not replace the comparison with method B, whose single call has other instructions and may use the whole output ceiling.

**Two rules that do not read**, computed on the key without any call:

| Rule | Sound | Correctable | Unusable |
|---|---|---|---|
| Always abstain, no issue | 0; false alarm 100% | 0 | 0: the defect is not named |
| Always propose the right fields, no issue | 100% | 0 | 0 |

The first line is the exit criterion: refusing everything fails on the valid cases. It must hold on this batch, or the run is refused (§3.2).

**Uncertainty.** The unit is the case, not the attempt: 24 cases, not 72 observations. With so few cases, even a perfect class proves little. If all cases of a class are right 3 times out of 3, the lower bound at 95% (one-sided, exact) of the share of such cases is:

| Cases in the class | 7 | 8 | 9 | 10 |
|---|---|---|---|---|
| Lower bound | 65% | 69% | 72% | 74% |

Twins make the cases less independent than this supposes, so the bounds are indicative. The three repetitions show how stable the agent is on one case; they add no case. The results are valid for synthetic briefs of this kind only.

### 3.5 Reading of the result, fixed before the run

**Is the measurement usable?** If at least one attempt has no complete trace or has an unknown cost, no positive conclusion is drawn (A0013 invariant 8). The rates are published with these attempts at 0, and the owner decides on the next step with a revised plan.

**Then, one of three readings:**

| Reading | Condition | Consequence |
|---|---|---|
| **Sufficient** | Success at least 80% in each class **and** false alarm at most 10% | The agent goes unchanged to `CVN-N018-EG-S01` |
| **Too easy to separate** | Sufficient, **and** every class at 95% or more | Same, and the instructions of the second batch ask for harder cases: this one could not separate two good methods |
| **Insufficient** | Any other result | The owner chooses: open batch 1 to improve the agent before the second batch, or compare it as it is. Batch 1 is then a visible development set and never measures again |

- The levels are decision thresholds on the observed rates, chosen before the run. They are not a statistical test: with 7 to 10 cases per class, one more wrong case can change the reading.
- With the usual 8 cases in a class, 80% means at most 4 wrong attempts out of 24, and 10% of false alarms at most 2.
- No reading says that the agent adds value, or that K5 holds.

### 3.6 File list

| File | Content |
|---|---|
| `src/cvntradeag/m0.py` | `run` takes the folder of cases and does §3.2; `score`; rates and counts. The development run and the option `--final`, whose use ended with `CVN-N018-EF-S01`, are removed |
| `src/cvntradeag/answers.py` | The answer that a key describes, moved from the test helpers because §3.2 needs it; detection and extra issue |
| `tests/test_m0.py`, `tests/test_answers.py`, `tests/conftest.py` | §7 |
| `.claude/settings.json` | Two deny rules for the name `m0-hidden` (§3.3) |
| `CLAUDE.md`, `observability/README.md`, `COMMITTEE_CONTEXT.md` | Commands, events, state |
| `documentation/stories/`, this dossier, `CLAUDE_CODE_SESSIONS.md` | Records; obligations of the next Story |

`m0.py` has about 350 lines, for a review threshold of 400. If the rates take it above, they go to a module of their own.

**Unchanged**: `src/cvntradeag/agent/`, `bench.py`, `attempts.py`, `client.py`, the examples. A test already ties the conventions to their hash; the PR shows that the git tree of the agent is that of commit `372455d`.

### 3.7 Budget

| | USD |
|---|---|
| Measurement, at most | 0.20 |
| Hidden run, expected: 72 × 0.057 | 4.1 |
| Hidden run, if every attempt costs the highest seen: 72 × 0.073 | 5.3 |
| Hidden run, theoretical maximum: 72 × 0.88 | 63.36 |
| **Budget of the Story, in the code** | **64** |

- The command reserves the theoretical maximum before the launch, as in `CVN-N018-EF-S01`. The first Story's 40 USD would refuse three repetitions.
- **The real barrier is the limit of 40 USD per month at the provider**, which does not change. If it were reached, the calls left would fail and score 0.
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
| R1 | A bad key, no network or an exhausted limit burns the whole batch in a minute | The measurement just before the run makes 18 real calls with the same key and model |
| R2 | The machine sleeps or loses the network during the run | The owner keeps it awake and connected; the attempts concerned score 0 and §3.5 forbids a positive conclusion |
| R3 | The assistant sees a case through a record, an error or a message | §3.3; the author of the agent changes nothing between the freeze of the code and the end of the run |
| R4 | The shape of the key is not the expected one | Checked before any call; the code that says so names no case |
| R5 | A perfect score is read as a proof | §3.4 gives the bounds; §3.5 calls it "too easy to separate" |
| R6 | The thresholds are discussed after the result | They are in this plan, reviewed before the run |
| R7 | The model changes behind its name since the visible run | The returned name is checked at each call; the measurement checks the token bound again |

**Rollback.** Revert the code. A run cannot be undone: its records are kept and the batch has served.

## 7. Test plan

No test calls a model, reads the hidden batch or needs a real key. A synthetic batch is built from the visible examples, with its own manifest.

1. **Frozen batch**: accepted when intact; refused, before any container, if one brief, the key or the manifest changes, or if a file is missing or added.
2. **Key**: refused if an entry is missing, added or misshapen (wrong type, absent field, `required` outside `allowed`), or if refusing everything would score; the log then holds the code only.
3. **Order**: a refusal at any step leaves the private folder as it was; a second hidden run is refused; a run without a measurement is refused; the budget is exact at its limit.
4. **Rates**: a hand-computed table of attempts covers each row of A7, with classes of unequal size, a case that is right once out of three, invalid answers and each kind of failure. A case with failures keeps its denominator of 3.
5. **Two rules that do not read**: their rates on the visible examples are those of §3.4.
6. **Loop counts**: draft wrong then right, right then wrong, both right; an attempt that failed after a right draft counts nowhere.
7. **Reading**: `Sufficient`, `Too easy to separate` and `Insufficient`, at each threshold and just beside it; an unknown cost or a lost trace gives none of the three.
8. **Output**: a run of the real agent in its container, with a stub model, prints no text of a brief, of an answer or of the key.
9. **One-shot proofs**: the git tree of the agent in the first PR; in the second, the aggregates, the commit of the run and the cost seen in the provider's console.

## 8. Success criteria

- The run was launched once, on the frozen batch, from the merged commit.
- The rates of §3.4 are published for the 72 attempts, with the reading of §3.5, whatever it is.
- Refusing everything scores 0 on the sound and correctable cases.
- O1 to O7 each have a named test or proof. `guardrails`, `repo-hygiene` and `qa` pass.

**A bad result of the agent is a success of this Story.**

**Sensitive paths**: yes, for the first PR: committee `pr_review` and evidence block (G5). The second PR changes documents only.

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Accept 3 repetitions, about 4 USD expected, with a theoretical reservation of 64 USD in the code and the provider's limit kept at 40 USD per month? | Yes |
| Q2 | Accept the thresholds of §3.5: 80% of success in each class, 10% of false alarms at most, and 95% for "too easy"? | Yes; the owner may choose others, before the review only |
| Q3 | Launch the commands yourself and pass on only the `event=` lines? | Yes |
| Q4 | Accept D1 for the records, as for the batch? | Yes |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | The records of the hidden run are protected from the assistant by a rule of access, not by a technical barrier | §3.3 |

## 11. Question for the committee

1. Do the checks of §3.2 protect a batch that can serve only once?
2. Is the custody of §3.3 sufficient for M0, with its limit stated?
3. Are the measures and the uncertainty of §3.4 faithful to A7, and is the effect of the loop kept apart?
4. Are the reading rule and its thresholds (§3.5) clear enough to leave no choice after the result?
5. Is the order "review and merge the code, run, then publish" (§3.1) right?
6. Is the budget acceptable, with a reservation above the provider's limit (§3.7)?

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
