# PR review — `CVN-N018-EA-S04` — PR #33 — Dry run that fails cleanly

**Story**: `CVN-N018-EA-S04` · **PR**: #33 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EA-S04-dry-run-plan.md` · **Date**: 2027-01-01 · **Revision**: 3 (differential) · **Size**: 161 lines, ~2,300 tokens
**Reviewed base**: `bcfef58a9529cba20284c06f5cc1b15166ac4509` · **Reviewed content**: commit `1d8b30108d54cc210df50e0382b999d240b7e708`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every effect and interval is invented.

**Previous review**: revision 2, session `41a009f4`, `meeting#329`, `REJECTED` with one blocker; dossier digest `fb536c5d1d02f097aa3691fac761e395488fd3e210629dfc2e434dd97824a2f1`, reviewed head `dc2a8266322af5fb79ccd8b83de867d39ecd7b39`. It found no path where unreviewed cases pass, and no regression.

| Finding of `41a009f4` | Treatment (E1) | Test (E2) |
|---|---|---|
| **B1**, what remained: a reference changed after the first check and before the opening spends the campaign | `run` reads the charter, then checks the reference again after the fetch, immediately before `open_campaign`. This is the end of the preflight | `test_a_reference_that_changes_around_the_fetch_costs_no_campaign`: both substitutions, made at the entry of the fetch and just after it. Exit 2, no campaign folder; once the file is restored, the first launch passes |
| Keep the initial check | Kept. Since the second one, it protects an interrupted campaign: a changed reference is refused before the recovery writes anything | `test_a_changed_reference_leaves_an_interrupted_campaign_as_it_is` |
| Keep the checks at every use | Unchanged | Unchanged |

## 1. What changed since revision 2

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EA-S04.md` | +1/−1 | low | Record of the second review |
| `src/cvntradeag/dry_run.py` | +4/−2 | critical | E1 |
| `tests/controls/test_dry_run.py` | +31/−5 | control | E2 |

This dossier, rewritten, is left out of the inventory. No control, assertion or validation is removed. The modules of the judge do not change.

**Maintenance delta** since revision 2: `production +4/−2 | tests +31/−5 | docs +1/−1 | files +0/−0 | dependencies +0/−0`.

The wait for a held command, used by two tests now, moves into one method of the launcher.

Everything else is unchanged since revision 2, the four departures included.

## 2. Tests and evidence

- **The new test of the fetch fails on the code of revision 2**, in its four cases: the campaign is opened there.
- **Broken rules**: 65 changes made one at a time in a copy, all run again on the reviewed content: the 63 of revision 2, the second check removed, and the second check moved before the fetch. All are detected, without a timeout.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: no open remark. Its check is marked as skipped on the last commit: it did not review this correction.
- **Whole suite, locally**: 818 tests and 137 tests of the scripts.

No test reads real market data or sealed data, calls the network or needs a real key. The command was never run on the real root.

**Limits.**
- Someone who edits the command itself can change the pin with it. The hash `measure` in the trace then differs from that of `dry_run.py` on `main`: it is compared when the trace of the owner's run is recorded.
- After the last check, a change of the reference during the exercise still ends in a failed campaign, as the review accepted. So does an edit of the command or of a module of the judge while the campaign runs: the recorded hashes no longer match, and the campaign is spent. The owner edits nothing during the run, which takes seconds.
- `test_dry_run.py` has 579 lines, above the 500 at which a test file is reviewed. It is kept whole: one launcher and one set of stops serve all its parts.

## 3. Departures from the plan

None new.

## 4. Critical excerpts

**E1** — every change of the command.

```diff
diff --git a/src/cvntradeag/dry_run.py b/src/cvntradeag/dry_run.py
index 45c6795..20d0518 100644
--- a/src/cvntradeag/dry_run.py
+++ b/src/cvntradeag/dry_run.py
@@ -324,10 +324,12 @@ def report() -> int:


 def run() -> int:
-    _cases()  # a changed reference costs no campaign
+    _cases()  # before any step, the recovery included
     if not (registry.ROOT / ID).exists():
         _fetch()
-        open_campaign((CONTROLS / "dry_run_charter.toml").read_bytes())
+        charter = (CONTROLS / "dry_run_charter.toml").read_bytes()
+        _cases()  # again: the fetch takes time, and the opening cannot be undone
+        open_campaign(charter)
         _research()
         _confirmation()
         close_campaign(ID)
```

**E2** — every change of its tests.

```diff
diff --git a/tests/controls/test_dry_run.py b/tests/controls/test_dry_run.py
index 5dbce7b..f03ab55 100644
--- a/tests/controls/test_dry_run.py
+++ b/tests/controls/test_dry_run.py
@@ -103,6 +103,14 @@ class Clone:
             command, cwd=self.here / "clone", env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
         )

+    def hold(self, *stop: object) -> subprocess.Popen[str]:
+        """Returns once the command waits at the stop."""
+        process, deadline = self.start(*stop, "hold"), time.monotonic() + 30
+        while not (self.here / "held").exists():
+            assert time.monotonic() < deadline
+            time.sleep(0.01)
+        return process
+
     def end(self, process: subprocess.Popen[str]) -> tuple[int, list[str]]:
         """The exit code and the trace, where nothing else than the listed events and fields may be."""
         printed, trace = process.communicate(timeout=60)
@@ -224,6 +232,28 @@ def test_a_changed_reference_is_refused_before_the_opening_and_after_the_end(clo
     assert clone.files() == before


+@pytest.mark.parametrize("side", ["before", "after"])
+@pytest.mark.parametrize("change", CHANGES, ids=["a verdict lost", "another interval"])
+def test_a_reference_that_changes_around_the_fetch_costs_no_campaign(clone: Clone, change: Change, side: str) -> None:
+    controls = clone.here / "clone" / "tests" / "controls"
+    reviewed = (controls / "reference_verdicts.json").read_bytes()
+    command = clone.hold("_fetch", 1, side)
+    change_reference(controls, change)
+    (clone.here / "go").touch()
+    assert clone.end(command) == (2, ["event=dry_run_refused code=reference_changed"])
+    assert not (clone.here / "campaigns").exists()
+    (controls / "reference_verdicts.json").write_bytes(reviewed)
+    assert clone.run()[0] == 0
+
+
+def test_a_changed_reference_leaves_an_interrupted_campaign_as_it_is(clone: Clone) -> None:
+    assert clone.run("record_result", 1, "before", "kill")[0] < 0
+    before = clone.files()
+    change_reference(clone.here / "clone" / "tests" / "controls", CHANGES[0])
+    assert clone.run() == (2, ["event=dry_run_refused code=reference_changed"])
+    assert clone.files() == before
+
+
 def test_a_stale_bytecode_does_not_run_under_the_hash_of_the_file(clone: Clone) -> None:
     """Python takes it for that of the file: same size, same date."""
     path = clone.here / "clone" / "src" / "cvntradeag" / "dry_run.py"
@@ -258,11 +288,7 @@ def test_a_command_that_is_killed_is_not_resumed(clone: Clone, stop: Stop, resul

 @pytest.mark.parametrize(("stop", "result"), STOPS)
 def test_a_second_command_never_makes_a_false_success(clone: Clone, stop: Stop, result: str) -> None:
-    first = clone.start(*stop, "hold")
-    deadline = time.monotonic() + 30
-    while not (clone.here / "held").exists():
-        assert time.monotonic() < deadline
-        time.sleep(0.01)
+    first = clone.hold(*stop)
     assert_ends(clone, result)
     (clone.here / "go").touch()
     assert clone.end(first)[0] == 2
```

Diff since revision 2: `git diff --no-ext-diff --no-color --full-index dc2a8266322af5fb79ccd8b83de867d39ecd7b39 1d8b30108d54cc210df50e0382b999d240b7e708 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EA-S04-pr-review.md'`, SHA-256 of its output `a3510eeccd7cd3b03c64bf901c04912f80c1cac0af7b2e57a7bc480337bfe8cc`.
Full diff: `git diff --no-ext-diff --no-color --full-index bcfef58a9529cba20284c06f5cc1b15166ac4509 1d8b30108d54cc210df50e0382b999d240b7e708 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EA-S04-pr-review.md'`, SHA-256 of its output `b5f513364afa496f94f9c90ca9b77509d59b7505a5ec8ee96b03c6967cb0a890`.

## 5. Question for the committee

1. Can a reference changed before the opening still cost the campaign?
2. Does the correction weaken anything accepted in revisions 1 and 2?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2027-01-01 · **Committee session**: `8a0360cc` · **Meeting**: `meeting#330`

**Blockers**: none

**Owner decision**:

**Waiver**:
