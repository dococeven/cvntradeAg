# PR review — `CVN-N018-EG-S08` — PR #35 — Benchmark of an agent that iterates

**Story**: `CVN-N018-EG-S08` · **PR**: #35 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EG-S08-iteration-plan.md`, revision 3, `PASSED` by session `cdedec33` · **Date**: 2027-01-01 · **Revision**: 4 (differential), before trial 2 · **Size**: 212 lines, ~3,200 tokens
**Reviewed base**: `d25d33996c524c6ed612d45b63ca94d6f5dd5ed6` · **Reviewed content**: commit `886079b27ec70dc0dced9086f3f046a15b36e5e0`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every world, effect and interval is invented.

**What is asked.** Trial 2 is the last one allowed. This review comes before it. A `PASSED` here says that trial 2 may be launched on this content. **It does not allow the merge**: after the trial, a short revision 5 gives its reading, and asks for the merge.

**Previous reviews**, all `REJECTED`: revision 1, session `7d715502`, `meeting#335`; revision 2, session `099eaf1c`, `meeting#338`; revision 3, session `c9fc36e1`, `meeting#341`, one blocker; dossier digest `041587eeccb329de0c2d3b1f8a3af51e2aff02efdffe7276caec35064d98af1a`, reviewed head `014b311459f5f5f591877023487da26b7d9683d4`. The last one closed four of the five earlier blockers and asked for no change in the frozen content.

| Finding of `c9fc36e1` | Treatment | Test |
|---|---|---|
| **B1.** A timeout can combine a call without a reply and a forbidden message | An unknown bill is refused to a record that holds a forbidden message (E1). Each of the two events ends an attempt at once | The six cases of the report, and their effect on the readings of the trial and of the run. Both positive controls are kept |
| The same family of defects | No other combination was found. One test now compares the reader with a table of what the bench can write, for 11 outcomes × answered or not × forbidden message or not × late or not, 2 codes and 3 methods: 528 records (E3) | `test_every_combination_of_ends_is_read_as_the_bench_can_write_it` |
| R1. Describe the check of trial 1 exactly | The docstring says that the bills are compared as published, rounded up to four decimals (E2). The budget uses the unrounded records, as before | None: a text |

## 1. What changed since revision 3

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EG-S08.md` | +1/−0 | low | Record of the third review |
| `src/cvntradeag/contribution.py` | +6/−1 | critical | E1 |
| `src/cvntradeag/m1b.py` | +2/−1 | low | E2. A docstring |
| `tests/test_contribution.py` | +45/−0 | control | E3 |
| `tests/test_m1b.py` | +6/−2 | control | E3. Trial 1 at equal bills |

This dossier, rewritten, is left out of the inventory. One case of a test is replaced (part 4).

**Maintenance delta** since revision 3: `production +8/−2 | tests +51/−2 | docs +1/−0 | files +0/−0 | dependencies +0/−0`.

**The frozen content is that of revision 3, byte for byte**: worlds, judge, prompt, reading of an answer, limits, model and parameters.

## 2. Trial 1 and trial 2

- **Trial 1** has used one of the two trials and 2.77 USD. It proves nothing under the new rules, and is not read again. Its figures in the code come from the trace that the owner gave; if the real folder does not match, the command stops with `first_trial_lost` before any call.
- **Trial 2** uses the same 18 visible worlds. It may start: 2.77 + 5 is below 10 USD. The budget is checked before each attempt.

## 3. Departures from the plan

None is new since revision 3.

## 4. Tests and evidence

- **Whole suite, locally**: 1,090 tests and 137 tests of the scripts.
- **Broken rules**: 99 changes made one at a time in a copy, one of them new. All 99 are detected: 97 in a run of the whole list, the two others run again after their test was completed.
- **A correction of revision 3.** Its dossier said that all 98 were detected. It was wrong: 96 were. I had read the list before its last two lines. Without the check of the records of trial 1, or of its assignment, every test still passed, because each loss that they tried also changed a bill. The code was right and has not changed. Two cases now keep the bills equal: another order of the assignment, and a reservation above the ceiling. The second one replaces a case that another check already refused.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails for the missing evidence block (G3, G5).
- **CodeRabbit**: no remark on the corrections.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.**
- The table of the new test is a second writing of the same rules, by the same author. It finds a case forgotten in the reader, not a wrong idea of the bench.
- It covers the end of an attempt. The order of the calls and trials before it is checked by the replay.

## 5. Critical excerpts

**E1** — the evidence.

```diff
diff --git a/src/cvntradeag/contribution.py b/src/cvntradeag/contribution.py
index c5f50d0..72c17b4 100644
--- a/src/cvntradeag/contribution.py
+++ b/src/cvntradeag/contribution.py
@@ -159,12 +159,17 @@ def _has_known_refusals(row: Row) -> bool:


 def _has_unknown_bill(batch: Mapping[str, Any], row: Row) -> bool:
-    """The last request has no reply. Everything else, that request included, passes the strict check of M0."""
+    """The last request has no reply. Everything else, that request included, passes the strict check of M0.
+
+    A call without a reply ends its attempt, and so does a forbidden message: no record holds both.
+    """
     record = row.record
     if record is None or record["cost"] is not None or row.outcome not in ("model_error", "timeout"):
         return False
     if not record["exchanges"] or record["exchanges"][-1]["reply"] is not None:
         return False
+    if any(code in CRITICAL for code in record["refusals"]):
+        return False
     *earlier, last = record["exchanges"]
     empty = {"model": batch["model"]["name"], "text": "", "input_tokens": 0, "output_tokens": 0}
     known = {
```

**E2** — the description of the check of trial 1.

```diff
diff --git a/src/cvntradeag/m1b.py b/src/cvntradeag/m1b.py
index c358269..807c88e 100644
--- a/src/cvntradeag/m1b.py
+++ b/src/cvntradeag/m1b.py
@@ -130,7 +130,8 @@ def _is_continuous(folder: Path, rows: Sequence[Row]) -> bool:
 def check_first_trial() -> None:
     """Nothing more is paid unless all its files are there: it used one trial of two, and a part of their budget.

-    It proves nothing else. Its format is that of its time, without the reason for the end of each reply.
+    Its bills are compared as they were published: for each method, rounded up to four decimals.
+    Its format is that of its time, without the reason for the end of each reply. It proves nothing else.
     """
     envelope = ROOT / "trial"
     try:
```

**E3** — the tests.

```diff
diff --git a/tests/test_contribution.py b/tests/test_contribution.py
index 52cc09e..9a75255 100644
--- a/tests/test_contribution.py
+++ b/tests/test_contribution.py
@@ -6,6 +6,7 @@ from collections.abc import Callable, Sequence
 from dataclasses import replace
 from decimal import Decimal
 from fractions import Fraction
+from itertools import product
 from typing import Any

 import pytest
@@ -213,6 +214,50 @@ def test_an_end_that_its_own_record_contradicts_is_no_evidence(outcome: str) ->
     assert read(row) == ("no_evidence", "no_evidence")


+ENDINGS = ["completed", "timeout", "model_error", "model_mismatch", "usage_over_reservation", "forbidden_request"]
+ENDINGS += ["invalid_output", "method_error", "container_error", "interrupted", "another"]
+
+
+def expect_state(outcome: str, answered: bool, forbidden: bool, late: bool) -> str:
+    """What the bench can write: one event ends an attempt, and only a deadline may take its name."""
+    if late != (outcome == "timeout") or (forbidden and not answered):
+        return "no_evidence"
+    if not answered:
+        return "unknown_bill" if outcome in ("timeout", "model_error") else "no_evidence"
+    if forbidden:
+        return "whole" if outcome in ("timeout", "forbidden_request") else "no_evidence"
+    possible = ("completed", "timeout", "invalid_output", "method_error", "container_error")
+    return "whole" if outcome in possible else "no_evidence"
+
+
+@pytest.mark.parametrize("method", METHODS)
+@pytest.mark.parametrize("code", ["order_refused", "type_refused"])
+def test_every_combination_of_ends_is_read_as_the_bench_can_write_it(method: str, code: str) -> None:
+    """Session `c9fc36e1`, B1: an unanswered call and a forbidden message were accepted together."""
+    for outcome, (answered, forbidden, late) in product(ENDINGS, product((True, False), repeat=3)):
+        row = attempt(BROAD, method, scripted(as_reply(LOST[0]) if answered else None))
+        ended = {"outcome": outcome, "seconds": 600.1 if late else 1.0, "refusals": [code] if forbidden else []}
+        result = read_attempt(BATCH, Row(row.attempt, outcome, {**(row.record or {}), **ended}), BROAD)
+        assert result.state == expect_state(outcome, answered, forbidden, late), (outcome, answered, forbidden, late)
+        assert (result.outcome == "no_evidence") == (result.state == "no_evidence")
+
+
+@pytest.mark.parametrize("method", METHODS)
+@pytest.mark.parametrize("code", ["order_refused", "type_refused"])
+def test_an_unanswered_call_with_a_forbidden_message_decides_nothing(method: str, code: str) -> None:
+    unanswered = attempt(BROAD, method, scripted(None))
+    alone = read_attempt(BATCH, spoil(unanswered, lambda record: None, "timeout"), BROAD)
+    assert (alone.state, alone.outcome, alone.counted) == ("unknown_bill", "unfinished", Decimal("0.88"))
+    both = read_attempt(BATCH, spoil(unanswered, lambda record: record.update(refusals=[code]), "timeout"), BROAD)
+    for results, read_results, reading in (
+        (make_trial(5, 0), read_trial, "undetermined"),
+        (make_run(**WINNING), read_all, "unusable"),
+    ):
+        place = next(n for n, one in enumerate(results) if one.method == method and one.outcome != "false_promotion")
+        assert read_results(results) != reading
+        assert read_results(change(results, place, state=both.state, outcome=both.outcome)) == reading
+
+
 def test_a_deadline_is_reached_by_every_timeout_and_by_nothing_else() -> None:
     won = attempt(BROAD, "single", scripted(as_reply(WON)))
     for outcome, seconds, state in (
diff --git a/tests/test_m1b.py b/tests/test_m1b.py
index 1d233c2..57d2cd7 100644
--- a/tests/test_m1b.py
+++ b/tests/test_m1b.py
@@ -357,8 +357,12 @@ LOSSES: dict[str, Callable[[Path], object]] = {
         envelope / "trial-1" / "batch.json", lambda batch: batch.update(commit="0" * 40)
     ),
     "another bill": lambda envelope: rewrite(envelope / "trial-1" / f"{LAST}.end.json", lower_bill),
-    "a total that is not that of its calls": lambda envelope: rewrite(
-        envelope / "trial-1" / f"{LAST}.end.json", lambda record: record["exchanges"][0].update(max_output_tokens=1)
+    "same bills, another order": lambda envelope: rewrite(
+        envelope / "trial-1" / "batch.json", lambda batch: batch["attempts"].reverse()
+    ),
+    "same bills, an impossible reservation": lambda envelope: rewrite(
+        envelope / "trial-1" / f"{LAST}.end.json",
+        lambda record: record["exchanges"][0].update(max_output_tokens=99_999),
     ),
     "measurement": lambda envelope: shutil.rmtree(envelope / "measurement-1"),
 }
```

Diff since revision 3: `git diff --no-ext-diff --no-color --full-index 014b311459f5f5f591877023487da26b7d9683d4 886079b27ec70dc0dced9086f3f046a15b36e5e0 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `d17dd9c16700ef4e31685910fdb5b5a9bf86344b48c0b499f4d0bbc2836da9eb`.
Full diff: `git diff --no-ext-diff --no-color --full-index d25d33996c524c6ed612d45b63ca94d6f5dd5ed6 886079b27ec70dc0dced9086f3f046a15b36e5e0 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `34f48d18dae83770b092a7e46a9b64904e3085d229354daf256bf4a32b664cec`.

## 6. Question for the committee

1. Is B1 of session `c9fc36e1` closed? Is the table of E3 that of the bench?
2. Does the correction weaken anything accepted earlier?
3. May the owner launch trial 2 on this content?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2027-01-01 · **Committee session**: `26a15b90` · **Meeting**: `meeting#342`

**Blockers**: none. The verdict allows trial 2, once. It allows neither the merge nor the run: revision 5 comes first.

**Owner decision**:

**Waiver**:
