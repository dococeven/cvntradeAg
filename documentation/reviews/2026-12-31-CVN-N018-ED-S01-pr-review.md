# PR review — `CVN-N018-ED-S01` — PR #31 — The registry and the one opening

**Story**: `CVN-N018-ED-S01` · **PR**: #31 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-ED-S01-registry-plan.md` · **Date**: 2026-12-31 · **Revision**: 4 (differential) · **Size**: 151 lines, ~2,100 tokens
**Reviewed base**: `a623894fbc05fe306b26d8ab405c013ceb1c6c5d` · **Reviewed content**: commit `cc2cf714d58ca6b900a18ee88aff659f12e6b226`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every value in the code and the tests is invented.

**Previous reviews**: revision 1, session `16ee26d8`, `meeting#315`; revision 2, session `48e65f57`, `meeting#316`; revision 3, session `60e94b2e`, `meeting#317`. All `REJECTED`. The last one closed B1 to B5 and found B6; dossier digest `6519627b40f7b90be325271f1aa5f7d209d19d9e285997b69b462efba5f353e3`, reviewed head `c1642c5bcaa7012d27269cd91bae098c91455e3b`.

| Finding of `60e94b2e` | Treatment (E1) | Test (E2) |
|---|---|---|
| **B6** A valid decimal can make the registry unreadable | Closed, as the review proposed. The comparison of a stored number no longer depends on the case of its exponent, the only part of `str` that the decimal context changes. The type, the value and the rest of the text are still checked | `test_a_number_is_read_back_whatever_the_decimal_context`: the four pairs of settings, with scientific notation in a refused effect, an admitted effect and the bounds. Each campaign goes from the reservation to its result, its opening, its confirmation and its closing. Eight malformed texts are still refused: spaces, a sign, a leading zero, an underscore, a full-width digit, an empty text, a word |

## 1. What changed since revision 3

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-ED-S01.md` | +1/−1 | low | Record of the third review |
| `src/cvntradeag/registry.py` | +2/−2 | critical | E1 |
| `tests/test_registry_integrity.py` | +27/−3 | control | E2 |

No control, assertion or validation is removed. The refusal of `1e+1` when the context writes `1E+1`, and the reverse, was the defect.

**Maintenance delta** since revision 3: `production +2/−2 | tests +27/−3 | docs +1/−1 | files +0/−0 | dependencies +0/−0`.

Everything else is unchanged since revision 3, and its accepted findings are inherited.

## 2. Tests and evidence

- **The counter-examples fail on revision 3.** E2 run on the code of revision 3: the two changes of setting fail, 58 tests pass. On the corrected code, all 60 pass.
- **What is written can be read**, one-shot, not committed. 260 campaigns with random numbers (up to 40 digits, exponents from −60 to 30) and unusual texts (NUL, lone surrogate, quotes, emoji), written and read under five decimal contexts: `capitals` 0 and 1, precision 1, narrow exponents, every trap on or off. 228 campaigns go from the request to the closing, and each verdict is the one that a second comparison gives. The other 32 are refused at the request, as they must be: their statement holds white space only.
- **Every field spoiled in turn**, as in revision 3, on the corrected code: 4,915 cases, the same 147 accepted, no error without a code.
- **Broken rules**: 129 changes made one at a time in a copy, the previous comparison included. The tests detect all 129; the unbroken copy passes.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass (run 52995112325). `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: no remark on the reviewed content.
- **Whole suite, locally**: 727 tests and 137 tests of the scripts.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.** Unchanged: a line that is false but coherent, with a chain made right again, is not detected (plan, §3.7; `SECURITY.md`; `CVN-N018-ED-S05`).

## 3. Departures from the plan

None since revision 3.

## 4. Critical excerpts

**E1** — every change of the code since revision 3.

```diff
diff --git a/src/cvntradeag/registry.py b/src/cvntradeag/registry.py
index b7405f9..6fe62d3 100644
--- a/src/cvntradeag/registry.py
+++ b/src/cvntradeag/registry.py
@@ -91,8 +91,8 @@ def _checked(hypothesis: Hypothesis) -> Hypothesis:


 def _decimal(text: Any) -> Decimal:
-    """As the registry writes it: `str` of the value, and nothing that `Decimal` would only tolerate."""
-    require(type(text) is str and str(Decimal(text)) == text, "number")
+    """As the registry writes it: `str` of the value. The case of an exponent, 1E+1 or 1e+1, depends on the context."""
+    require(type(text) is str and str(Decimal(text)).upper() == text.upper(), "number")
     return Decimal(text)
```

**E2** — every change of the tests since revision 3.

```diff
diff --git a/tests/test_registry_integrity.py b/tests/test_registry_integrity.py
index fa297e6..83a32ee 100644
--- a/tests/test_registry_integrity.py
+++ b/tests/test_registry_integrity.py
@@ -2,6 +2,7 @@

 import shutil
 import sqlite3
+from decimal import Decimal, localcontext
 from pathlib import Path
 from typing import Any

@@ -22,6 +23,7 @@ from cvntradeag.registry import (
     record_result,
     request_trial,
 )
+from cvntradeag.verdict import Evidence, Interval
 from tests.campaigns import (
     ID,
     PROMOTED,
@@ -119,9 +121,12 @@ INCOMPLETE = [
         )
     ),
     *(("requested", request_line("b", reasons=given)) for given in NOT_LISTS),
-    (
-        "requested",
-        request_line("b") | {"hypothesis": request_line("b")["hypothesis"] | {"expected_annual_excess": " 8"}},
+    *(
+        (
+            "requested",
+            request_line("b") | {"hypothesis": request_line("b")["hypothesis"] | {"expected_annual_excess": x}},
+        )
+        for x in (" 8", "8 ", "+8", "08", "0_8", "\uff18", "", "eight")
     ),
     ("requested", request_line("b", verdict="PROMOTE")),
     ("requested", REFUSED | {"verdict": None}),
@@ -214,6 +219,25 @@ def test_a_line_that_changed_its_number_stops_everything(approved: Path, name: s
             action()


+@pytest.mark.parametrize(("written", "read"), [(0, 0), (0, 1), (1, 0), (1, 1)])
+def test_a_number_is_read_back_whatever_the_decimal_context(approved: Path, written: int, read: int) -> None:
+    """`capitals` decides between 1E+1 and 1e+1. A debited trial must receive its result under both."""
+    exponents = Evidence(Interval(Decimal("3E+0"), Decimal("1E+1")), None)
+    open_campaign(CHARTER)
+    with localcontext(capitals=written):
+        assert ask("a", expected_annual_excess=Decimal("1E-8")).outcome == "refused"
+        assert ask("a", expected_annual_excess=Decimal("1E+1")).outcome == "reserved"
+    with localcontext(capitals=read):
+        assert record_result(ID, 1, exponents) == "PROMOTE"
+        authorize_opening(ID, (1,))
+        open_once(ID, lambda: b"dummy")
+    with localcontext(capitals=written):
+        assert record_confirmation(ID, 1, exponents) == "PROMOTE"
+        close_campaign(ID)
+    with localcontext(capitals=read), registry.held(ID) as campaign:
+        assert campaign.state.closed
+
+
 def test_the_registry_of_another_campaign_is_refused(approved: Path) -> None:
     open_campaign(CHARTER)
     shutil.copytree(registry.ROOT / ID, registry.ROOT / "other")
```

Differential diff: `git diff --no-ext-diff --no-color --full-index 59226776a06b74523e24f6867112f2005a517af5 cc2cf714d58ca6b900a18ee88aff659f12e6b226 -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-ED-S01-pr-review.md'`, SHA-256 of its output `da55f1bb3a7c58cd2c6bcb6bd79ea4b2252858515ea545b1e2a26a626b0d74b8`. Only this dossier is excluded: revision 3 of it is between the two commits.

## 5. Question for the committee

1. Is B6 closed: can a number that the registry wrote still be refused when it is read?
2. Are malformed texts still refused?
3. Do the closed findings B1 to B5 stay closed?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `8397ce88` · **Meeting**: `meeting#318`

**Blockers**: none

**Owner decision**:

**Waiver**:
