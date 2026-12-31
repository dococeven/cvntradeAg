# PR review — `CVN-N018-ED-S01` — PR #31 — The registry and the one opening

**Story**: `CVN-N018-ED-S01` · **PR**: #31 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-ED-S01-registry-plan.md` · **Date**: 2026-12-31 · **Revision**: 3 (differential) · **Size**: 281 lines, ~3,900 tokens
**Reviewed base**: `a623894fbc05fe306b26d8ab405c013ceb1c6c5d` · **Reviewed content**: commit `59226776a06b74523e24f6867112f2005a517af5`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every value in the code and the tests is invented.

**Previous reviews**: revision 1, session `16ee26d8`, `meeting#315`, `REJECTED` (B1 to B4). Revision 2, session `48e65f57`, `meeting#316`, `REJECTED`: B1, B2 and B4 closed, B3 partly, B5 new; dossier digest `21a333ad181d74b627ac3a368c24f910dd0eb4a02e405e7611f40c0a4e33d451`, reviewed head `4449976fc4351c0cd40500dcca91d6c6f690075c`.

| Finding of `48e65f57` | Treatment (E1) | Test (E2) |
|---|---|---|
| **B3** Stored evidence accepts invalid types | Closed. A stored trial number must be an exact integer, before any use: in `open_trial` (results and failures), `trial_to_confirm` and the batch of `opening_authorized`. The reasons and the bounds of an interval must be JSON lists. A number stored as text must be written as the registry writes it (`" 8"` is refused) | `true`, `1.0`, `"1"` and others as the trial of `judged`, `failed` and `confirmed`; ten wrong batches, with the source never called and a valid batch accepted as control; `{}`, `""`, null and `[null]` as reasons |
| **B5** A later closing can mask an access after a terminal failure | Closed. After `confirmation_failed`, a line that has seen another state of the access log is refused with `reconciliation_failed` | `test_a_closing_does_not_hide_an_access_after_a_failure`: the counter-example to its third step, for a failure before any opening and for one after an interrupted read (late `opening`, late `read`). `held` never yields. Control: the same history without the late access is accepted |

## 1. What changed since revision 2

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-ED-S01.md` | +1/−1 | low | Record of the second review |
| `src/cvntradeag/registry.py` | +20/−9 | critical | E1 |
| `tests/test_registry_integrity.py` | +59/−4 | control | E2 |

No control, assertion or validation is removed. `test_an_access_after_a_final_line_is_seen` is stricter: it also covers a closed campaign, and checks that reading alone is refused.

**Maintenance delta** since revision 2: `production +20/−9 | tests +59/−4 | docs +1/−1 | files +0/−0 | dependencies +0/−0`.

Everything else is unchanged since revision 2, and its accepted findings are inherited.

## 2. Tests and evidence

- **The counter-examples fail on revision 2.** E2 run on the code of revision 2: 7 fail, 49 pass. On the corrected code, all pass.
- **Every field spoiled in turn**, one-shot, not committed. Two whole campaigns, one confirmed and one failed: each field of each line of both files is deleted or replaced by 24 other values (null, booleans, integers, `1.0`, texts, lists, objects, names of verdicts and outcomes); each line is also removed or repeated. The hashes and the references to them are made right again, then the campaign is read. 4,915 cases:

| | Revision 2 | Revision 3 |
|---|---|---|
| Accepted | 183 | 147 |
| Error without a code | 0 | 0 |

  The 147 were read one by one. None has a wrong type or contradicts its own inputs. They are other valid values: a text for the statement or the justification, a valid code, an expected effect, an `MDE` or a bound that gives the same answer, a digest or a size of the read, another version of the judge (`CVN-N018-ED-S05`). The others are lines without effect on a trial (refused or repeated requests) or the last line, removed or repeated with a chain made right again: the limit of plan §3.7.
- **Broken rules**: 128 changes made one at a time in a copy, the new checks included. The tests detect all 128; the unbroken copy passes.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass (run 52991505359). `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: one remark on the reviewed content: a new committee review is needed before merging. This revision is that review. No remark on the code.
- **Whole suite, locally**: 723 tests and 137 tests of the scripts.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.** Unchanged: a line that is false but coherent, with a chain made right again, is not detected (plan, §3.7; `SECURITY.md`; `CVN-N018-ED-S05`).

## 3. Departures from the plan

None since revision 2. The recommendation of `48e65f57` on the version of the judge is already the obligation of `CVN-N018-ED-S02`.

## 4. Critical excerpts

**E1** — every change of the code since revision 2.

```diff
diff --git a/src/cvntradeag/registry.py b/src/cvntradeag/registry.py
index c64269c..b7405f9 100644
--- a/src/cvntradeag/registry.py
+++ b/src/cvntradeag/registry.py
@@ -15,7 +15,7 @@ from contextlib import contextmanager
 from dataclasses import dataclass, field, replace
 from decimal import Decimal
 from pathlib import Path
-from typing import Any
+from typing import Any, cast

 from cvntradeag import admission
 from cvntradeag.admission import PREREQUISITES, Reason, Screening, is_finite, refusal_reasons, require
@@ -91,13 +91,18 @@ def _checked(hypothesis: Hypothesis) -> Hypothesis:


 def _decimal(text: Any) -> Decimal:
-    require(type(text) is str, "number")
+    """As the registry writes it: `str` of the value, and nothing that `Decimal` would only tolerate."""
+    require(type(text) is str and str(Decimal(text)) == text, "number")
     return Decimal(text)


+def _list(value: Any) -> list[Any]:
+    require(type(value) is list, "list")
+    return cast("list[Any]", value)
+
+
 def _interval(bounds: Any) -> Interval:
-    require(type(bounds) is list, "interval")
-    lower, upper = bounds
+    lower, upper = _list(bounds)
     return Interval(_decimal(lower), _decimal(upper))


@@ -132,7 +137,7 @@ class State:

     def open_trial(self, number: int) -> Trial:
         trial = self.trials.get(number)
-        if trial is None or not trial.is_open:
+        if type(number) is not int or trial is None or not trial.is_open:  # 1.0 and true would find trial 1
             raise RegistryError("trial_not_open")
         return trial

@@ -146,7 +151,7 @@ class State:
         return decision

     def trial_to_confirm(self, number: int) -> Trial:
-        _refuse_if(number not in self.unconfirmed, "not_pending")
+        _refuse_if(type(number) is not int or number not in self.unconfirmed, "not_pending")
         return self.trials[number]

     def require_unopened(self) -> None:
@@ -158,7 +163,9 @@ class State:
         _refuse_if(self.closed, "campaign_closed")
         _refuse_if(content["access"] not in self.access, "reconciliation_failed")
         _refuse_if((self.charter is None) != (content["kind"] == "opened"), "campaign_incomplete")
-        self.seen = self.access.index(content["access"])
+        seen = self.access.index(content["access"])
+        _refuse_if(self.confirmation_failed and seen != self.seen, "reconciliation_failed")  # an access after a failure
+        self.seen = seen
         KINDS[content["kind"]](self, line)

     def _opened(self, line: Line) -> None:
@@ -167,7 +174,11 @@ class State:

     def _requested(self, line: Line) -> None:
         content = line.content
-        given, screened, reasons = content["hypothesis"], content["screening"], tuple(map(Reason, content["reasons"]))
+        given, screened, reasons = (
+            content["hypothesis"],
+            content["screening"],
+            tuple(map(Reason, _list(content["reasons"]))),
+        )
         effect = _decimal(given["expected_annual_excess"])
         hypothesis = _checked(Hypothesis(**{**given, "expected_annual_excess": effect}))
         mde = None if screened["mde"] is None else _decimal(screened["mde"])
@@ -198,7 +209,7 @@ class State:
         _refuse_if(any(trial.is_open for trial in self.trials.values()), "trial_open")
         _refuse_if(not 1 <= len(batch) <= self.rules().confirmation_slots or len(set(batch)) < len(batch), "batch")
         promoted = {number for number, trial in self.trials.items() if trial.verdict is Verdict.PROMOTE}
-        _refuse_if(not promoted.issuperset(batch), "batch")
+        _refuse_if(any(type(number) is not int for number in batch) or not promoted.issuperset(batch), "batch")
         self.authorization, self.unconfirmed = line.sha256, batch

     def _confirmed(self, line: Line) -> None:
```

**E2** — every change of the tests since revision 2.

```diff
diff --git a/tests/test_registry_integrity.py b/tests/test_registry_integrity.py
index 74ce2c3..fa297e6 100644
--- a/tests/test_registry_integrity.py
+++ b/tests/test_registry_integrity.py
@@ -91,6 +91,8 @@ REFUSED = request_line(
     reasons=["coverage"],
     verdict="INFEASIBLE",
 )
+FAILED = {"access": EMPTY, "trial": 1, "code": "interrupted"}
+NOT_LISTS: list[Any] = [{}, "", None, [None]]
 INCOMPLETE = [
     *(("requested", without(request_line("b"), name)) for name in request_line("b")),
     *(
@@ -116,11 +118,18 @@ INCOMPLETE = [
             request_line("b")["screening"] | {"mde": "9"},
         )
     ),
+    *(("requested", request_line("b", reasons=given)) for given in NOT_LISTS),
+    (
+        "requested",
+        request_line("b") | {"hypothesis": request_line("b")["hypothesis"] | {"expected_annual_excess": " 8"}},
+    ),
     ("requested", request_line("b", verdict="PROMOTE")),
     ("requested", REFUSED | {"verdict": None}),
     ("requested", REFUSED | {"reasons": ["causality"]}),
     ("requested", REFUSED | {"reasons": ["coverage", "causality"]}),
     *(("judged", without(DECIDED, name)) for name in DECIDED),
+    *(("judged", DECIDED | {"trial": given}) for given in (True, 1.0, "1", [1], None, 0)),
+    *(("failed", {"access": EMPTY, "trial": given, "code": "interrupted"}) for given in (True, 1.0, "1", None)),
     *(
         ("judged", DECIDED | {"evidence": given})
         for given in (
@@ -145,7 +154,12 @@ def test_a_line_without_all_its_evidence_stops_everything(campaign: str) -> None
     """Each line is right but for one thing. The first loop shows that the whole lines are accepted."""
     ask()
     shutil.copy(file(REGISTRY), file("copy"))
-    for kind, fields in (("requested", request_line("b")), ("requested", REFUSED), ("judged", DECIDED)):
+    for kind, fields in (
+        ("requested", request_line("b")),
+        ("requested", REFUSED),
+        ("judged", DECIDED),
+        ("failed", FAILED),
+    ):
         forge(REGISTRY, kind, **fields)
         assert ask("z").outcome == "reserved"
         shutil.copy(file("copy"), file(REGISTRY))
@@ -166,6 +180,7 @@ def test_a_line_without_all_its_evidence_stops_everything(campaign: str) -> None
         ("confirmed", without(DECIDED, "evidence")),
         ("confirmed", without(DECIDED, "excluded")),
         ("confirmed", DECIDED | {"verdict": "INFEASIBLE"}),
+        *(("confirmed", DECIDED | {"trial": given}) for given in (True, 1.0, "1", None)),
         ("confirmation_failed", {}),
         ("confirmation_failed", {"code": "The value was 87.5"}),
     ],
@@ -268,14 +283,54 @@ def test_an_opening_that_nobody_authorised_stops_everything(campaign: str) -> No
         raise AssertionError("the campaign was given")


-def test_an_access_after_a_final_line_is_seen(approved: Path) -> None:
+@pytest.mark.parametrize("closed", [False, True])
+def test_an_access_after_a_final_line_is_seen(approved: Path, closed: bool) -> None:
     authorized()
     with locked(file(REGISTRY)) as journal:
         authorization = journal.head
     record_confirmation_failure(ID, "cancelled")
-    forge(ACCESS_LOG, "opening", authorization=authorization)
-    with pytest.raises(RegistryError, match="reconciliation_failed"):
+    if closed:
         close_campaign(ID)
+    forge(ACCESS_LOG, "opening", authorization=authorization)
+    refused(lambda: close_campaign(ID), "reconciliation_failed")
+    with pytest.raises(RegistryError, match="^code=reconciliation_failed$"), registry.held(ID):
+        raise AssertionError("the campaign was given")
+
+
+@pytest.mark.parametrize("before", [0, 1])
+def test_a_closing_does_not_hide_an_access_after_a_failure(approved: Path, before: int) -> None:
+    """The closing line has seen the late access: only the failure shows that it came too late."""
+    authorized()
+    with locked(file(REGISTRY)) as journal:
+        accesses: list[tuple[str, dict[str, Any]]] = [("opening", {"authorization": journal.head}), ("read", READ)]
+    for kind, fields in accesses[:before]:
+        forge(ACCESS_LOG, kind, **fields)
+    record_confirmation_failure(ID, "cancelled")
+    shutil.copy(file(REGISTRY), file("copy"))
+    close_campaign(ID)  # without a late access, the same history is accepted
+    with registry.held(ID) as campaign:
+        assert campaign.state.closed
+    shutil.copy(file("copy"), file(REGISTRY))
+    for kind, fields in accesses[before:]:
+        forge(ACCESS_LOG, kind, **fields)
+        with locked(file(ACCESS_LOG)) as log:
+            late = log.head
+        forge(REGISTRY, "closed", access=late)
+        with pytest.raises(RegistryError, match="^code=reconciliation_failed$"), registry.held(ID):
+            raise AssertionError("the campaign was given")
+        shutil.copy(file("copy"), file(REGISTRY))
+
+
+@pytest.mark.parametrize("trials", [[True], [1.0], ["1"], "1", {"1": 1}, 1, None, [2], [1, 1], []])
+def test_a_batch_that_is_not_a_list_of_promoted_trials_opens_nothing(campaign: str, trials: Any) -> None:
+    promote()
+    shutil.copy(file(REGISTRY), file("copy"))
+    forge(REGISTRY, "opening_authorized", access=EMPTY, trials=trials)
+    refused(lambda: open_once(ID, unreachable), "journal_corrupt")
+    assert lines(ACCESS_LOG) == []
+    shutil.copy(file("copy"), file(REGISTRY))
+    forge(REGISTRY, "opening_authorized", access=EMPTY, trials=[1])
+    assert open_once(ID, lambda: b"dummy") == b"dummy"


 def test_an_access_log_put_back_to_an_older_state_is_seen(approved: Path, tmp_path: Path) -> None:
```

Differential diff: `git diff --no-ext-diff --no-color --full-index c96a7e96c85533b36090ee7e9e154eca6c5d2926 59226776a06b74523e24f6867112f2005a517af5 -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-ED-S01-pr-review.md'`, SHA-256 of its output `8238a6775de2f8e0545f382c238c34279a72269976f6db04e09bd0c3e9347446`. Only this dossier is excluded: revision 2 of it is between the two commits.

## 5. Question for the committee

1. Is B3 closed: can a stored value of the wrong type still lead to a debit, a verdict, an opening or a closing?
2. Is B5 closed, for a failure before any opening and after an interrupted read?
3. Do the ordinary paths accepted by the previous review keep their behaviour?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-31 · **Committee session**: `60e94b2e` · **Meeting**: `meeting#317`

**Blockers**: B6, a valid decimal can make the registry unreadable

**Owner decision**:

**Waiver**:
