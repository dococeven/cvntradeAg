# Plan — `CVN-N018-ED-S02` — Every decision traced and replayed

**Story**: `CVN-N018-ED-S02` (Epic D — Judge and registry, Story D2) · **wp**: `wp#317` · **Issue**: #27 · **Date**: 2026-12-31 · **Revision**: 1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every figure of an effect is invented.
>
> **History.** Revision 1: first version.

## 1. Goal and scope

**Context** (for a reader without the repository): cvntradeAg is a laboratory where agents propose trading hypotheses and a deterministic judge, written in code, decides. Milestone M1 builds the judge on dummy data. Three parts exist: the admission filter, the verdict rule, and the registry, a private file to which lines are only added. The registry holds the charter, every hypothesis as it was asked, the answer of the filter, the evidence (one or two intervals) and the verdict. **Nothing computes the intervals yet**: the caller supplies them. The simulation and the statistics come with M2.

**This Story** proves that a recorded decision can be found again from its record: same hypothesis, new measure, same verdict.

**In scope.**
- A replay of the research decisions of a campaign, from its registry alone, with the measure given as a function.
- The tolerance on the measures. The verdict has none.
- The refusal of a registry written by another version of the judge, before any of its lines is judged.

**Exit** (Epic D). On a synthetic case, replaying the frozen agent output reproduces the verdict exactly and the metrics within tolerances.

What the words of the exit mean here:

| Word | Meaning in this Story |
|---|---|
| Frozen agent output | The hypothesis as recorded at admission: family, statement, hash of the strategy code, parameters, expected effect, justification. No model is asked again |
| Metrics | The bounds of the intervals, the only measures that the judge receives |
| Verdict | The one of the `judged` line, and `INFEASIBLE` for a refused request |

**Out of scope.**
- The real measure: positions (`CVN-N018-EE-S01`), profit and costs (`CVN-N018-EE-S04`), intervals (`CVN-N018-EC-S04`).
- An independent recomputation by a second route (`CVN-N018-EE-S05`). A replay runs the same code twice: it shows that a decision is reproducible, not that it is right.
- A new measure of a confirmation: its data stays sealed after use (Need, K3).
- The command that shows the dry run, replay included (`CVN-N018-EA-S04`).

**Carried obligation** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] Compare the version of the judge recorded in each line with the one that replays, before the lines are checked: the registry checks each recorded answer of the filter and each verdict with the current rules.

## 2. Verified facts

**Confirmed on 2026-12-31**, by reading the code of `main` (`11ed903`) and running a prototype on it, with the pinned Python 3.14.11.
1. Every operation of the registry first reads all the lines again. For each one it computes the claim, the answer of the filter, the outcome and the verdict again, and compares them with the record. So the decisions are already recomputed from the **recorded** evidence; the evidence itself never is.
2. Each line, in both files, holds the version of the judge: the SHA-256 of its seven modules. Nothing compares it today.
3. Observed: a registry written by one judge and read by another whose filter has changed stops with `journal_corrupt`. The message accuses the file, which is intact.
4. Observed: when the other judge has the same rules, it adds its lines. One campaign then holds the lines of two judges.
5. The hash chain of a file is checked before the content of its lines. A changed version in a line is therefore `journal_corrupt`, not another judge.
6. The result of a `Decimal` subtraction depends on the decimal context of the caller. Observed on 4.3 million comparisons of two numbers with a tolerance, under varied contexts: the plain form `abs(a - b) <= t` is wrong 388,095 times, against exact fractions; the form of §3.4 is never wrong.
7. The charter (schema 1) has no field for a tolerance, and the dummy charter is frozen by its hash.

**Assumed (not re-verified):** none.

**Could not verify**: that a real measure gives the same bounds within the tolerance on another machine or another version of a numerical library. No such measure exists. Owner: `CVN-N018-EC-S04`. **Stop rule**: no real campaign before.

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ed-s02-replay`

1. This plan; committee; stop until `PASSED`.
2. The version of the judge; the evidence kept with its trial; the replay.
3. `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, the carried obligations; then the PR.

### 3.2 File list

| File | Content |
|---|---|
| `src/cvntradeag/replay.py` | New: the replay and its tolerance (§3.4) |
| `src/cvntradeag/registry.py` | The version is compared first (§3.3). A trial keeps its hypothesis, instead of the claim alone, and its evidence |
| `src/cvntradeag/journal.py` | `replay` joins the modules that make the version of the judge: the tolerance is one of its rules |
| `tests/test_replay.py`, `tests/test_registry_integrity.py`, `tests/controls/test_reception.py`, `tests/test_imports.py` | §7 |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, `CLAUDE_CODE_SESSIONS.md`, Story records | What exists; the obligations of §3.6 |

`registry.py` has 397 lines, close to the size (400) at which a module is reviewed. The replay reads the registry and never writes in it: hence its own module.

### 3.3 One judge per campaign

After the hash chain and before any other check, every operation compares the version in **every line of both files** with its own. A difference stops it with `judge_changed`.

The obligation asks this of the replay only. It is placed in the common entry of all operations because the fault is the same everywhere (facts 3 and 4), and one place is smaller than a separate path for the replay. Consequences:

- A campaign that has started is finished, failed, closed and replayed by the judge that opened it. This agrees with A0002: a protocol changes only while the registry is empty (invariant 9), and the entries keep the version that rendered them (Rollback).
- An old campaign is replayed from the commit that holds its judge. Its lines give the hash of the modules, not the commit: it is found by computing that hash along the history of `main`. No tool is built for it (§3.6).
- Any change of the seven modules, a comment included, makes another judge. This is strict, and simple to verify.
- No campaign exists: nothing becomes unreadable.

This does not replace `CVN-N018-ED-S05`, which refuses a judge that the owner has not approved.

### 3.4 The replay

`replay(campaign, measure)`, where `measure` is a function from a hypothesis to its evidence. Here the tests give a dummy one; the engine of M2 will be the real one.

1. **Under the lock of the registry**: all the checks of an ordinary operation (chain, version, then every line: claims, answers of the filter, outcomes, verdicts, confirmations). Then it takes a copy of the trials that have a result, and frees the lock. A long measure does not block the campaign.
2. **For each of these trials**, in order: `measure` receives the recorded hypothesis and nothing else. It receives neither the recorded evidence nor the verdict: it cannot copy them.
3. The verdict rule gives a verdict from the reasons **recorded** at admission and the **new** evidence. It must be the recorded one, exactly.
4. Each new bound is compared with the recorded one, before any rounding.

| Situation | Result |
|---|---|
| Another version of the judge | `judge_changed`; `measure` is not called |
| `measure` raises | `measure_failed`; the original error is hidden, since it may quote data |
| `measure` returns something that is not valid evidence for this charter | The error of the verdict rule, which names the field and never its value |
| The verdict differs, even if every bound is within the tolerance | `verdict_not_reproduced` |
| The verdict is the same, and a bound is beyond the tolerance | `metric_not_reproduced` |
| Everything agrees | The trials that were measured again are returned |

The first failure stops the replay. It writes nothing: no line, no log. Its errors say neither the trial nor a value.

**The verdict has no tolerance.** A bound close to a threshold can move by less than the tolerance and change the verdict. That is a failure: a decision that depends on the last decimals is not reproducible.

**What is replayed, and how far:**

| Decision | Replay |
|---|---|
| Refusal (`INFEASIBLE`) | Whole: the filter answers again from the recorded inputs, in step 1 |
| Verdict of a research trial | Whole: measured again, then judged again |
| Confirmation | Judged again from the recorded evidence. Never measured again |
| Failed trial | It has no result: nothing is measured. Its debit is checked |

The value returned holds only what was measured again. An empty one means that nothing was, and the caller must not present it as a success (§3.6).

**The tolerance**: 0.000001 percentage point, bound included, on each bound (Q1). It is a constant of `replay.py`, so its value is part of the version of the judge, recorded in every line before the first trial. It is not in the charter: that would need a new schema and a new dummy charter, for a value that belongs to the computation and not to a campaign.

**The comparison is exact** in any decimal context: the smaller number is subtracted from the larger one in a fixed context that rounds away from zero. A difference above the tolerance can never be rounded down to it, and one within it can never be rounded above, since the tolerance itself is written exactly.

### 3.5 What this does not prove

- **That the decision is right.** A wrong measure is replayed wrongly, twice (`CVN-N018-EE-S05`).
- **That the measure used the same data, code or seed.** The `judged` line holds the bounds, not the hashes of what produced them, because nothing produces them yet. On dummy data the measure is a function of the parameters alone (§3.6).
- **That `measure` is honest.** It could read the registry by itself. The judge's modules are reviewed; the strategy code will have no access to files (A0002 invariant 3).
- **That the environment is the same.** The version covers the modules of the judge, not Python nor a library. No library takes part today.

### 3.6 Obligations added for later Stories

| Story | Obligation |
|---|---|
| `CVN-N018-EC-S04` | The `judged` and `confirmed` lines also hold what produced the evidence: hashes of the data, of the positions and of the environment, and the seed. The replay refuses to measure from anything else. Review the tolerance on the real measure, on two machines |
| `CVN-N018-EE-S01` | The recorded hash of the strategy code designates code that is still available: a replay finds it, or stops |
| `CVN-N018-EA-S04` | The dry run says how many trials were measured again, and fails if there is none. The replay runs in another process than the campaign |
| `CVN-N018-ED-S05` | The approval of a judge records its commit beside its version, so that an old campaign can be replayed |

## 4. ADR check

- **New or changed ADRs**: none.
- **ADRs that apply**: A0002 (invariants 1, 4, 8 and 9: verdict in code, one writer, nothing released before the checks, one protocol per campaign), A0004 (closed set of verdicts; no second look at a confirmation), A0007 (no silent difference), A0008 (no value in an error or a log), A0009 (dummy figures only).

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | A replay that compares the record with itself | `measure` receives the hypothesis only; a test gives a measure that differs, and the replay fails |
| R2 | An empty replay taken for a success | The trials measured again are returned; the dry run must count them (§3.6) |
| R3 | The replay used as a second look at sealed data | Confirmations are never measured again; tested by listing every hypothesis that `measure` received |
| R4 | A correction of the judge during a campaign blocks it | Wanted. The judge that opened it can still finish it |
| R5 | The change of `registry.py` weakens an accepted rule | Its tests stay as they are, apart from those that build a claim by hand; its broken rules, spoiled fields and round trips are run again |

**Rollback.** Revert the PR: no campaign exists.

## 7. Test plan

1. **Exit**: a campaign with a refusal, the four outcomes of a request, and trials ending in `KILL`, `INCONCLUSIVE` and `PROMOTE`, whose evidence comes from a dummy measure computed from the parameters. Replayed in **another process**: same verdicts, and the three trials returned. Same after an authorised opening, a confirmation and the closing.
2. **The eleven reference verdicts**, each through a request, a result and a replay.
3. **Tolerance**: for each bound, upwards and downwards: a difference equal to the tolerance passes, one just above fails. Same under a decimal context of low precision and with very large or very small exponents.
4. **Verdict**: a bound that crosses a threshold by less than the tolerance: `verdict_not_reproduced`.
5. **Version**: a line of another judge in the registry, then in the access log: every operation and the replay stop with `judge_changed`, also when the rules of the other judge differ; `measure` is not called; nothing is written. A version changed by hand in a line: `journal_corrupt`.
6. **Measure**: it raises, returns another type, gives or omits the absolute interval against the charter: the errors of §3.4.
7. **What `measure` receives**: the recorded hypotheses of the judged trials, each once; never a refused, failed or only confirmed one.
8. **Lock**: while a measure runs, another process can add a line.
9. **Sentinel** (A0008 invariant 5): marked values in the hypothesis, in the measure and in its error; none appears in an error, a log or the standard output.
10. **Boundary**: the methods and the agent do not import the replay.
11. **One-shot, recorded in the PR**: each rule broken in turn in a copy; a test must fail. The comparison against exact fractions (fact 6), on the final code.

No test reads real market data or sealed data, calls the network or needs a real key.

## 8. Success criteria

- The exit of §1 is met, and the carried obligation is ticked with its test.
- The eleven reference verdicts and the dummy charter are unchanged.
- `make lint typecheck test`, the script tests and `pre-commit` pass.

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and its evidence block (G5).

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Which difference is accepted between a recorded measure and the replayed one? | **0.000001 percentage point**, never on the verdict. It is far below any effect of interest (the dummy charter asks for 2 points) and leaves room for the last digits of a computation. Reviewed on the real measure |

## 10. Departures

None. §3.3 applies the carried obligation to every operation, not only to the replay: it is wider than asked, not different.

## 11. Question for the committee

1. Does the replay of §3.4 meet the exit of the Story on dummy data, given that the measure itself is a dummy?
2. Is it right that every operation, and not only the replay, refuses the lines of another judge (§3.3)?
3. Is a tolerance fixed in the code of the judge "registered" in the sense of K3, or must it be in the charter?
4. Are the limits of §3.5 acceptable at M1, and given to the right Stories?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `c11f1642` · **Meeting**: `meeting#321`

**Blockers**: none

**Owner decision**:

**Waiver**:
