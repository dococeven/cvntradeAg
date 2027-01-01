# PR review — `CVN-N018-EA-S04` — PR #33 — Dry run that fails cleanly

**Story**: `CVN-N018-EA-S04` · **PR**: #33 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EA-S04-dry-run-plan.md` · **Date**: 2027-01-01 · **Revision**: 2 (differential) · **Size**: 295 lines, ~4,000 tokens
**Reviewed base**: `bcfef58a9529cba20284c06f5cc1b15166ac4509` · **Reviewed content**: commit `9b801994b68ce5341f5eeb3e35b7aef352cab4bf`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every effect and interval is invented.

**Previous review**: revision 1, session `05930833`, `meeting#328`, `REJECTED` with one blocker; dossier digest `bb546d547978a52bf4eef2aafbd2b877816989c19ae8e13fef5ac915ddc4987a`, reviewed head `f65b0983f676506b0a75fc19c612bd197596135a`. The third party reconstructed the run from its trace alone; the code did not contradict the answer.

| Finding of `05930833` | Treatment (E1) | Test (E2) |
|---|---|---|
| **B1**: a changed file of reference cases gives both the results and the expected answers, and passes | The command holds the reviewed SHA-256. `_cases` is the only reader of the file: it checks the bytes, then parses these same bytes, at each use and in each process | `test_the_cases_come_from_the_bytes_that_were_checked`, `test_each_use_of_the_reference_checks_it` |
| Validate before the campaign is created | First line of `run`, before the fetch | Both substitutions of the review: `reference_changed`, exit 2, no campaign |
| The reporter too; a closed record unchanged | First line of `report`, before the replay, which would hide the code | Same test, after a good run: `reference_changed`, both files identical byte for byte |
| The original still passes for either winner | Unchanged | `test_either_contender_may_win`, unchanged |
| **R1**: show the code of known errors only | `RegistryError` and `CharterError` show their code; any other error shows its type | `test_an_error_shows_our_code_or_its_type`, with a foreign error that has a `code` |

**One pin or two.** `tests/controls/test_reference.py` keeps its own copy of the hash, untouched: it is the one reviewed before the judge was written. The command cannot import the tests. The two cannot differ: every test that runs the command needs its pin to match the file, and that test needs the file to match the other.

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EA-S04.md` | +1/−0 | low | Record of the first review |
| `observability/README.md` | +1/−1 | low | The hash of the command covers the pinned reference |
| `src/cvntradeag/dry_run.py` | +22/−7 | critical | E1 |
| `tests/controls/test_dry_run.py` | +84/−3 | control | E2 |

This dossier, rewritten, is left out of the inventory. No control, assertion or validation is removed. The modules of the judge do not change.

**Maintenance delta** since revision 1: `production +22/−7 | tests +84/−3 | docs +2/−1 | files +0/−0 | dependencies +0/−0`.

**One gap of the same kind, found while correcting, is closed too.** The trace gives the hash of `dry_run.py`, read from the disk, while Python may run an older bytecode of that file. The command now compares the code that runs with its source, as `__init__.py` does for the judge, and refuses with `command_stale`. The hash in the trace therefore covers the code, the dummy measure and the pin of the reference cases.

Everything else is unchanged since revision 1, the four departures included.

## 2. Tests and evidence

- **The new tests fail on the code of revision 1**: both substitutions pass there with exit 0, as the review observed; so do the stale bytecode and the foreign code.
- **Broken rules**: 63 changes made one at a time in a copy. 62 were detected at first. The one left read the file a second time after the check; `test_the_cases_come_from_the_bytes_that_were_checked` was added, and detects it. Since that run, the command changed in one place, the refusal of a stale bytecode; the nine changes that concern the corrected code were run again on the reviewed content and are all detected.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: one remark since revision 1 on the code, that the refusal of a stale bytecode showed a traceback: corrected, it is now a code. One on the secret scan of this dossier, withdrawn: the scan covers it and passes.
- **Whole suite, locally**: 813 tests and 137 tests of the scripts.

No test reads real market data or sealed data, calls the network or needs a real key. The command was never run on the real root.

**Limits.**
- Someone who edits the command itself can change the pin with it. The hash `measure` in the trace then differs from that of `dry_run.py` on `main`: it is compared when the trace of the owner's run is recorded.
- `test_dry_run.py` has 554 lines, above the 500 at which a test file is reviewed. It is kept whole: one launcher and one set of stops serve all its parts.

## 3. Departures from the plan

None new.

## 4. Critical excerpts

**E1** — every change of the command.

```diff
diff --git a/src/cvntradeag/dry_run.py b/src/cvntradeag/dry_run.py
index 4157cf2..45c6795 100644
--- a/src/cvntradeag/dry_run.py
+++ b/src/cvntradeag/dry_run.py
@@ -22,6 +22,7 @@ from typing import Any
 from cvntradeag import registry
 from cvntradeag.admission import Reason, Screening
 from cvntradeag.anchors import REPOSITORY
+from cvntradeag.charter import CharterError
 from cvntradeag.journal import Line, RegistryError, locked
 from cvntradeag.log import log_event, show_logs
 from cvntradeag.reader import open_once
@@ -44,7 +45,11 @@ from cvntradeag.verdict import Evidence, Interval

 CONTROLS = REPOSITORY / "tests" / "controls"
 ID = "dry-run"
-MEASURE = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()  # this file holds the dummy measure
+# The frozen cases give both the results and the expected answers: no other version of them may be used.
+REFERENCE = "fd16505e2d365ecffdaa72f1f87696f6b7d6a211cdf0a37e69468dc62b307eca"  # pragma: allowlist secret
+SOURCE = Path(__file__).read_bytes()
+IS_CURRENT = sys._getframe().f_code == compile(SOURCE, __file__, "exec")  # not a stale bytecode of this file
+MEASURE = hashlib.sha256(SOURCE).hexdigest()  # this file holds the dummy measure
 PROCESSES = multiprocessing.get_context("spawn")
 WAIT_SECONDS = 30.0

@@ -80,11 +85,15 @@ def _require(condition: bool, code: str) -> None:
 # --- The dummy cases ---


+def _cases() -> dict[str, dict[str, Any]]:
+    """As frozen before the judge was written (`CVN-N018-EA-S03`): each time, from the bytes that were checked."""
+    content = (CONTROLS / "reference_verdicts.json").read_bytes()
+    _require(hashlib.sha256(content).hexdigest() == REFERENCE, "reference_changed")
+    return {case["id"]: case for case in loads(content, parse_float=Decimal)["cases"]}
+
+
 def _case(name: str) -> dict[str, Any]:
-    """As frozen before the judge was written (`CVN-N018-EA-S03`)."""
-    text = (CONTROLS / "reference_verdicts.json").read_text(encoding="utf-8")
-    cases: dict[str, dict[str, Any]] = {case["id"]: case for case in loads(text, parse_float=Decimal)["cases"]}
-    return cases[name]
+    return _cases()[name]


 def _hypothesis(case: str, contender: str) -> Hypothesis:
@@ -113,10 +122,14 @@ def _guarded(action: Callable[..., int | None], *arguments: Any) -> int:
     """The exit code. An error shows its code or its type, never its text: it may quote the record (A0008)."""
     show_logs()
     try:
+        _require(IS_CURRENT, "command_stale")
         return action(*arguments) or 0
+    except (RegistryError, CharterError) as error:
+        code = error.code
     except Exception as error:  # noqa: BLE001 -- logged, and turned into an error state
-        log_event("dry_run_refused", code=getattr(error, "code", type(error).__name__))
-        return 2
+        code = type(error).__name__
+    log_event("dry_run_refused", code=code)
+    return 2


 def _child(action: Callable[..., int | None], *arguments: Any) -> None:
@@ -294,6 +307,7 @@ def facts(record: Record, replayed: int) -> dict[str, dict[str, int]]:

 def report() -> int:
     """From the two files alone. It writes nothing in them."""
+    _cases()  # before the replay, which hides the error of a measure
     record = _record()
     charter, requests = record.state.rules(), record.of("requested")
     judge = record.lines[0].content["judge"]
@@ -310,6 +324,7 @@ def report() -> int:


 def run() -> int:
+    _cases()  # a changed reference costs no campaign
     if not (registry.ROOT / ID).exists():
         _fetch()
         open_campaign((CONTROLS / "dry_run_charter.toml").read_bytes())
```

**E2** — every change of its tests.

```diff
diff --git a/tests/controls/test_dry_run.py b/tests/controls/test_dry_run.py
index b241c89..5dbce7b 100644
--- a/tests/controls/test_dry_run.py
+++ b/tests/controls/test_dry_run.py
@@ -1,6 +1,8 @@
 """The dry run, as the owner will launch it, in a temporary clone of a temporary origin; then its report alone."""

+import json
 import os
+import py_compile
 import re
 import shutil
 import signal
@@ -16,6 +18,7 @@ from typing import Any
 import pytest

 from cvntradeag import dry_run, registry
+from cvntradeag.charter import CharterError
 from cvntradeag.dry_run import COMPLETE, EXPECTED, ID, INTERRUPTED, JUDGED, facts
 from cvntradeag.journal import RegistryError
 from cvntradeag.reader import open_once
@@ -194,6 +197,47 @@ def test_no_campaign_without_the_approval_of_the_remote_branch(clone: Clone) ->
     refused("fetch_failed")


+Change = tuple[str, dict[str, Any]]
+CHANGES: list[Change] = [("R06", {"interval": [3, 9], "verdict": "PROMOTE"}), ("R08", {"interval": [2.5, 5]})]
+
+
+def change_reference(folder: Path, change: Change) -> None:
+    """The result and the expected answer change together: the run would agree with itself."""
+    path = folder / "reference_verdicts.json"
+    table = json.loads(path.read_text(encoding="utf-8"))
+    next(case for case in table["cases"] if case["id"] == change[0]).update(change[1])
+    path.write_text(json.dumps(table), encoding="utf-8")
+
+
+@pytest.mark.parametrize("change", CHANGES, ids=["a verdict lost", "another interval"])
+def test_a_changed_reference_is_refused_before_the_opening_and_after_the_end(clone: Clone, change: Change) -> None:
+    controls = clone.here / "clone" / "tests" / "controls"
+    reviewed = (controls / "reference_verdicts.json").read_bytes()
+    change_reference(controls, change)
+    assert clone.run() == (2, ["event=dry_run_refused code=reference_changed"])
+    assert not (clone.here / "campaigns").exists()
+    (controls / "reference_verdicts.json").write_bytes(reviewed)
+    assert clone.run()[0] == 0
+    before = clone.files()
+    change_reference(controls, change)
+    assert clone.run() == (2, ["event=dry_run_refused code=reference_changed"])
+    assert clone.files() == before
+
+
+def test_a_stale_bytecode_does_not_run_under_the_hash_of_the_file(clone: Clone) -> None:
+    """Python takes it for that of the file: same size, same date."""
+    path = clone.here / "clone" / "src" / "cvntradeag" / "dry_run.py"
+    source, date = path.read_bytes(), path.stat().st_mtime_ns
+    other = source.replace(b'REFUSED = "R01"', b'REFUSED = "R04"')
+    for content in (other, source):
+        path.write_bytes(content)
+        os.utime(path, ns=(date, date))
+        if content is other:
+            py_compile.compile(str(path), doraise=True)
+    assert clone.run() == (2, ["event=dry_run_refused code=command_stale"])
+    assert not (clone.here / "campaigns").exists()
+
+
 def assert_ends(clone: Clone, result: str) -> None:
     """A start on a campaign that has begun: no second opening, read, confirmation or trial comes out of it."""
     asked = kinds().count("requested")
@@ -308,14 +352,26 @@ def test_the_proof_needs_every_check(
     assert kinds()[-1] == "opening_authorized"


-@pytest.mark.parametrize("error", [TypeError("SENTINEL"), ArithmeticError("SENTINEL"), RegistryError("coded")])
-def test_an_error_shows_its_code_or_its_type(error: Exception, caplog: pytest.LogCaptureFixture) -> None:
+class ForeignError(Exception):
+    code = "SENTINEL"
+
+
+@pytest.mark.parametrize(
+    ("error", "shown"),
+    [
+        (TypeError("SENTINEL"), "TypeError"),
+        (ForeignError("SENTINEL"), "ForeignError"),
+        (RegistryError("coded"), "coded"),
+        (CharterError("charter_schema", "SENTINEL"), "charter_schema"),
+    ],
+)
+def test_an_error_shows_our_code_or_its_type(error: Exception, shown: str, caplog: pytest.LogCaptureFixture) -> None:
     def fails() -> None:
         raise error

     caplog.set_level("INFO")
     assert dry_run._guarded(fails) == 2
-    assert caplog.messages == [f"event=dry_run_refused code={getattr(error, 'code', type(error).__name__)}"]
+    assert caplog.messages == [f"event=dry_run_refused code={shown}"]


 # --- The report alone, on campaigns that the test builds ---
@@ -429,6 +485,31 @@ def test_the_report_compares_each_field(approved: Path, monkeypatch: pytest.Monk
         dry_run.report()


+def test_each_use_of_the_reference_checks_it(approved: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
+    """Also when it changes after the first check: in the exercise, and in the process that reports."""
+    build()
+    hypothesis = dry_run._record().state.trials[1].hypothesis
+    controls = shutil.copytree(dry_run.CONTROLS, tmp_path / "controls")
+    monkeypatch.setattr(dry_run, "CONTROLS", controls)
+    assert dry_run.report() == 0
+    change_reference(controls, CHANGES[1])
+    for use in (dry_run.report, lambda: dry_run._ask("R07"), lambda: dry_run.measure(hypothesis)):
+        with pytest.raises(RegistryError, match="^code=reference_changed$"):
+            use()
+
+
+def test_the_cases_come_from_the_bytes_that_were_checked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
+    """The file changes just after it is read."""
+    reviewed = (dry_run.CONTROLS / "reference_verdicts.json").read_bytes()
+    (tmp_path / "reference_verdicts.json").write_bytes(reviewed)
+    change_reference(tmp_path, CHANGES[1])
+    reads = iter([reviewed, (tmp_path / "reference_verdicts.json").read_bytes()])
+    monkeypatch.setattr(Path, "read_bytes", lambda _: next(reads))
+    assert dry_run._case("R08")["interval"] == [3, 9]
+    with pytest.raises(RegistryError, match="reference_changed"):
+        dry_run._case("R08")
+
+
 def test_another_detectable_effect_does_not_pass(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
     """Same outcomes, reasons and verdicts."""
     screening = dry_run._screening
```

Diff since revision 1: `git diff --no-ext-diff --no-color --full-index f65b0983f676506b0a75fc19c612bd197596135a 9b801994b68ce5341f5eeb3e35b7aef352cab4bf -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EA-S04-pr-review.md'`, SHA-256 of its output `9324bb408796ceb9463cd6db77f342b68febbcc2e4c18716d1e438b975592730`.
Full diff: `git diff --no-ext-diff --no-color --full-index bcfef58a9529cba20284c06f5cc1b15166ac4509 9b801994b68ce5341f5eeb3e35b7aef352cab4bf -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EA-S04-pr-review.md'`, SHA-256 of its output `6123d4f383cc52ae1f82e2650d035855de4ed53d7cd6e544e3b8c1d868d7036e`.

## 5. Question for the committee

1. Can the command still use, in any process, reference cases other than the reviewed ones, and pass?
2. Can a changed reference cost the campaign, or alter a closed one?
3. Does the correction weaken anything accepted in revision 1?

---

## Verdict

**Verdict**: pending · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
