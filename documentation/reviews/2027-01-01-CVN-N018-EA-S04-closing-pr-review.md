# PR review — `CVN-N018-EA-S04` — PR #34 — Closing hash of the dry run

**Story**: `CVN-N018-EA-S04` · **PR**: #34 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EA-S04-dry-run-plan.md` · **Date**: 2027-01-01 · **Revision**: 1 · **Size**: 122 lines, ~1,800 tokens
**Reviewed base**: `3ef1521abc2f52cde8f0896aaf4b434e4c901bd1` · **Reviewed content**: commit `56fbc4552ecbeef418cdc6262b2ff68b04ef1607`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. The campaign is a dummy: its effects and intervals are invented.

## 1. What changed

The owner merged #33 (`3ef1521`), then ran `make dry-run`: `result=pass`. This PR is the second one that the plan announced. It anchors the closing hash, records the trace and closes the Story. **No code, test or configuration of the judge changes.**

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `.secrets.baseline` | +7/−0 | control | One known value, this public hash. Entry in the same form as that of the charter, accepted in #33 |
| `CLAUDE.md` | +1/−1 | low | E2: status |
| `anchors/anchors.txt` | +1/−0 | critical | E1 |
| `documentation/epics/CVN-N018-EA-initialisation-and-governance.md` | +1/−1 | low | The exit criterion of the dry run is ticked |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +4/−0 | low | E2: one obligation carried to `CVN-N018-ED-S05` |
| `documentation/process/COMMITTEE_CONTEXT.md` | +2/−2 | low | E2: status, version 14 |
| `documentation/stories/CVN-N018-EA-S04.md` | +28/−5 | low | E3: records and trace |

No control, assertion or validation is removed. One value is added to the known ones of the secret scan.

**Maintenance delta**: `production +0/−0 | tests +0/−0 | docs and records +44/−9 | files +0/−0 | dependencies +0/−0`

## 2. Sensitive paths touched

- `anchors/anchors.txt`: append-only anchors (A0002 invariants 4 and 5). CI checks that it only grows, by well-formed lines.
- `CLAUDE.md` and `COMMITTEE_CONTEXT.md`: status sentences only.

## 3. Conformance to the plan

| Plan item | Where | Status |
|---|---|---|
| The owner runs the campaign once, after the merge | Records of the Story | done: one campaign, `result=pass` |
| The whole trace is recorded, and its hashes are compared with `main` | E3 | done: see section 4 |
| The closing hash is anchored by a second PR | E1 | this PR |
| If the run fails, the Story does not close | — | not needed |

## 4. Tests and evidence

- **Identity of the run.** The three hashes of the line `campaign_read` were compared with `main` at `3ef1521`: `charter` is the anchored one, `judge` is the version computed by `src/cvntradeag/__init__.py`, and `measure` is the SHA-256 of `src/cvntradeag/dry_run.py`.
- **The trace** has every line that the review of #33 accepted for a first start, in the same order and with the same counts. Only the closing hash differs.
- **The first start was refused**, with `root_in_git`, before any campaign was created: the owner's home folder was a git repository, where a private registry could have been committed. The owner agreed to rename it. The refusal is the intended one; an obligation asks `CVN-N018-ED-S05` to check this before a real campaign.
- **After this PR**, tried once in a temporary clone with its own closing hash anchored: another start gives the same report and leaves both files identical byte for byte; if the folder of the campaign disappears, a new start is refused with `charter_not_anchored`.
- **Whole suite, locally**: 818 tests and 137 tests of the scripts. **CI** on the reviewed content: `qa`, `repo-hygiene` and CodeRabbit pass, without a remark. `guardrails` fails on G5 alone, for the missing evidence block.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.** The agent reads neither the registry nor the access log: the trace and the closing hash are those that the owner pasted from their terminal. The owner can check the hash at any time with another `make dry-run`, which only reports while `dry_run.py` and the judge are unchanged.

## 5. Departures from the plan

None.

## 6. Critical excerpts

**E1** — the anchor.

```diff
diff --git a/anchors/anchors.txt b/anchors/anchors.txt
index 848e121..48a044b 100644
--- a/anchors/anchors.txt
+++ b/anchors/anchors.txt
@@ -4,0 +5 @@
+2027-01-01 dry-run registry sha256:f82d86bd55869849d8fe12df74666b8aea1a44288771b8643a6c442fd08062d7
```

**E2** — the status texts and the obligation.

```diff
diff --git a/documentation/process/CLAUDE_CODE_SESSIONS.md b/documentation/process/CLAUDE_CODE_SESSIONS.md
index 029941c..7cc302a 100644
--- a/documentation/process/CLAUDE_CODE_SESSIONS.md
+++ b/documentation/process/CLAUDE_CODE_SESSIONS.md
@@ -177,0 +178,4 @@ The Story ended before the comparison (its record, "Outcome"). The obligations o
+### From the run of `CVN-N018-EA-S04`
+
+- [ ] `CVN-N018-ED-S05`, before the first real campaign: every step that precedes the opening is checked on the owner's machine without opening, the folder above the campaigns included. The dry run was first refused there with `root_in_git`.
+
```

`CLAUDE.md`: "M0 is over, M1 has started" becomes "M0 and M1 are over; M1b is next", and one sentence says that the owner ran the dry run and that it passed. `COMMITTEE_CONTEXT.md` says the same.

**E3** — the trace in the Story.

```text
event=requests_raced requests=2 debits=1
event=reader_stopped openings=1 reads=0
event=second_chance_refused code=already_opened
event=second_chance_refused code=opening_incomplete
event=campaign_read campaign=dry-run charter=36e2aff78201d5433f48d53cee9288224869cf2700411d7c481e4cef731dff03 judge=6ef0531603ccadf53ac2ba60c9bc35c4b314e962b6f073af1beb168c84d252cb measure=8aeef8dcef52e27f5ae2fc2735a94b218293865365a03157cb7ba5a40d19bfae
event=requests_counted requests=5 refused=1 reserved=3 exhausted=1
event=trials_counted judged=3 failed=0 replayed=3
event=confirmation_counted authorized=1 openings=1 reads=0 confirmed=0 failed=1 planned=1
event=requests_compared expected=5 equal=5
event=verdicts_compared expected=4 equal=4
event=campaign_closed sha256=f82d86bd55869849d8fe12df74666b8aea1a44288771b8643a6c442fd08062d7
event=dry_run_ended result=pass
```

The third party of the PR review reconstructed a run of the same command from its trace alone. Two runs of the same version differ only by their closing hash.

Full diff: `git diff --no-ext-diff --no-color --full-index 3ef1521abc2f52cde8f0896aaf4b434e4c901bd1 56fbc4552ecbeef418cdc6262b2ff68b04ef1607`, SHA-256 of its output `740768345708c1e3b2244330de61e38aef6b3cd48a33dc64d4bb57a57737d6b6`. This dossier is not in it: the next commit adds it.

## 7. Question for the committee

1. Is the anchor well formed, appended, and equal to the closing hash of the trace?
2. Does the trace show the exit of M1, on the versions that are on `main`?
3. Does this PR publish anything that should stay private?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2027-01-01 · **Committee session**: `5976dc4d` · **Meeting**: `meeting#331`

**Blockers**: none

**Owner decision**:

**Waiver**:
