# Plan — `CVN-N018-ED-S01` — Trial reservation and sealed data

**Story**: `CVN-N018-ED-S01` (Epic D — Judge and registry, Story D1) · **wp**: `wp#316` · **Issue**: #26 · **Date**: 2026-12-31 · **Revision**: 2

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every figure of an effect is invented.
>
> **History.** Revision 1: first version; `REJECTED`, session `8d7b7684`, `meeting#313`. Revision 2 answers it:
>
> | Finding | Answer |
> |---|---|
> | **B1** One campaign could be opened in two folders | One private root, fixed in the code; the folder of a campaign comes from its identifier and is created once (§3.4) |
> | **B2** A campaign could be closed before the reader has finished | The reader holds the write lock of the registry during the whole opening; closing needs a finished or a failed confirmation (§3.4, §3.6) |
> | **R1** Who marks a stranded reservation failed | §3.5 |
> | **R2** Restoring the access log alone | Each line of the registry keeps the last hash of the access log (§3.3); the rest goes to `CVN-N018-ED-S05` (§3.9) |
> | Freshness of the anchors | A failed fetch stops the launch (§3.9) |

> **Size.** Above the token budget of a plan (5,000): this Story joins two critical controls, the registry and the custody of sealed data, and their order is the subject of B2.

## 1. Goal and scope

**Context** (for a reader without the repository): cvntradeAg is a laboratory where agents propose trading hypotheses and a deterministic judge, written in code, decides. Milestone M1 builds the judge on dummy data. Two parts exist, both pure functions: the admission filter and the verdict rule. Nothing keeps a record yet, so nothing limits the number of trials.

**This Story** gives the judge its memory: a private registry to which lines are only added, which debits a trial before it is evaluated, and one opening of the sealed data, simulated.

**In scope.**
- The registry of a campaign: requests, debits, verdicts, failures, closing.
- The refusal of a charter whose hash is not in `anchors/anchors.txt` on the default branch, and the CI check that this file only grows.
- One simulated opening of sealed data, with its own access log, reconciled with the registry before any operation.
- The decision on telemetry that A0013 left to this Story (Q1).

**Exit** (Epic D).
- Two requests for the last trial give one debit. A repeated request returns the same state.
- After an interrupted read, a second opening fails and no promotion is possible.

**Out of scope.**
- The replay of a decision from the registry (`CVN-N018-ED-S02`); the command that shows it all (`CVN-N018-EA-S04`).
- Hypotheses that are equivalent but written differently (`CVN-N018-ED-S03`).
- Real sealed data, its download, its expected checksums and its approval; the batch declared before the research verdicts (`CVN-N018-ED-S04`).
- The budgets of statistical error and of compute (`CVN-N018-EC-S04`). Only trials are debited here.
- The funded research extension: until a Story builds it, `INCONCLUSIVE` closes the hypothesis.
- A campaign on real data: blocked until the K1–K4 evidence (`CVN-N018-ED-S05`).

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] Every screening attempt is recorded, admitted or refused, with its inputs, the justification of the expected effect, its reasons and the hash of the charter. A larger expected effect after a refusal stays visible.
- [ ] An admission is bound to one hypothesis with its parameters, one screening and one charter, and debits only that hypothesis.
- [ ] The expected effect is on the scale and horizon of the charter; no implicit conversion.
- [ ] The verdict is recorded with its two inputs: the reasons as recorded at admission, never computed again, and the evidence. The record says which required effect was excluded.
- [ ] A0013 amended with the rule for telemetry, before any judge run.
- [ ] The sentinel test of A0008 invariant 5.
- [ ] A CI check that an existing anchor is never edited or removed; the judge refuses an unanchored charter.
- [ ] The reception test of `SECURITY.md`: a refusal without debit, one reservation, one opening and no promotion, in that order.

## 2. Verified facts

**Confirmed on 2026-12-31**, with the pinned Python 3.14.11 and its SQLite 3.55.0. "Observed" means a prototype run on the owner's machine (macOS).
1. SQLite allows one write transaction at a time, across processes; `BEGIN IMMEDIATE` takes it before any read (`sqlite.org/lang_transaction.html`). Observed, two processes for one last slot, 8 rounds each: `BEGIN IMMEDIATE` gives one reservation and one "exhausted" every time; without a transaction, two reservations every time.
2. Observed: a process killed before its commit leaves no line; killed after, it leaves the line.
3. `synchronous=EXTRA` also syncs the folder after a commit, without which the last transaction may be lost in a power failure (`sqlite.org/pragma.html`). On macOS, the full flush to the disk, `fullfsync`, is **off** by default (same page; observed).
4. Triggers can refuse `UPDATE` and `DELETE`. Observed: `INSERT OR REPLACE` passes them and replaces a line. A trigger on `INSERT` is needed too.
5. File locks may fail on a network file system (`sqlite.org/faq.html`).
6. CI checks out the merge commit of a PR, with the full history. Its first parent is the head of the base branch. After a squash merge, the first parent of `main` is the previous `main`.
7. Database files (`.sqlite`, `.db` and their journals) are already refused by `repo-hygiene` (`policy.toml`).
8. `anchors.txt` holds comments only. Its format: `<UTC date> <campaign id> <charter|registry> sha256:<64 hex>`.
9. Observed, 3 rounds each: while a process holds `BEGIN IMMEDIATE` on the registry and writes in the access log, a second process that asks for the same lock gets `SQLITE_BUSY`. When the first ends, the second sees `opening` and `read`. When the first is killed, its lock is freed and the second sees `opening` alone.
10. Observed, 4 rounds: two processes create the same folder with `mkdir`; one succeeds, the other is told that it exists.
11. Observed: `Path.home()` follows the variable `HOME`; the home folder of the account (`pwd`) does not.
12. A process that opens and closes a SQLite file by another means loses its locks on it (`sqlite.org/howtocorrupt.html`). The code reads the two files through SQLite only.
13. A0002, A0008 and A0013 are `draft`: they may be amended in place (A0001 invariant 2).

**Assumed (not re-verified):** the disk of the owner's machine honours the full flush.

**Could not verify:** that no one with access to the machine replaces both files of a campaign (§3.7). Owner: `CVN-N018-ED-S05`. **Stop rule**: no real campaign before.

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ed-s01-registry`

1. This plan; committee; stop until `PASSED`.
2. The amendment of A0013; the anchors and their CI check; the journal; the registry; the opening.
3. `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, `SECURITY.md`, the carried obligations; then the PR.

### 3.2 File list

| File | Content |
|---|---|
| `src/cvntradeag/journal.py` | A file to which lines are only added, each tied to the previous one by a hash (§3.3) |
| `src/cvntradeag/registry.py` | The states of a campaign and its operations (§3.4, §3.5) |
| `src/cvntradeag/reader.py` | The one opening, simulated, and its access log (§3.6) |
| `src/cvntradeag/anchors.py` | Reads the anchors on the default branch (§3.4) |
| `src/cvntradeag/charter.py` | The charter can be read from bytes, since the registry keeps the file itself. Its rules do not change |
| `src/cvntradeag/verdict.py` | One function names the excluded effects; the rule uses it for `KILL`. The verdicts do not change |
| `scripts/hygiene.py`, `.github/workflows/ci.yml` | The check `anchors-append-only` |
| `documentation/adr/A0013-…`, `documentation/adr/index.md`, `observability/README.md` | The rule for telemetry (§3.8) |
| `.claude/settings.json`, `scripts/tests/test_settings.py` | The root of the campaigns is denied to Claude Code |
| Tests | One file per module; the reception test in `tests/controls/`; the import boundary in `tests/test_imports.py`; the CI check in `scripts/tests/` |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md`, `SECURITY.md`, `anchors/README.md`, `CLAUDE_CODE_SESSIONS.md`, Story records | What exists; the obligations of §3.9 |

### 3.3 The journal

One SQLite file (standard library), one table: line number, content (JSON), hash of the line. The hash covers the previous hash, the line number and the content.

- **Writing**: `BEGIN IMMEDIATE`, read and check everything, decide, add one line, commit. The whole decision is inside the transaction. Settings: `synchronous=EXTRA`, `fullfsync=ON`.
- **Append-only**: triggers refuse any update, any deletion and any insertion that is not the next line. They stop mistakes. An edit made around them breaks the chain of hashes, and every operation then stops with `journal_corrupt`.
- **Creation is separate and exclusive.** Opening a file that does not exist is an error, never a new empty journal: a lost registry must not give new trials.
- Every line has its UTC time and the version of the judge: the SHA-256 of the judge's own modules (A0002, Rollback).
- Every line of the registry also has the last hash of the access log at that time. A log put back to an older state than the last line of the registry saw is detected.

Why not one file per slot, as in the record of M0: the debit, its reasons and the check of duplicates must be written together or not at all.

### 3.4 One place, and the states of a campaign

**One campaign, one pair of files.** The root is `.cvntradeag/campaigns/` in the home folder of the account, a constant of the code that no variable changes. A campaign lives in `<root>/<campaign id>/`, with `registry.sqlite` and `access.sqlite`.

- **No operation takes a folder**: the caller gives the identifier of the campaign. Two working folders lead to the same files. The tests replace the root by a temporary one.
- The identifier has only lower-case letters, digits and hyphens. It is the one of the charter and of its anchor.
- **Opening a campaign** checks the anchor, then creates the folder with `mkdir`, which succeeds once. If it exists, complete or not, with this charter or another version of it: `campaign_exists`. Nothing is recreated or completed.
- **Every other operation** needs both files. A missing one gives `campaign_incomplete`. The charter in the first line must have the identifier of the folder.
- A new version of the charter never restarts a campaign. After the opening, another protocol is another campaign, with its own identifier and anchor.
- The root is refused inside a Git working tree. `.claude/settings.json` denies it to Claude Code, as it does for private files (A0002 invariants 2 and 4).

| Line | Content | Accepted only if |
|---|---|---|
| `opened` | The charter file itself | It is the first line; the charter is anchored; the folder has just been created |
| `requested` | Hypothesis, claim, screening, outcome, reasons | Research is open |
| `judged` | Trial, evidence, excluded effects, verdict | The trial is reserved and has neither result nor failure |
| `failed` | Trial, code | Same |
| `opening_authorized` | The trials to confirm | Not done before; at least one trial, at most `confirmation_slots`, no repetition; each has the research verdict `PROMOTE`; no trial is still reserved |
| `confirmed` | Trial, evidence, excluded effects, verdict | The opening is complete (§3.6) and not failed; the trial is in the authorised list and not yet confirmed |
| `confirmation_failed` | Code | Authorised, not failed before, and at least one authorised trial is not confirmed. Final: no opening and no confirmation after it |
| `closed` | Nothing | No trial is still reserved; and either no opening was authorised, or every authorised trial is confirmed, or the confirmation failed. Nothing follows, in either file. The hash of this line is the closing hash to anchor; through §3.3, it covers the access log too |

- Research closes at `opening_authorized`: no new trial once fresh data may have been seen.
- **The same function** checks a line before it is written and each line when the file is read. A fourth debit for three trials is refused even if its hashes are right.
- **Anchored** means: read with `git show` from `refs/remotes/origin/main`, never from the working tree, the charter's hash is the **last** `charter` anchor of its campaign, and the campaign has no `registry` anchor. A malformed line or a missing branch gives a refusal. The local copy of the branch must be fetched first: an old copy lacks a new anchor, which refuses, but may also hide a later one (§3.7).

### 3.5 A request, from admission to debit

A **hypothesis** has a family, a statement, the SHA-256 of its strategy code, its parameters (text), `expected_annual_excess` (percentage points, the scale of the charter) and a justification. The scale is in the name of the field. A hypothesis file of M0, which has its own horizon, has another type and is refused.

The **claim** is the hash of the family, the strategy and the parameters. Another statement, expected effect or justification does not make another claim.

One operation does it all in one transaction, and writes exactly one line per request:

| In this order | Outcome | Debit |
|---|---|---|
| The claim already has a trial | `duplicate`: returns the recorded trial and its state; nothing is evaluated again | none |
| The filter gives reasons | `refused`: the verdict is `INFEASIBLE`, with its reasons | none |
| All the trials of the charter are debited | `exhausted` | none |
| Otherwise | `reserved`: the next trial number | one |

- **An admission of A cannot pay for B**: no admission exists on its own that could be presented later. The filter's answer and the debit are in the same line.
- After a refusal, the claim can be asked again, for example when a prerequisite is met. Each attempt has its line, so an expected effect that grows is visible.
- **A result** is computed inside the registry by the verdict rule, from the reasons **recorded** at admission and the evidence received. The caller never supplies a verdict.
- **Only a fresh `reserved` gives the right to evaluate.** `duplicate` never does, even if the trial has no result yet.
- **An interrupted trial** stays `reserved`: nothing resumes it, and the registry does not guess that a process died. The command that runs the campaign records it `failed`, with the code `interrupted`, when it starts again; on dummy data, the owner starts it (`CVN-N018-EA-S04`). The debit remains, a repeated request returns `failed`, and a late result is refused.

### 3.6 The one opening, simulated

The access log is a second journal, created empty with the campaign. The reader writes it; the registry only reads it. The registry first records `opening_authorized`. Then the reader does everything below **while it holds the write lock of the registry**, without writing in it:

1. It takes the lock and checks both files: the campaign is live, the opening is authorised and not failed, the access log is empty. Otherwise it stops: the source is not called.
2. It adds the line `opening` to the access log, with the hash of the authorisation, and commits it.
3. It reads the data, here a dummy source given by the test.
4. It adds the line `read`, with the SHA-256 and the size of what it read, commits, and frees the lock.

Every operation that writes in the registry needs the same lock. So:

| Moment | What a closing or a failure finds |
|---|---|
| Before step 1 | It may record `confirmation_failed`, then `closed`. The late reader sees it at step 1 and stops |
| During steps 1 to 4 | The lock is taken: refused with `campaign_busy`, nothing is written |
| After step 4 | `opening` and `read`: the confirmation can go on |
| The reader was killed, or its source failed | The lock is free and `opening` has no `read`: the reader is surely gone or has stopped. A second opening and any confirmation are refused for good. The only way out is `confirmation_failed`, then `closed` |

Two readers cannot both pass step 1: the second waits, then finds a line in the access log. The research verdict `PROMOTE` stays in the registry as history. It is never a confirmation.

**Reconciliation.** Every operation first checks both files. The access log is normal if it is empty, or holds `opening` tied to the recorded authorisation, or `opening` then `read`; if it holds the last hash that the registry saw (§3.3); and, after a final line, if nothing was added. Anything else stops with `reconciliation_failed`: no request, no result, no verdict.

### 3.7 What this does not prove

- **A replaced campaign.** Someone who holds the machine can delete the folder of a campaign and open it again, use another account or another machine, rewrite both files with right hashes, or put back an older copy, until the closing hash is public. The chain shows an edit or a gap, not a careful forgery, nor the removal of the **last** lines. An access log put back to empty between the end of a read and the next line of the registry is not seen either. The project has one operator (A0002): this residual risk goes in `SECURITY.md`.
- **An old copy of `main`.** It can hide that a charter was superseded or a campaign closed. The command that starts a campaign fetches first (`CVN-N018-EA-S04`); the judge itself has no network.
- **A download outside the reader** (already recorded in A0002).
- **Two independent custodians.** The registry and the access log use the same journal code. `CVN-N018-ED-S04` decides whether the reader needs its own.
- **An equivalent hypothesis** with other parameters is another claim. It pays its own trial, so it never gives a free one.
- That a prerequisite is true, or an interval right (already owned by other Stories).

### 3.8 Logs and telemetry

The registry and the reader write no log line. Their errors carry a code, never a value, and hide the original exception, which may quote its input.

Amendment of A0013, invariant 7, subject to Q1:

> Judge runs export no telemetry. The audit trail is the registry and the access log; if either cannot be written or read, the run stops. A Story that needs an export amends this ADR first.

### 3.9 Obligations added for later Stories

| Story | Obligation |
|---|---|
| `CVN-N018-ED-S02` | Compare the version of the judge recorded in each line with the one that replays |
| `CVN-N018-ED-S04` | The batch is declared before any research verdict; the reader checks the authorisation and the expected checksums by itself; decide on separate journal code |
| `CVN-N018-ED-S05` | Refuse a judge whose version changes during a campaign; an independent copy of the last hash of both files, against a replaced campaign or a restored access log |
| `CVN-N018-EC-S04` | Debit the statistical error and the compute, in the same transaction as the trial |
| `CVN-N018-EA-S04` | The dry run uses an anchored charter, or a temporary repository; never a way around the check. It fetches `main` before it opens a campaign, and a failed fetch stops it. It records interrupted trials as failed (§3.5) |

## 4. ADR check

- **Changed ADR**: A0013, invariant 7 and the sentence that left the decision open (§3.8).
- **ADRs that apply**: A0002 (invariants 1, 2, 4 to 8), A0004 (invariants 1, 2, 7 to 9), A0006 (standard library), A0007 (no default, nothing resumed), A0008 (invariants 2, 3, 5), A0009 (nothing private in the repository).

## 5. Dependencies

None: `sqlite3` is in the standard library.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | Two debits for one slot | The decision is inside one write transaction; tested with real processes |
| R2 | A lost or second registry gives trials back | One fixed root, one folder per identifier, created once, never completed; residual in §3.7 |
| R3 | The home folder is synchronised or on a network | Documented as forbidden (fact 5) |
| R4 | The new CI check can pass without checking | It fails if the previous version cannot be read; negative tests |
| R5 | The change of `verdict.py` or `charter.py` alters accepted rules | Their tests stay as they are; their one-shot grids and broken rules are run again |
| R6 | A reader that hangs blocks its campaign | Wanted: nothing else may happen during an opening. Killing it frees the lock and fails the confirmation |

**Rollback.** Revert the PR: no campaign exists.

## 7. Test plan

1. **Last slot**: two processes, started together, ask for the last trial with two claims: one `reserved`, one `exhausted`. Same with one claim: one `reserved`, one `duplicate`. Several rounds.
   **One pair of files** (B1): the same anchored charter opened twice, one after the other then at the same time, from two working folders and with two values of `HOME`: one campaign, one pair, one debit for the last slot, one opening. Another version of the charter, a folder with one file missing, a folder that is empty: refused, and nothing is created.
2. **Interruption**: a process killed before the commit leaves no debit; killed after, the debit is there and the repeated request returns it. A result that arrives after `failed` is refused, and the debit remains.
   **Closing against the reader** (B2), counting the calls of the source: the reader paused before step 1, then a failure and a closing: no call, no line. The reader paused after step 2: closing refused with `campaign_busy`. The reader killed there, or its source failing: no second call, no confirmation, closing possible only after `confirmation_failed`. Two readers at once: one call.
3. **States**: each line of §3.4 accepted once, and refused for each condition that is not met.
4. **Requests**: the four outcomes, their order, and one line each; a refused claim asked again with a larger effect leaves two lines; an admitted claim asked again with another effect returns the same trial.
5. **Journal**: update, deletion, replacement and skipped number refused; a content changed, a line removed before the last, a chain with right hashes but a fourth debit: each stops every operation.
6. **Anchors**: a hash only in the working tree, a superseded charter, a closed campaign, a malformed line, a missing branch: refused. The CI check refuses an edited, removed, reordered or malformed line and accepts an added one.
7. **Reconciliation**: each abnormal state of §3.6, a missing log, and a log put back to an older state.
8. **Sentinel** (A0008 invariant 5): marked values in every field of a hypothesis, in the evidence and in the dummy data; every failure path is forced; none appears in a log line, an error or the standard output.
9. **Boundary**: the methods and the agent import no module of the judge, and the judge imports no model client (A0002 invariants 1 and 2).
10. **Reception test** (`SECURITY.md`), in `tests/controls/`: the whole sequence, on the frozen dummy charter.
11. **One-shot, recorded in the PR**: each rule broken in turn in a copy, the transaction and the triggers included; a test must fail.

No test reads real market data or sealed data, calls the network or needs a real key. Registries of the tests live in temporary folders.

## 8. Success criteria

- The exit of §1 is met; each carried obligation of §1 is ticked with its test.
- The eleven reference verdicts and the dummy charter are unchanged.
- `make lint typecheck test`, the script tests and `pre-commit` pass.

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `scripts/`, `.github/workflows/`, `.claude/settings.json`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review`, its evidence block (G5) and the owner checklist for control files.

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Do the runs of the judge send telemetry to the owner's observability chain? A0013 asks for this decision before any run | **No.** The registry and the access log are the proof, and must work without a network. An export would add a way out for results that agents must not see. `CVN-N018-ED-S06` can reopen the question |

## 10. Departures

None.

## 11. Question for the committee

1. **B1**: in normal operation, can one campaign identifier still lead to two registries, two budgets or two openings?
2. **B2**: is there an order of events in which the source is called, or a line added, after `confirmation_failed` or `closed`?
3. After an interrupted read, is there a path to a second opening, a confirmation or a normal closing?
4. Are the remaining limits of §3.7 acceptable on dummy data, and given to the right Stories?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `ca418170` · **Meeting**: `meeting#314`

**Blockers**: none

**Owner decision**:

**Waiver**:
