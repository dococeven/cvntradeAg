# Plan — `CVN-N018-EA-S04` — Dry run that fails cleanly

**Story**: `CVN-N018-EA-S04` (Epic A — Initialisation and governance, Story A4) · **wp**: `wp#314` · **Issue**: #24 · **Date**: 2027-01-01 · **Revision**: 1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every figure of an effect is invented.
>
> **History.** Revision 1: first version.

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
8. `anchors/anchors.txt` holds no anchor today.
9. Agents and methods may not import the judge, and the judge may not import the logging helper (`tests/test_imports.py`). A command that does both needs its own line in that test.

**Assumed (not re-verified):** none.

**Could not verify**: the run on the real root, since it happens once, after the merge. **Stop rule**: if it fails, the Story does not reach `Tested`.

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ea-s04-dry-run`

1. This plan; committee; stop until `PASSED`.
2. The command and its tests; the anchor of the charter; the documents; the PR.
3. The owner merges: this approves the code and the charter.
4. The owner runs `make dry-run`, once. The trace is copied into the Story.
5. A small second PR adds the closing hash to the anchors and closes the Story (Q1).

### 3.2 File list

| File | Content |
|---|---|
| `src/cvntradeag/dry_run.py` | New: the command. It is not a module of the judge: a change here does not change the version of the judge |
| `Makefile` | The target `dry-run`, without argument |
| `anchors/anchors.txt` | One line: the hash of the dummy charter, `36e2aff7…` |
| `tests/controls/test_dry_run.py` | New: §7 |
| `tests/test_imports.py` | The command may import the judge and the logging helper, and nothing else of ours. Nothing of ours imports the command |
| `observability/README.md` | The events of §3.5, and how to read the trace |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, `CLAUDE_CODE_SESSIONS.md`, Story records | What exists; the obligations ticked; the closing record of `CVN-N018-ED-S02` |

The command reads the dummy charter and the reference verdicts where they were frozen, in `tests/controls/`. It copies no case and writes no expected verdict of its own.

### 3.3 The scenario

The command has no option: neither a charter, nor a root, nor a repository. It can run nothing but the frozen dummy campaign, through the same functions as any campaign.

| Step | What happens | What the registry must hold |
|---|---|---|
| 1. Approval | `git fetch` of `main`, limited in time; then the opening, which checks the anchor | `opened` |
| 2. Free refusal | Reference case R01 is asked: expected effect 4, detectable effect 6 | One request `refused` (`INFEASIBLE`), no debit |
| 3. Two verdicts | R07, then R06: asked, measured, judged | `KILL`, `INCONCLUSIVE`; two debits |
| 4. One debit for two | Two processes wait for each other, then ask at once for the last trial, each with its own hypothesis (both on R08) | One `reserved`, one `exhausted`; three debits |
| 5. Promotion in research | The trial reserved in step 4 is measured and judged; its confirmation is authorised | `PROMOTE`, `opening_authorized` |
| 6. Interrupted read | Another process opens the sealed data, here a dummy source, and is killed by `SIGKILL` while it reads | In the access log, `opening` and no `read` |
| 7. No second chance | A second opening and a confirmation are tried: both must be refused. The failure is recorded; the campaign closes | No line for the two refusals; then `confirmation_failed`, `closed` |
| 8. Report | §3.4 | Nothing is written |

**The dummy measure** returns the interval of the reference case named in the parameters of the hypothesis. The hash of the strategy, in the hypothesis, is that of `dry_run.py`, which holds this measure.

**If a step does not give what the table says**, the command stops with a code. The campaign stays as it is, for the next start (§3.6).

### 3.4 The report

The last step runs in **a new process**, which receives nothing from the first one and reads only the two files. It:

1. replays the campaign (every line checked, then three trials measured and judged again);
2. counts the lines;
3. compares each recorded verdict with the one that the frozen reference file gives for its case;
4. writes the trace, and ends with `result=pass` only if **every** count is the expected one.

A replay that measured nothing is a failure, like any other unexpected count. The exit code of the command is that of the report: 0 for `pass`, 1 for `fail`, 2 for a refusal.

The report does not trust what the scenario believes that it did.

### 3.5 The trace

Lines of `log_event`, on the standard error of the terminal. No telemetry, no file (A0013 invariant 7).

| Event | Fields | Written by |
|---|---|---|
| `requests_raced` | `requests`, `debits` | Step 4, from the registry before and after |
| `reader_stopped` | `openings`, `reads` | Step 6, from the access log |
| `second_chance_refused` | `code` (two lines) | Step 7 |
| `campaign_read` | `campaign`, `charter`, `judge`, `measure`: one id and three hashes | Report |
| `requests_counted` | `refused`, `reserved`, `exhausted` | Report |
| `trials_counted` | `judged`, `failed`, `replayed` | Report |
| `confirmation_counted` | `openings`, `reads`, `confirmed`, `failed` | Report |
| `cases_compared` | `expected`, `equal` | Report |
| `campaign_closed` | `sha256`: the hash to anchor | Report |
| `dry_run_ended` | `result` | Report |
| `dry_run_refused` | `code` | Any refusal |

**What is redacted.** No verdict, no interval, no expected effect, no text of a hypothesis and no line of the registry (A0008 invariant 2). The trace says that four recorded verdicts out of four are those of the reference file; it names none.

**Honest limit.** The reference file is public, so a reader can deduce the four verdicts. This is acceptable only because the cases are invented and were published before the run. The command cannot run another charter, so this form of trace cannot be used on a real campaign.

**The third party.** Before the merge, the reviewer of the PR receives the trace of a run in a temporary repository and the table of `observability/README.md`, without the registry. They say what happened: how many requests, how many debits, which one was free, what became of the two simultaneous ones, what the interrupted read left. The answer goes into the review. What the trace cannot show is said in the same place: that the two requests really overlapped is shown by the code of the scenario and by the existing tests of the registry, not by a count.

### 3.6 When the command is started again

| State found | What the command does |
|---|---|
| No campaign | The whole scenario |
| A campaign that is not closed | It was interrupted. Each open trial is recorded as failed (`interrupted`); so is a confirmation that still waits. The campaign closes. The report follows and ends with `result=fail`. Nothing is resumed or tried again (A0007 invariant 4) |
| A closed campaign | The report only. It reads and writes nothing else, and gives the same lines |
| Files that are incomplete, damaged, or written by another judge | Refusal, with the code of the registry |

A run that failed is not repaired: another one needs another campaign id, hence another charter and another approval.

### 3.7 What this does not prove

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
| R2 | The report repeats what the scenario believes | Another process, from the files alone; a test changes the facts behind it, and it must fail |
| R3 | The single real run is lost for a small reason | The same command runs first in the tests, on macOS and in CI, in a temporary repository. A refusal before the opening costs nothing |
| R4 | Two commands started together: the second takes the first for interrupted | It can only record failures, never a false success. The window is half a second; a lock for it is not worth its code |
| R5 | An agent launches the real run or reads the registry | `CLAUDE.md` says that only the owner launches it; the folder is denied to Claude Code; the trace holds counts |
| R6 | A process left alone after the command dies | Each waits at most 30 seconds, and the lock of the registry falls with its process |

**Rollback.** Revert the PR, except the line of the anchors: a line is never removed. An anchored charter without a campaign has no effect.

## 7. Test plan

The tests run the **real command** in a temporary clone of a temporary origin, so that its fetch, its anchors and its code are those of the clone. One small launcher changes one thing, the root of the campaigns, in every process.

1. **Exit**: the whole run gives the expected trace, line by line, and exit code 0. The test then reads the two files by itself and finds the lines of §3.3.
2. **Approval**: origin absent, charter never anchored, charter replaced in the origin after the clone: a refusal each time, and no folder is created. Charter anchored in the origin after the clone: the run passes.
3. **Interruption**: the command is killed after a debit, after an authorisation, and after an opening. The next start records the failures, closes, and returns 1. Started once more, it only reports.
4. **Closed campaign**: the same report, and both files unchanged byte for byte.
5. **Report**: with one fact changed at a time (a missing refusal, a read that ended, a failed trial, no trial measured, a verdict other than the reference), it ends with `result=fail`.
6. **Redaction**: in every trace of these tests, no verdict, no interval, no expected effect and no text of a hypothesis.
7. **Boundary**: the import rule of §3.2, in both directions.
8. **One-shot, recorded in the PR**: each rule of the command broken in turn in a copy; a test must fail.

No test reads real market data or sealed data, calls the network or needs a real key. The fetch of the tests reads a local folder.

## 8. Success criteria

- Before the merge: §7 passes, and the reviewer has reconstructed the run from the trace.
- After the merge: the owner's run ends with `result=pass`, its trace is in the Story, and its closing hash is anchored.
- The two carried obligations are ticked with their tests. The judge has the same version before and after this Story.
- `make lint typecheck test`, the script tests and `pre-commit` pass.

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `Makefile`, `anchors/anchors.txt`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and its evidence block (G5). The second PR needs a short one, for its line in the anchors.

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Is the dry run a real campaign, or only a run in a temporary repository? | **A real one, once.** The charter is anchored by your merge, you run `make dry-run`, and the closing hash is anchored by a small second PR. This exercises the whole chain at no risk, before a campaign that matters. The alternative ends at the first merge, with nothing for you to run; the chain would then be used for the first time on real data |

## 10. Departures

None. The obligation allows an anchored charter or a temporary repository: the run uses the first, the tests the second.

## 11. Question for the committee

1. Does the scenario of §3.3, with the report of §3.4, meet both exits of §1?
2. Does the trace of §3.5 respect A0008 invariant 2, given that the reference cases are public?
3. Is the reconstruction by the reviewer of the PR a sufficient third party?
4. Is it right that an interrupted campaign is closed as failed, and that only a new charter allows another run (§3.6)?

---

## Verdict

**Verdict**: pending · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
