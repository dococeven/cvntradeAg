# PR review — `CVN-N018-ED-S02` — PR #32 — Replay of the recorded decisions

**Story**: `CVN-N018-ED-S02` · **PR**: #32 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-ED-S02-replay-plan.md` · **Date**: 2026-12-31 · **Revision**: 2 (differential) · **Size**: 319 lines, ~4,200 tokens
**Reviewed base**: `11ed9037344ce91c4db42559b390a4479bb9eac4` · **Reviewed content**: commit `f4b3667a8326fa1f86819671ab6e6a259a13c8da`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every value in the code and the tests is invented.
>
> **Size.** The token budget of a differential revision is 4,000. The boundary of the version is given whole, with every change of its tests.

**Previous review**: revision 1, session `6fa5997f`, `meeting#322`, `REJECTED` with one blocker; dossier digest `0bc9de28b7950773fd1ae6997689c4317ffed455af564b8a73fb45bf01fbb7fb`, reviewed head `fa7cadafb0fd4e47f597aa2c4731c75a6ac11603`.

| Finding of `6fa5997f` | Treatment (E1) | Test (E3) |
|---|---|---|
| **B1**, case A: a module changed on the disk, then imported late, gives other rules under the original version | The eight modules are read once, when the package is imported, before any of them can run. The version is the hash of these bytes, and these bytes are what is compiled and run | `test_a_module_changed_before_its_import_…`: the original rule applies, `metric_not_reproduced`. A new process, which reads the changed file, gets `judge_changed` without a measure |
| **B1**, case B: a stale bytecode gives other rules under the original version | The modules of the judge never use the bytecode cache of Python: it is neither read nor written for them | `test_a_stale_bytecode_…`: the bytecode is made stale on purpose, with fixed times, and the test checks that Python alone would run it. The original rule applies |

The refusal of a judge that is legitimately different, in either file, the success at the exact limit and the strict verdict keep their tests, unchanged. The tolerance does not change.

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/process/COMMITTEE_CONTEXT.md` | +1/−1 | control | One sentence, in part 2 of the review file |
| `documentation/stories/CVN-N018-ED-S02.md` | +2/−1 | low | Record of the first review |
| `src/cvntradeag/__init__.py` | +38/−1 | critical | E1 |
| `src/cvntradeag/journal.py` | +3/−2 | critical | E2: the computation of the version moves to `__init__.py` |
| `tests/test_imports.py` | +1/−1 | control | E2: where `MODULES` is imported from |
| `tests/test_replay.py` | +102/−21 | control | E3 |

This dossier, rewritten, is left out of the inventory.

No control, assertion or validation is removed. In `tests/test_replay.py`, the test of another tolerance now measures 3.0000015 for a recorded 3, the case of the review, instead of an empty result: it fails more precisely.

**Maintenance delta** since revision 1: `production +41/−3 | tests +103/−22 | docs +3/−2 | files +0/−0 | dependencies +0/−0`.

Two gaps of the same kind, found while correcting, are closed too:
- **The loader itself.** `__init__.py` is the one file still run from the cache of Python. It compares the code that runs with its own source and stops with `judge_stale` if they differ. Its source is part of the version.
- **The limits between modules.** The old version was the hash of the modules put end to end: a line moved from the end of one to the start of the next did not change it. It now covers the name and the bytes of each.

Everything else is unchanged since revision 1.

## 2. Tests and evidence

- **The counter-examples fail on revision 1.** The two tests of B1, run on its code: both replays succeed with one trial, as the review observed. On the corrected code, both stop with `metric_not_reproduced`.
- **Broken rules**: 161 changes made one at a time in a copy, 32 of them for this Story. Seven are new and concern E1: the loader left out or put last, the file read again at import, the cache used again, the modules put end to end, the loader left out of the version, its own check removed. The tests detect all 161; the unbroken copy passes. This run was made on commit `ce9d4a6`; the reviewed content adds only a stricter assertion in one test, and the 32 were run again on it.
- **Comparison of two bounds** against exact fractions, run again on commit `ce9d4a6`: 6,586,161 pairs, no difference.
- **Earlier checks run again on commit `ce9d4a6`**, without difference: the filter (2,640 requests), the verdict rule (462 combinations), every field of whole campaigns spoiled in turn, round trips.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass (run 53032650507). `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: two remarks on commit `ce9d4a6`. One was right and is corrected: a test compared a version without checking that it was a hash, so a failed import would have passed. The other says that a rejected review blocks the merge, which is the purpose of this revision. No new remark on the reviewed content.
- **Whole suite, locally**: 756 tests and 137 tests of the scripts.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.**
- The version covers the code of the judge, not Python nor its standard library (plan, §3.5; `CVN-N018-EC-S04` records the environment).
- Code that changes the judge in memory after its import is not stopped, nor a bytecode of `__init__.py` forged to skip its own check. Only reviewed code runs in the process of the judge. The strategy code will run without general file access (A0002 invariant 3).

## 3. Departures from the plan

- `src/cvntradeag/__init__.py` was not in the file list (§3.2): the version had to be bound to the code that runs.
- The version is no longer the hash of the modules alone (plan, facts 2 and §3.3): it also covers the file that loads them. No campaign exists.

## 4. Critical excerpts

**E1** — the boundary of the version, the whole file. `src/cvntradeag/__init__.py`, lines 1–38:

```text
"""cvntradeAg: agentic quantitative research laboratory.

The modules of the judge are read once, here, before any of them is imported. Their version is the hash of these
bytes, and these bytes are what runs: neither a file changed since, nor a bytecode of Python, can give other rules.
"""

import hashlib
import sys
from collections.abc import Sequence
from importlib.abc import MetaPathFinder
from importlib.machinery import ModuleSpec, SourceFileLoader
from importlib.util import spec_from_file_location
from pathlib import Path
from types import CodeType

SOURCE = Path(__file__).read_bytes()
if sys._getframe().f_code != compile(SOURCE, __file__, "exec"):  # a stale bytecode of this file, the only one used
    raise ImportError("code=judge_stale")
MODULES = ("admission", "anchors", "charter", "journal", "reader", "registry", "replay", "verdict")
SOURCES = {f"{__name__}.{name}": Path(__file__).with_name(f"{name}.py").read_bytes() for name in MODULES}
# With this file, which says how they are run. `repr` keeps the limits between the modules.
JUDGE = hashlib.sha256(repr((SOURCE, SOURCES)).encode()).hexdigest()


class _Loader(SourceFileLoader):
    def get_code(self, fullname: str) -> CodeType:
        return self.source_to_code(SOURCES[fullname], self.path)


class _Finder(MetaPathFinder):
    def find_spec(self, fullname: str, path: Sequence[str] | None, target: object = None) -> ModuleSpec | None:
        if fullname not in SOURCES:
            return None
        file = str(Path(__file__).with_name(f"{fullname.rpartition('.')[2]}.py"))
        return spec_from_file_location(fullname, file, loader=_Loader(fullname, file))


sys.meta_path.insert(0, _Finder())
```

**E2** — the other changes of the code and of the import test.

```diff
diff --git a/src/cvntradeag/journal.py b/src/cvntradeag/journal.py
index 920e808..070d968 100644
--- a/src/cvntradeag/journal.py
+++ b/src/cvntradeag/journal.py
@@ -15,6 +15,8 @@ from datetime import UTC, datetime, timedelta
 from pathlib import Path
 from typing import Any, cast

+import cvntradeag
+
 EMPTY = "0" * 64  # the hash before the first line
 SHA256 = re.compile(r"[0-9a-f]{64}")
 WAIT_SECONDS = 5.0  # for the write lock
@@ -28,8 +30,7 @@ create trigger no_update before update on line begin select raise(abort, 'append
 create trigger no_delete before delete on line begin select raise(abort, 'append_only'); end;
 commit;
 """
-MODULES = ("admission", "anchors", "charter", "journal", "reader", "registry", "replay", "verdict")
-JUDGE = hashlib.sha256(b"".join(Path(__file__).with_name(f"{name}.py").read_bytes() for name in MODULES)).hexdigest()
+JUDGE = cvntradeag.JUDGE  # its version, in every line


 class RegistryError(Exception):
diff --git a/tests/test_imports.py b/tests/test_imports.py
index 9558c96..ee1e1f4 100644
--- a/tests/test_imports.py
+++ b/tests/test_imports.py
@@ -10,7 +10,7 @@ from pathlib import Path

 import pytest

-from cvntradeag.journal import MODULES
+from cvntradeag import MODULES

 ROOT = Path(__file__).resolve().parents[1]
```

**E3** — every change of the tests of the replay.

```diff
diff --git a/tests/test_replay.py b/tests/test_replay.py
index 6ac4bb8..7fdddfb 100644
--- a/tests/test_replay.py
+++ b/tests/test_replay.py
@@ -3,6 +3,7 @@
 import logging
 import multiprocessing
 import os
+import py_compile
 import shutil
 import subprocess
 import sys
@@ -11,6 +12,7 @@ from collections.abc import Callable, Iterable
 from concurrent.futures import ProcessPoolExecutor
 from dataclasses import replace
 from decimal import ROUND_DOWN, Decimal, localcontext
+from importlib.machinery import SourceFileLoader
 from itertools import product
 from pathlib import Path
 from typing import Any
@@ -311,26 +313,105 @@ def test_a_version_changed_by_hand_is_a_corrupt_file(campaign: str) -> None:
         replay(ID, lambda _: unreachable())


-def test_another_tolerance_is_another_judge(campaign: str, tmp_path: Path) -> None:
-    """With the real modules, copied: the constant alone is changed."""
+# The version is the one of the code that runs. In a copy of the real modules, only the tolerance is changed.
+
+
+PROGRAM = """
+import pathlib, sys
+from decimal import Decimal
+from cvntradeag import registry
+root, late = sys.argv[1:]
+registry.ROOT = pathlib.Path(root)
+if late:
+    assert "cvntradeag.replay" not in sys.modules
+    path = pathlib.Path(registry.__file__).with_name("replay.py")
+    path.write_text(path.read_text().replace("0.000001", "0.000002"))
+from cvntradeag.replay import replay
+from cvntradeag.verdict import Evidence, Interval
+
+def measure(_):
+    print("measured")
+    return Evidence(Interval(Decimal("3.0000015"), Decimal(9)), None)  # recorded: 3 and 9
+
+try:
+    print(len(replay("dry-run", measure)))
+except Exception as error:
+    print(error)
+"""
+
+
+@pytest.fixture
+def copied(campaign: str, tmp_path: Path) -> Path:
+    """The module of the replay, in a copy of the source; the campaign has one trial, judged by the original."""
     promote()
-    code = (
-        "import sys, pathlib\n"
-        "from cvntradeag import registry, replay\n"
-        "registry.ROOT = pathlib.Path(sys.argv[1])\n"
-        "try: print(len(replay.replay('dry-run', lambda _: print('measured'))))\n"
-        "except Exception as error: print(error)\n"
-    )
-    copy = shutil.copytree(SOURCE, tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
-
-    def run() -> str:
-        command = [sys.executable, "-c", code, str(registry.ROOT)]
-        environment = os.environ | {"PYTHONPATH": str(copy)}
-        return subprocess.run(command, env=environment, capture_output=True, text=True, check=True).stdout
-
-    assert run() == "measured\ncode=judge_request field=evidence\n"  # the same judge: it calls the measure
-    module = copy / "cvntradeag" / "replay.py"
+    ignored = shutil.ignore_patterns("__pycache__")
+    return shutil.copytree(SOURCE, tmp_path / "src", ignore=ignored) / "cvntradeag" / "replay.py"
+
+
+def widen(module: Path, old: str = '"0.000001"', new: str = '"0.000002"') -> None:
     text = module.read_text(encoding="utf-8")
-    assert text.count('"0.000001"') == 1
-    module.write_text(text.replace('"0.000001"', '"0.000002"'), encoding="utf-8")
-    assert run() == "code=judge_changed\n"
+    assert text.count(old) == 1
+    module.write_text(text.replace(old, new), encoding="utf-8")
+
+
+def run(module: Path, late: str = "", program: str = PROGRAM) -> str:
+    """What the program prints, then the last line of its error if it has one."""
+    command = [sys.executable, "-c", program, str(registry.ROOT), late]
+    environment = {name: value for name, value in os.environ.items() if not name.startswith("PYTHON")}
+    environment["PYTHONPATH"] = str(module.parents[1])
+    done = subprocess.run(command, env=environment, capture_output=True, text=True)
+    return done.stdout + "".join(done.stderr.splitlines(keepends=True)[-1:])
+
+
+BEYOND = "measured\ncode=metric_not_reproduced\n"
+
+
+def test_another_tolerance_is_another_judge(copied: Path) -> None:
+    assert run(copied) == BEYOND
+    widen(copied)
+    assert run(copied) == "code=judge_changed\n"
+
+
+def test_a_module_changed_before_its_import_does_not_change_the_rules(copied: Path) -> None:
+    assert run(copied, late="late") == BEYOND
+    assert run(copied) == "code=judge_changed\n"  # the file has really changed
+
+
+def make_stale(module: Path, old: str, new: str) -> None:
+    """Python takes a bytecode for current if the size and the time of the file, in seconds, have not changed."""
+    original, times = module.read_bytes(), (1_800_000_000, 1_800_000_000)
+    widen(module, old, new)
+    os.utime(module, times)
+    py_compile.compile(str(module), doraise=True, invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
+    module.write_bytes(original)
+    os.utime(module, times)
+    # What Python alone would run is not the file.
+    assert SourceFileLoader("x", str(module)).get_code("x") != compile(original, str(module), "exec")
+
+
+def test_a_stale_bytecode_does_not_change_the_rules(copied: Path) -> None:
+    make_stale(copied, '"0.000001"', '"0.000002"')
+    assert run(copied) == BEYOND
+    make_stale(copied.with_name("__init__.py"), "insert(0,", "insert(9,")  # the judge would run from its bytecodes
+    assert run(copied) == "ImportError: code=judge_stale\n"
+
+
+def test_the_version_covers_the_loader_and_the_limits_between_modules(copied: Path) -> None:
+    def version() -> str:
+        printed = run(copied, program="import cvntradeag; print(cvntradeag.JUDGE)").strip()
+        assert journal.is_sha256(printed)  # an import that fails would be another text too
+        return printed
+
+    assert version() == journal.JUDGE
+    verdict = copied.with_name("verdict.py")
+    before = copied.read_bytes(), verdict.read_bytes()
+    copied.write_bytes(before[0] + b"X = 1\n")
+    moved = version()
+    copied.write_bytes(before[0])
+    verdict.write_bytes(b"X = 1\n" + before[1])  # the same bytes, end to end
+    assert len({journal.JUDGE, moved, version()}) == 3
+    verdict.write_bytes(before[1])
+    assert version() == journal.JUDGE
+    loader = copied.with_name("__init__.py")
+    loader.write_bytes(loader.read_bytes() + b"# A comment\n")
+    assert version() != journal.JUDGE
```

Diff since revision 1: `git diff --no-ext-diff --no-color --full-index fa7cadafb0fd4e47f597aa2c4731c75a6ac11603 f4b3667a8326fa1f86819671ab6e6a259a13c8da -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-ED-S02-pr-review.md'`, SHA-256 of its output `59e7d3d6b38a5dc3f641cd70ebd5475a70a30bf49395ab4138ebf7af7d5bd0d7`.
Full diff: `git diff --no-ext-diff --no-color --full-index 11ed9037344ce91c4db42559b390a4479bb9eac4 f4b3667a8326fa1f86819671ab6e6a259a13c8da -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-ED-S02-pr-review.md'`, SHA-256 of its output `85383d780f93e3bb966c2255bec5f27777d7567132f260470318f80e4c758fb3`.

## 5. Question for the committee

1. Can the code of the judge that runs still differ from the bytes whose hash is recorded, by a late import or a stale bytecode?
2. Are both cases of B1 closed, and do the tests of E3 prove it without depending on the time?
3. Does the correction weaken anything accepted in revision 1?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `26998bd0` · **Meeting**: `meeting#325`

**Blockers**: none

**Owner decision**:

**Waiver**:
