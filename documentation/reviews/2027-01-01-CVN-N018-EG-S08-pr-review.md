# PR review — `CVN-N018-EG-S08` — PR #35 — Benchmark of an agent that iterates

**Story**: `CVN-N018-EG-S08` · **PR**: #35 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EG-S08-iteration-plan.md`, revision 3, `PASSED` by session `cdedec33` · **Date**: 2027-01-01 · **Revision**: 5 (differential), after trial 2, before the merge · **Size**: 102 lines, ~2,000 tokens
**Reviewed base**: `d25d33996c524c6ed612d45b63ca94d6f5dd5ed6` · **Reviewed content**: commit `6d488b647d7d5bc78a41d934ae997dfd3b3cf8fa`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every world, effect and interval is invented.

**What is asked.** Trial 2 was launched once and read `accepted`. A `PASSED` here allows the merge of the whole PR. The merge freezes the experiment; the owner may then launch the run, once, from the merged commit.

**Previous reviews**: revision 1, session `7d715502`, `meeting#335`, `REJECTED`; revision 2, session `099eaf1c`, `meeting#338`, `REJECTED`; revision 3, session `c9fc36e1`, `meeting#341`, `REJECTED`; revision 4, session `26a15b90`, `meeting#342`, `PASSED` for trial 2 only, reviewed head `9dd3992ae6eb24b08e13f58bb7848051f11d3e79`, dossier digest `f0684479fd862af63ce407a115464d48e0fd5d7d09b278e5098eb5fb95eff42e`.

## 1. What changed since revision 4

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EG-S08.md` | +4/−0 | low | E1. Record of revision 4, of trial 2, of its cost and of the projection |

This dossier, rewritten, is left out of the inventory. **No code, test, prompt or dependency changed**: `git diff 9dd3992ae6eb24b08e13f58bb7848051f11d3e79 6d488b647d7d5bc78a41d934ae997dfd3b3cf8fa -- src tests pyproject.toml uv.lock` is empty.

## 2. Trial 2

Launched by the owner on 2027-01-01, from commit `0ece2877da6b4bedaf75c5c8744e026f9cfe799e`: the head of revision 4 plus its verdict block. The figures come from the trace that the owner gave. Nobody but the owner opens the records.

| Line of the trace | Value |
|---|---|
| Attempts | 27 assigned, started once and `completed`; no refusal, no interruption |
| `trial_counted`, 18 independent attempts | `found=4`, `not_found=14`; `no_evidence`, `unfinished`, `false_promotion` and `lost_call` at 0 |
| `trial_others_counted`, 9 attempts | `technical=0`, `no_evidence=0` |
| `costs_computed` | single 0.2044 for 6; independent 2.8685 for 18; agent 0.1920 for 3; no unknown bill |
| `measurement_ended` | 0.024604 USD; 18 texts, each below its reservation |
| `trial_read` | **`accepted`** |

- **The rule** (plan §3.6): accepted from 2 to 10 effects found, with at most 10 found or technical, and at most one technical failure among the nine others. Here: 4, 4 and 0.
- **The check of trial 1 passed on the real folder**: the command refuses any call otherwise.
- **Money.** Trial 2 cost 3.29 USD; both trials 6.06, for a ceiling of 10.
- **Projection of the run** (plan §3.8): `1.25 × [60 × (0.2044/6 + 2.8685/18 + 0.1920/3) + 0.20]` = 19.56 USD, for a ceiling of 50. The command computes it again from the exact records.
- **Trial 1 had 5 effects found, with the earlier prompt.** With so few worlds, 4 and 5 say nothing of a difference between the prompts.
- **The effects found by one call and by the agent are not printed**, and no choice rests on them. This trial does not compare the methods.

## 3. Departures from the plan

None is new since revision 4.

## 4. After the merge

1. The owner merges this PR, and no other one before the run. The id of the merged commit draws the 60 worlds: nobody knows them before.
2. On `main`, at this commit and with a clean tree, the owner launches `make m1b ARGS="run --key …"`, once. The command checks the commit, the accepted trial, the frozen content, the projection and the image before the first paid call.
3. An interruption is continued at the same commit, for the attempts that never started only.
4. The reading is one of `agent`, `independent_calls`, `single_call`, `unusable`. The owner then decides, and a second PR, documents only, records the result and closes the issue.

## 5. Tests and evidence

- **Whole suite, locally**, on the same code: 1,090 tests and 137 tests of the scripts. 99 broken rules out of 99 detected.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails for the missing evidence block (G3, G5).
- **CodeRabbit**: no remark on the corrections.
- As session `26a15b90` asks, the table of the ends of an attempt is described as 528 parameter evaluations.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.**
- The result will hold for these invented worlds, this model and these prompts. It will say nothing about real markets.
- Four effects found in 18 worlds: the methods have room to differ in the run, but the trial does not say if they will.

## 6. Critical excerpt

**E1** — the record of the Story.

```diff
diff --git a/documentation/stories/CVN-N018-EG-S08.md b/documentation/stories/CVN-N018-EG-S08.md
index 27c99a6..cf99fcc 100644
--- a/documentation/stories/CVN-N018-EG-S08.md
+++ b/documentation/stories/CVN-N018-EG-S08.md
@@ -42,3 +42,7 @@ Yes: a committee `pr_review` is required at PR time (G5).
 | PR review, revision 1 | `REJECTED`, session `7d715502`, `meeting#335`, six blockers. Two of them change the prompt and the reading of an answer, which trial 1 had frozen: trial 2, the last one, is needed |
 | PR review, revision 2, before trial 2 | `REJECTED`, session `099eaf1c`, `meeting#338`, five blockers, all corrected before any new payment. One changes the reading of a number in an answer, which trial 2 will freeze |
 | PR review, revision 3, before trial 2 | `REJECTED`, session `c9fc36e1`, `meeting#341`, one blocker, in the reader of the evidence only |
+| PR review, revision 4, before trial 2 | `PASSED`, session `26a15b90`, `meeting#342`. It allowed trial 2 only |
+| Trial 2, launched by the owner | 2027-01-01, commit `0ece287`: `accepted`. Independent calls: 4 found, 14 not found, out of 18. 27 attempts completed, no unknown bill, no lost evidence, no technical failure. It is the last trial: what it froze does not change any more |
+| Cost of trial 2 | 3.29 USD, measurement included: 0.2044 for 6 attempts of one call, 2.8685 for 18 of independent calls, 0.1920 for 3 of the agent. Both trials: 6.06 USD, for a ceiling of 10 |
+| Projection of the run | 19.56 USD, safety of 25% included, for a ceiling of 50. The command computes it again before the run |
```

Diff since revision 4: `git diff --no-ext-diff --no-color --full-index 9dd3992ae6eb24b08e13f58bb7848051f11d3e79 6d488b647d7d5bc78a41d934ae997dfd3b3cf8fa -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `292e7c52b3205dcef70aab9d156d296ea55ddfd3d57386575819bce955624feb`.
Full diff: `git diff --no-ext-diff --no-color --full-index d25d33996c524c6ed612d45b63ca94d6f5dd5ed6 6d488b647d7d5bc78a41d934ae997dfd3b3cf8fa -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `541ce57a3f728c95ceffd6f0e18ec23a4f1563b7e26a1450b1780bf6ae20f3c2`.

## 7. Question for the committee

1. Does trial 2 satisfy the plan, and is its reading right?
2. Is the code of the merge the one that revision 4 reviewed and that trial 2 used?
3. May the owner merge the PR, then launch the run once from the merged commit?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2027-01-02 · **Committee session**: `41985128` · **Meeting**: `meeting#344`

**Blockers**: none. The owner may merge, then launch the run once from the merged commit, before any other merge.

**Owner decision**:

**Waiver**:
