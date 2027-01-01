# Plan — `CVN-N018-EA-S04` — Dry run that fails cleanly

**Story**: `CVN-N018-EA-S04` (Epic A — Initialisation and governance, Story A4) · **wp**: `wp#314` · **Issue**: #24 · **Date**: 2027-01-01 · **Revision**: 2

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every figure of an effect is invented.
>
> **History.** Revision 1: first version; `REJECTED`, session `317c7b01`, `meeting#326`. Revision 2 answers it:

| Finding | Answer |
|---|---|
| B1: an interrupted command leaves the same counts as the planned interrupted read | §3.5: a code of its own in the registry, written only after the three facts of the exercise are checked. The report needs it. §3.7: what happens on each side of that line |
| B2: four agreements do not show which cases ran | §3.4: the report compares every request with a fixed list of cases and roles, and the authorisation with the winner of the last trial |
| R1: `make` changes the exit status | §3.4: 0, 1 and 2 are those of the Python command; `make` gives zero or not zero |
| R2: a failed run of the owner | §2 and §8: `Test failed`, not `Closed`; what is recorded then |
| R3: the candidate for confirmation | §3.3: fixed before the first result |

## 1. Goal and scope

**Context** (for a reader without the repository): cvntradeAg is a laboratory where agents propose trading hypotheses and a deterministic judge, written in code, decides. Milestone M1 builds the judge on dummy data. Its parts exist and are tested one by one:

- the admission filter, which refuses a hypothesis before any trial is spent;
- the verdict rule, from registered intervals to one of four verdicts;
- the registry, a private file to which lines are only added, with one line for an admission and its debit;
- the reader, which opens the sealed data once and keeps its own access log;
- the replay, which measures and judges the recorded hypotheses again.

A campaign opens only if the hash of its charter is in `anchors/anchors.txt` on the default branch. Only the owner merges there: that merge is the approval. No campaign has ever been opened outside the tests.

**This Story** adds the one command that runs all these parts together, on a dummy campaign, and shows that they refuse and stop cleanly. It is the last Story of M1 before the decision that follows the milestone.

**Exit** (Epic A). After approval, one command shows a free refusal, one debit for two concurrent requests, and an interrupted read with no reopening and no promotion, on dummy data; a third party reconstructs it from the redacted traces.

**Exit of M1** (Need, section 6). The same, with the four verdicts on the acceptance cases and a replay that reproduces the verdict.

**In scope.** The command; its trace; the anchor of the dummy charter; what the command does when a campaign was interrupted.

**Out of scope.** The real measure (M2); the real sealed data (`CVN-N018-ED-S04`); the approval of a judge and an independent copy of the last hashes (`CVN-N018-ED-S05`). No rule of the judge changes: its eight modules stay as they are.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] Use an anchored charter, or a temporary repository; never a way around the check. Fetch `main` before opening a campaign; a failed fetch stops the command. Record interrupted trials as failed when it starts again.
- [ ] Say how many trials were measured again, and fail if there is none. Run the replay in another process than the campaign.

## 2. Verified facts

**Confirmed on 2027-01-01**, by reading `main` (`bcfef58`) and running a prototype, with the pinned Python 3.14.11, in a temporary clone of a temporary origin.
1. The whole scenario of §3.3 fits in the frozen dummy charter: three trials and one confirmation slot. `INFEASIBLE` costs no trial; the other three verdicts use one each. It takes about half a second.
2. With an origin that cannot be reached, the fetch fails and no folder is created.
3. With a charter anchored in the origin **after** the clone, the campaign opens: the fetch is what brings the approval.
4. Two processes that ask at the same moment for the last trial give one `reserved` and one `exhausted`.
5. A reader that kills itself with `SIGKILL` while it reads leaves the lock free and an opening without a read. A second opening is then refused (`already_opened`), and so is a confirmation (`opening_incomplete`).
6. The replay, in a fresh process, measures three trials again.
7. A campaign id opens once (`campaign_exists`). The root of the campaigns is a fixed folder of the owner's account: no operation takes another one.
8. Recorded as failed, a confirmation cannot be recorded as failed again, and a closed campaign accepts no line. So the first of two codes remains, in every order tried: recovery before the marker of §3.5, or after it.
9. After that failure, only the closing can be written, and it has no free field. Nothing later can tell a complete exercise from an interrupted one.
10. `anchors/anchors.txt` holds no anchor today.
11. Agents and methods may not import the judge, and the judge may not import the logging helper (`tests/test_imports.py`). A command that does both needs its own line in that test.

**Assumed (not re-verified):** none.

**Could not verify**: the run on the real root, since it happens once, after the merge. **Stop rule**: if it fails, the Story goes to `Test failed`, not to `Closed`.

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ea-s04-dry-run`

1. This plan; committee; stop until `PASSED`.
2. The command and its tests; the anchor of the charter; the documents; the PR.
3. The owner merges: this approves the code and the charter.
4. The owner runs `make dry-run`, once. Its whole trace is copied into the Story: some of its lines are written only then.
5. A small second PR adds the closing hash to the anchors and closes the Story (Q1).

### 3.2 File list

| File | Content |
|---|---|
| `src/cvntradeag/dry_run.py` | New: the command. It is not a module of the judge: a change here does not change the version of the judge |
| `Makefile` | The target `dry-run`, without argument |
| `anchors/anchors.txt` | One line: the hash of the dummy charter, `36e2aff7…` |
| `tests/controls/test_dry_run.py` | New: §7 |
| `tests/test_imports.py` | The command may import the judge and the logging helper, and nothing else of ours. Nothing of ours imports the command |
| `observability/README.md` | The events of §3.6, and how to read the trace |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, `CLAUDE_CODE_SESSIONS.md`, Story records | What exists; the obligations ticked; the closing record of `CVN-N018-ED-S02` |

The command reads the dummy charter and the reference verdicts where they were frozen, in `tests/controls/`. It copies no case and writes no expected verdict of its own. It holds one fixed list, the cases and their roles:

| Order | Case | Role |
|---|---|---|
| 1 | R01 | Refused, for `effect_below_mde` and nothing else |
| 2 | R07 | Reserved, judged |
| 3 | R06 | Reserved, judged |
| 4 | R08, contender 1 or 2 | Reserved, judged, the only candidate for confirmation |
| 5 | R08, the other contender | Exhausted |

### 3.3 The scenario

The command has no option: neither a charter, nor a root, nor a repository. It can run nothing but the frozen dummy campaign, through the same functions as any campaign.

| Step | What happens | What the registry must hold |
|---|---|---|
| 1. Approval | `git fetch` of `main`, limited in time; then the opening, which checks the anchor | `opened` |
| 2. Free refusal | Reference case R01 is asked: expected effect 4, detectable effect 6 | One request `refused` (`INFEASIBLE`), no debit |
| 3. Two verdicts | R07, then R06: asked, measured, judged | `KILL`, `INCONCLUSIVE`; two debits |
| 4. One debit for two | Two processes wait for each other, then ask at once for the last trial, each with its own hypothesis (both on R08) | One `reserved`, one `exhausted`; three debits |
| 5. Promotion in research | The trial reserved in step 4 is measured and judged; its confirmation is authorised. It is the candidate by the list above, before any result and whichever contender wins; an unexpected verdict stops the command | `PROMOTE`, `opening_authorized` |
| 6. Interrupted read | Another process opens the sealed data, here a dummy source, and is killed by `SIGKILL` while it reads | In the access log, `opening` and no `read` |
| 7. No second chance | A second opening and a confirmation are tried: both must be refused. Then the failure is recorded, with the code of §3.5; the campaign closes | No line for the two refusals; then `confirmation_failed`, `closed` |
| 8. Report | §3.4 | Nothing is written |

**The dummy measure** returns the interval of the reference case named in the parameters of the hypothesis. The hash of the strategy, in the hypothesis, is that of `dry_run.py`, which holds this measure.

**If a step does not give what the table says**, the command stops with a code. The campaign stays as it is, for the next start (§3.7).

### 3.4 The report

The last step runs in **a new process**, which receives nothing from the first one and reads only the two files. It:

1. replays the campaign (every line checked, then three trials measured and judged again);
2. compares the requests, in order, with the list of §3.2: the whole hypothesis and the inputs of the filter, built again from the case; the outcome; the reasons. The two contenders of R08 may come in either order, and must be different;
3. checks that the three judged trials are the three reserved ones, each judged once, and that the authorisation names the third and only it;
4. compares the four verdicts, `INFEASIBLE` included, with those of the frozen reference file for the cases **of the list**, not for the cases that the records name;
5. checks the end: one opening, no read, no confirmation, a failure with the code of §3.5, a closed campaign;
6. writes the trace, and ends with `result=pass` only if **everything** is as expected.

A recorded hypothesis whose strategy hash is not that of the present `dry_run.py` stops the report with `measure_changed`: a later version of the command does not judge an older run.

A replay that measured nothing is a failure, like any other unexpected count. The Python command ends with 0 for `pass`, 1 for `fail`, 2 for a refusal. `make dry-run` only gives zero or not zero, since `make` replaces the other codes; the last line of the trace says which case it is.

The report does not trust what the scenario believes that it did.

### 3.5 The proof that the exercise is complete

The planned interruption (the reader) and an accident (the command itself) leave the same counts. One line must tell them apart, and it must survive the command.

It is the line that records the failure of the confirmation. Its code is `planned_interruption` if, and only if, the command has checked these facts itself, in this order:

1. the reader ended by `SIGKILL`, and the access log holds an opening and no read;
2. the second opening was refused with `already_opened`;
3. the confirmation was refused with `opening_incomplete`.

Any other end of the campaign writes `interrupted`, or no such line. Only the scenario can write `planned_interruption`; the recovery of §3.7 never does.

**That line is the end of the exercise.** All that was to be shown has been shown, and the confirmation has failed for good. Only the closing remains, which adds no fact. If the command dies between the two lines, the next start closes the campaign, and the report may end with `pass`. This is not a resumption: no trial, no read and no check is done again. The stricter rule, under which this case fails too, would need a new field in the closing line, hence a change of the judge (fact 9).

The confirmation is recorded as failed in every case. The marker says that the exercise is complete, never that the candidate is confirmed.

### 3.6 The trace

Lines of `log_event`, on the standard error of the terminal. No telemetry, no file (A0013 invariant 7).

| Event | Fields | Written by |
|---|---|---|
| `requests_raced` | `requests`, `debits` | Step 4, from the registry before and after |
| `reader_stopped` | `openings`, `reads` | Step 6, from the access log |
| `second_chance_refused` | `code` (two lines) | Step 7 |
| `campaign_recovered` | `trials`, `confirmations`: what was recorded as `interrupted` | A start on an unfinished campaign |
| `campaign_read` | `campaign`, `charter`, `judge`, `measure`: one id and three hashes | Report |
| `requests_counted` | `refused`, `reserved`, `exhausted` | Report |
| `trials_counted` | `judged`, `failed`, `replayed` | Report |
| `confirmation_counted` | `openings`, `reads`, `confirmed`, `failed`, `planned`: 1 if the failure has the code of §3.5 | Report |
| `requests_compared` | `expected` (5), `equal` | Report |
| `verdicts_compared` | `expected` (4), `equal` | Report |
| `campaign_closed` | `sha256`: the hash to anchor | Report |
| `dry_run_ended` | `result` | Report |
| `dry_run_refused` | `code` | Any refusal |

**What is redacted.** No verdict, no interval, no expected effect, no text of a hypothesis and no line of the registry (A0008 invariant 2). The trace says that five requests out of five and four verdicts out of four are the planned ones; it names none. An error of Python or of git is replaced by a code: neither its text nor the output of a process is shown.

**Honest limit.** The reference file is public, so a reader can deduce the four verdicts. This is acceptable only because the cases are invented and were published before the run. The command cannot run another charter, so this form of trace cannot be used on a real campaign.

**The third party.** Before the merge, the reviewer of the PR receives the trace of a run in a temporary repository and the table of `observability/README.md`, without the registry. They say what happened: how many requests, how many debits, which one was free, what became of the two simultaneous ones, what the interrupted read left. The answer goes into the review. What the trace cannot show is said in the same place: that the two requests really overlapped is shown by the code of the scenario and by the existing tests of the registry, not by a count; which contender won is not shown at all. A later report does not repeat the lines of steps 4, 6 and 7: it shows `planned` instead.

### 3.7 When the command is started again

| State found | What the command does |
|---|---|
| No campaign | The whole scenario |
| Not closed, without `planned_interruption` | The exercise was interrupted. Each open trial is recorded as failed (`interrupted`); so is a confirmation that still waits. The campaign closes. The report follows and ends with `result=fail`, now and at every later start: the marker can no longer be written. Nothing is resumed or tried again (A0007 invariant 4) |
| Not closed, with `planned_interruption` | The exercise is complete (§3.5). The campaign closes, and the report follows |
| A closed campaign | The report only. It reads and writes nothing else, and gives the same lines |
| Files that are incomplete, damaged, or written by another judge | Refusal, with the code of the registry |

**Two commands at the same time.** The second takes the first for an interrupted one. Before the marker, it records the failures or closes: the first is then refused at its next line, and the campaign ends as failed. After the marker, it can only close. In no order does an incomplete exercise pass.

A run that failed is not repaired: another one needs another campaign id, hence another charter and another approval.

### 3.8 What this does not prove

- That the judge is right on real data, or qualified (`CVN-N018-EC-S04`).
- That an agent adds value: M0 left this open.
- That the run used an approved judge: the trace gives the version, and a reader can compute it from `main`; nothing enforces it yet (`CVN-N018-ED-S05`).
- That the files were not replaced: residual risk of `SECURITY.md`, unchanged.

## 4. ADR check

- **New or changed ADRs**: none.
- **ADRs that apply**: A0002 (invariants 1, 2, 4 to 8), A0004 (invariants 2, 6 and 8), A0007 (invariant 4), A0008 (invariants 1 to 4), A0013 (invariant 7).

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | The command becomes a way around the anchor | No argument; it calls `open_campaign`, which checks; tested with a charter that the origin does not anchor, or no longer |
| R2 | The report repeats what the scenario believes, or what the records say of themselves | Another process, from the files alone, against the fixed list of §3.2; tests change the facts behind it, the counts staying equal, and it must fail |
| R3 | The single real run is lost for a small reason | The same command runs first in the tests, on macOS and in CI, in a temporary repository. A refusal before the opening costs nothing |
| R4 | Two commands started together: the second takes the first for interrupted | The run may be lost, never passed by mistake (§3.7). The window is half a second; a lock for it is not worth its code |
| R7 | The marker is written although a check was skipped | One place writes it, after the three checks; each check is broken in turn in a copy, and a test must fail |
| R5 | An agent launches the real run or reads the registry | `CLAUDE.md` says that only the owner launches it; the folder is denied to Claude Code; the trace holds counts |
| R6 | A process left alone after the command dies | Each waits at most 30 seconds, and the lock of the registry falls with its process |

**Rollback.** Revert the PR, except the line of the anchors: a line is never removed. An anchored charter without a campaign has no effect.

## 7. Test plan

The tests run the **real command** in a temporary clone of a temporary origin, so that its fetch, its anchors and its code are those of the clone. One small launcher changes one thing, the root of the campaigns, in every process.

1. **Exit**: the whole run gives the expected trace, line by line, and exit code 0. The test then reads the two files by itself and finds the lines of §3.3.
2. **Approval**: origin absent, charter never anchored, charter replaced in the origin after the clone: a refusal each time, and no folder is created. Charter anchored in the origin after the clone: the run passes.
3. **Interruption.** The command is killed at each of these points: after a debit; after the authorisation; after the opening; between the two refusals; after both, before the marker; between the marker and the closing. Then it is started twice more. Before the marker: `result=fail` and 1 both times, and no `planned_interruption` in the registry. After it: closed, `result=pass` both times. In all cases: one opening at most, no read, no confirmation, no new trial.
   **Second launcher**: started while the first one is stopped at these same points; then the first goes on. Same results, and the first never turns a failure into a success.
4. **Closed campaign**: the same report, and both files unchanged byte for byte.
5. **Report.** On campaigns built by the test through the registry:
   - both possible winners of the last trial pass;
   - **with the same counts as a good run**, each of these ends with `result=fail`: R11 in place of R08; R07 twice, under another claim, in place of R06; R01 refused for another reason; an authorisation that names another trial; the code `interrupted` in place of the marker;
   - so do a missing refusal, a read that ended, a failed trial, and no trial measured;
   - another strategy hash: `measure_changed`.
6. **Redaction**: in every trace of these tests, no verdict, no interval, no expected effect and no text of a hypothesis.
7. **Boundary**: the import rule of §3.2, in both directions.
8. **Exit status**: 0, 1 and 2 for the Python command; zero or not zero for `make dry-run`, tried in the temporary clone.
9. **One-shot, recorded in the PR**: each rule of the command broken in turn in a copy; a test must fail.

No test reads real market data or sealed data, calls the network or needs a real key. The fetch of the tests reads a local folder.

## 8. Success criteria

- Before the merge: §7 passes, and the reviewer has reconstructed the run from the trace.
- After the merge: the owner's run ends with `result=pass`, its trace is in the Story, and its closing hash is anchored.
- If that run fails: the Story goes to `Test failed`. Its trace, or the code of the refusal, is recorded all the same; if the campaign was closed, its hash is anchored too. A failed run is never left out. Another one needs another charter and another approval.
- The two carried obligations are ticked with their tests. The judge has the same version before and after this Story.
- `make lint typecheck test`, the script tests and `pre-commit` pass.

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `Makefile`, `anchors/anchors.txt`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and its evidence block (G5). The second PR needs a short one, for its line in the anchors.

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 (answered, see below) | Is the dry run a real campaign, or only a run in a temporary repository? | **A real one, once.** The charter is anchored by your merge, you run `make dry-run`, and the closing hash is anchored by a small second PR. This exercises the whole chain at no risk, before a campaign that matters. The alternative ends at the first merge, with nothing for you to run; the chain would then be used for the first time on real data |

**Answer, 2027-01-01**: one campaign on dummy data, run by the owner after the merge, with the closing hash anchored by a second PR; on condition that B1 and B2 are corrected and the revised plan is `PASSED`; no run before. Text drafted by the reviewer and sent by the owner.

## 10. Departures

None. The obligation allows an anchored charter or a temporary repository: the run uses the first, the tests the second.

## 11. Question for the committee

1. Does the marker of §3.5, with the rules of §3.7, close B1? In particular, is it right that a campaign that only lacks its closing may pass?
2. Does the fixed list of §3.2, compared as in §3.4, close B2?
3. Do the tests 3 and 5 of §7 show both?
4. Does the rest of the plan stay acceptable?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2027-01-01 · **Committee session**: `4b273b0b` · **Meeting**: `meeting#327`

**Blockers**: none

**Owner decision**:

**Waiver**:
