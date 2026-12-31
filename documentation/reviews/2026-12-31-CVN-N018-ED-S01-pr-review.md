# PR review — `CVN-N018-ED-S01` — PR #31 — The registry and the one opening

**Story**: `CVN-N018-ED-S01` · **PR**: #31 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-ED-S01-registry-plan.md` · **Date**: 2026-12-31 · **Revision**: 2 (differential) · **Size**: 652 lines, ~8,300 tokens
**Reviewed base**: `a623894fbc05fe306b26d8ab405c013ceb1c6c5d` · **Reviewed content**: commit `c96a7e96c85533b36090ee7e9e154eca6c5d2926`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every value in the code and the tests is invented.
>
> Slightly above the soft limit of 600 lines: the file of tests on damaged files is quoted whole, because it holds the counter-examples of the first review.

**Previous review**: revision 1, session `16ee26d8`, `meeting#315`, `REJECTED`, with dossier digest `a1336d5c052f86d9baa615bf180748beb394b485376b69ecb88bf9afb23baff2` and reviewed head `95fee7094afcef8d91cadb4d9cbc37dc339c9ca8`.

| Finding of `16ee26d8` | Treatment (E1) | Test (E2, or the named file) |
|---|---|---|
| **B1** Ordinary source exceptions leak their messages | Closed. `open_once` turns any `Exception` into `source_failed`, without the original traceback. `KeyboardInterrupt` still passes. One lint exception, on that line only; the rule stays on everywhere else, and a test lists every exception of `src/` | `test_reader.py`: `test_a_source_that_fails_ends_the_confirmation_and_shows_nothing`, with four marked exceptions: message, traceback, logs, printed streams, no retry, no confirmation, closing only after a failure. The sentinel test uses a `RuntimeError` |
| **B2** Claim identity and recorded parameters can diverge | Closed. `_checked` copies the parameters, then checks the copy; the claim and the record come from it. On reading, the claim is computed again from the recorded inputs | `test_registry.py`: `test_a_claim_is_the_one_of_the_recorded_parameters`, two threads and a barrier, no sleep; the same inputs again give `duplicate`. A recorded claim that is not its own: `INCOMPLETE` |
| **B3** A valid event name can substitute for missing evidence | Closed, further than asked. Each line must hold all its fields, and agree with its own inputs: the reasons of a request with its screening, a verdict and its excluded effects with its evidence. An access needs a recorded authorisation; a read needs a digest and a size, zero included | `test_a_line_without_all_its_evidence_stops_everything` (44 lines), `test_an_end_of_confirmation_without_its_evidence_closes_nothing`, `test_an_abnormal_access_log_stops_everything`, `test_an_opening_that_nobody_authorised_stops_everything`, `test_an_empty_read_is_a_whole_read` |
| **B4** Journal verification ignores the stored line number | Closed. The stored number is read, must follow the one before, and is the one in the hash | `test_a_line_that_changed_its_number_stops_everything`, on both files; `test_journal.py`: a changed number, and a gap with right hashes |

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +2/−2 | low | Obligations of ED-S02 and ED-S04 follow the corrections |
| `documentation/stories/CVN-N018-ED-S01.md` | +1/−0 | low | Record of the first review |
| `src/cvntradeag/journal.py` | +24/−9 | critical | E1 |
| `src/cvntradeag/reader.py` | +1/−1 | critical | E1 |
| `src/cvntradeag/registry.py` | +69/−26 | critical | E1; one check removed, see below |
| `tests/campaigns.py` | +23/−3 | low | Shared helpers moved here |
| `tests/conftest.py` | +5/−0 | low | A fixture moved here |
| `tests/controls/test_reception.py` | +1/−1 | control | The sentinel is a `RuntimeError` |
| `tests/test_imports.py` | +8/−4 | control | The list of the lint exceptions |
| `tests/test_journal.py` | +24/−1 | control | B4, and the fields of every line |
| `tests/test_reader.py` | +30/−17 | control | B1 |
| `tests/test_registry.py` | +30/−123 | control | B2; the rest moved |
| `tests/test_registry_integrity.py` | +288/−0 | control | E2 |

**Maintenance delta** since revision 1: `production +94/−36 | tests +409/−149 | docs +3/−2 | files +1/−0 | dependencies +0/−0`.

- **One check removed**, flagged here: `State.apply` refused a line that had seen an access before any authorisation. `_reconcile` now refuses any access without a recorded authorisation. An access that a line saw before the authorisation cannot name it: the hash of the authorisation covers that line.
- **Tests moved**: the ones on damaged files are now in `tests/test_registry_integrity.py`, because `test_registry.py` passed 500 lines. None is removed. The lines that they forge are now whole except for the defect under test; otherwise they would be refused for another reason.
- **One test changed**: the process that dies before its commit now runs a real request. It wrote an incomplete line, which is refused now.
- **Unchanged since revision 1**: `anchors.py`, `verdict.py`, `charter.py`, `admission.py`, the CI check, A0013, `SECURITY.md`, `COMMITTEE_CONTEXT.md` (version 11), the frozen files. The accepted findings on them are inherited.

## 2. Tests and evidence

- **The counter-examples fail on revision 1.** The new tests run on the code of revision 1: 32 fail and 124 pass. Of the 44 incomplete lines of `INCOMPLETE`, that code accepts 35. On the corrected code, all pass and none is accepted.
- **Broken rules**: 121 changes made one at a time in a copy, the new checks included. The tests detect all 121; the unbroken copy passes.
- **Rules already accepted**: the 54 broken rules of the filter and the verdict are detected again; the second writings, on 2,640 requests and 462 combinations of intervals, show no difference.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass (run 52986807769). `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: on the first corrections, two remarks, both followed: a recorded request must agree with its own screening, and an interval must be a list. On the reviewed content, one remark, on the state of the Story: not followed, since `Developed` is the state of a corrected revision.
- **Whole suite, locally**: 706 tests and 137 tests of the scripts. The race and process tests of revision 1 are kept.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.** Those of revision 1 (plan, §3.7) stay: a careful forgery by the person who holds the machine is not detected. The checks above refuse a line that is incomplete or contradicts itself, not one that is false and coherent. The reader records a digest; comparing it with an expected one belongs to `CVN-N018-ED-S04`.

## 3. Departures from the plan

- **Closed**: the narrowing of revision 1 on the errors of the source (B1).
- **New precision.** On reading, the registry computes the answer of the filter and each verdict again from the recorded inputs, and stops if the line says otherwise. The verdict of a trial still takes the reasons as recorded (plan, §3.5). A judge whose rules changed would therefore refuse an older registry: `CVN-N018-ED-S02` must compare the version of the judge first (obligation completed). It remains the owner of the replay.
- The three precisions of revision 1 stay: the reasons in the line of a repeated claim, the Git check at every operation, no comment among the added anchors.

## 4. Critical excerpts

**E1** — every change of the code since revision 1.

```diff
diff --git a/src/cvntradeag/journal.py b/src/cvntradeag/journal.py
index 4e3085e..afc88f8 100644
--- a/src/cvntradeag/journal.py
+++ b/src/cvntradeag/journal.py
@@ -6,15 +6,17 @@ lines is not. Both files are read through SQLite only: closing them otherwise wo

 import hashlib
 import json
+import re
 import sqlite3
 from collections.abc import Iterator, Mapping
 from contextlib import closing, contextmanager
 from dataclasses import dataclass
-from datetime import UTC, datetime
+from datetime import UTC, datetime, timedelta
 from pathlib import Path
-from typing import Any
+from typing import Any, cast

 EMPTY = "0" * 64  # the hash before the first line
+SHA256 = re.compile(r"[0-9a-f]{64}")
 WAIT_SECONDS = 5.0  # for the write lock
 SCHEMA = """
 begin;
@@ -57,20 +59,33 @@ def _hash(previous: str, number: int, text: str) -> str:
     return hashlib.sha256(f"{previous}\n{number}\n{text}".encode()).hexdigest()


+def is_sha256(value: Any) -> bool:
+    return type(value) is str and SHA256.fullmatch(value) is not None
+
+
+def _parse(text: str) -> Mapping[str, Any]:
+    """The content of a line, with the fields that every line has: its kind, its UTC time, the version of the judge."""
+    try:
+        content = json.loads(text)
+        dated = datetime.fromisoformat(content["at"]).utcoffset() == timedelta(0)
+        if not dated or not is_sha256(content["judge"]) or type(content["kind"]) is not str:
+            raise ValueError
+    except ValueError, LookupError, TypeError:
+        raise RegistryError("journal_corrupt") from None
+    return cast("Mapping[str, Any]", content)
+
+
 class Journal:
     """The lines of a file whose write lock is held. A line is kept only if the block of `locked` ends normally."""

     def __init__(self, connection: sqlite3.Connection) -> None:
         self._connection = connection
         self.lines: list[Line] = []
-        rows = connection.execute("select content, sha256 from line order by number").fetchall()
-        for number, (text, sha256) in enumerate(rows, 1):
-            if sha256 != _hash(self.head, number, text):
+        rows = connection.execute("select number, content, sha256 from line order by number").fetchall()
+        for expected, (number, text, sha256) in enumerate(rows, 1):
+            if number != expected or sha256 != _hash(self.head, number, text):
                 raise RegistryError("journal_corrupt")
-            try:
-                self.lines.append(Line(json.loads(text), sha256))
-            except ValueError:
-                raise RegistryError("journal_corrupt") from None
+            self.lines.append(Line(_parse(text), sha256))

     @property
     def head(self) -> str:
diff --git a/src/cvntradeag/reader.py b/src/cvntradeag/reader.py
index 8148cfa..0c038c8 100644
--- a/src/cvntradeag/reader.py
+++ b/src/cvntradeag/reader.py
@@ -20,7 +20,7 @@ def open_once(campaign: str, source: Callable[[], bytes]) -> bytes:
             log.append("opening", authorization=state.authorization)
         try:
             data = source()
-        except OSError, ValueError:  # what a read or a decoding raises; the message may quote the data
+        except Exception:  # noqa: BLE001 -- any error of the source may quote the data; a coded one replaces it
             raise RegistryError("source_failed") from None
         require(type(data) is bytes, "source")
         with locked(open_one.access_log) as log:
diff --git a/src/cvntradeag/registry.py b/src/cvntradeag/registry.py
index dc6f61c..c64269c 100644
--- a/src/cvntradeag/registry.py
+++ b/src/cvntradeag/registry.py
@@ -17,17 +17,18 @@ from decimal import Decimal
 from pathlib import Path
 from typing import Any

+from cvntradeag import admission
 from cvntradeag.admission import PREREQUISITES, Reason, Screening, is_finite, refusal_reasons, require
 from cvntradeag.anchors import CAMPAIGN, require_anchored
 from cvntradeag.charter import Charter, parse_charter
-from cvntradeag.journal import EMPTY, Journal, Line, RegistryError, create, locked
+from cvntradeag.journal import EMPTY, Journal, Line, RegistryError, create, is_sha256, locked
 from cvntradeag.verdict import Evidence, Interval, Verdict, excluded_effects, verdict

 # The home folder of the account, not the variable HOME: the caller cannot choose another place.
 ROOT = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".cvntradeag" / "campaigns"
 REGISTRY, ACCESS_LOG = "registry.sqlite", "access.sqlite"
 ACCESSES = ("opening", "read")  # all that an access log may hold, in this order
-SHA256, CODE = re.compile(r"[0-9a-f]{64}"), re.compile(r"[a-z][a-z_]*")
+CODE = re.compile(r"[a-z][a-z_]*")


 @dataclass(frozen=True)
@@ -71,6 +72,35 @@ def _refuse_if(condition: bool, code: str) -> None:
         raise RegistryError(code)


+def _check_code(code: Any) -> None:
+    require(type(code) is str and CODE.fullmatch(code) is not None, "code")
+
+
+def _checked(hypothesis: Hypothesis) -> Hypothesis:
+    """A copy, checked. The caller may still change the parameters that it gave: only the copy is used."""
+    require(type(hypothesis) is Hypothesis, "hypothesis")
+    require(type(hypothesis.parameters) is dict, "parameters")
+    copy = replace(hypothesis, parameters=dict(hypothesis.parameters))
+    for name in ("family", "statement", "strategy_sha256", "justification"):
+        value = getattr(copy, name)
+        require(type(value) is str and bool(value.strip()), name)
+    require(is_sha256(copy.strategy_sha256), "strategy_sha256")
+    require(all(type(text) is str for pair in copy.parameters.items() for text in pair), "parameters")
+    require(is_finite(copy.expected_annual_excess), "expected_annual_excess")
+    return copy
+
+
+def _decimal(text: Any) -> Decimal:
+    require(type(text) is str, "number")
+    return Decimal(text)
+
+
+def _interval(bounds: Any) -> Interval:
+    require(type(bounds) is list, "interval")
+    lower, upper = bounds
+    return Interval(_decimal(lower), _decimal(upper))
+
+
 @dataclass
 class State:
     """What the lines of a registry say. `apply` refuses a line that the ones before it do not allow."""
@@ -106,6 +136,15 @@ class State:
             raise RegistryError("trial_not_open")
         return trial

+    def decision(self, trial: Trial, content: Mapping[str, Any]) -> Verdict:
+        """The verdict of a line, if its evidence is whole and gives that verdict."""
+        excess, absolute = (content["evidence"][name] for name in ("excess", "absolute"))
+        evidence = Evidence(_interval(excess), None if absolute is None else _interval(absolute))
+        decision = verdict(self.rules(), trial.reasons, evidence)
+        named = (content["verdict"], content["excluded"])
+        _refuse_if(named != (decision, list(excluded_effects(self.rules(), evidence))), "verdict_mismatch")
+        return decision
+
     def trial_to_confirm(self, number: int) -> Trial:
         _refuse_if(number not in self.unconfirmed, "not_pending")
         return self.trials[number]
@@ -120,7 +159,6 @@ class State:
         _refuse_if(content["access"] not in self.access, "reconciliation_failed")
         _refuse_if((self.charter is None) != (content["kind"] == "opened"), "campaign_incomplete")
         self.seen = self.access.index(content["access"])
-        _refuse_if(self.authorization is None and self.seen > 0, "reconciliation_failed")
         KINDS[content["kind"]](self, line)

     def _opened(self, line: Line) -> None:
@@ -129,19 +167,29 @@ class State:

     def _requested(self, line: Line) -> None:
         content = line.content
-        claim, reasons = content["claim"], tuple(map(Reason, content["reasons"]))
+        given, screened, reasons = content["hypothesis"], content["screening"], tuple(map(Reason, content["reasons"]))
+        effect = _decimal(given["expected_annual_excess"])
+        hypothesis = _checked(Hypothesis(**{**given, "expected_annual_excess": effect}))
+        mde = None if screened["mde"] is None else _decimal(screened["mde"])
+        # A line must agree with its own inputs. The verdict on the trial still takes the reasons as recorded.
+        own = admission.refusal_reasons(self.rules(), hypothesis.family, effect, Screening(**{**screened, "mde": mde}))
+        _refuse_if(reasons != own, "reasons_mismatch")
+        claim, outcome = hypothesis.claim, content["outcome"]
+        _refuse_if(content["claim"] != claim, "claim_mismatch")
         _refuse_if(self.authorization is not None, "research_closed")
-        _refuse_if(content["outcome"] != self.outcome(claim, reasons), "outcome_mismatch")
-        if content["outcome"] == "reserved":
+        _refuse_if(outcome != self.outcome(claim, reasons), "outcome_mismatch")
+        _refuse_if(content["verdict"] != (Verdict.INFEASIBLE if outcome == "refused" else None), "verdict_mismatch")
+        if outcome == "reserved":
             number = len(self.trials) + 1
             self.trials[number] = Trial(number, claim, reasons)

     def _judged(self, line: Line) -> None:
         trial = self.open_trial(line.content["trial"])
-        self.trials[trial.number] = replace(trial, verdict=Verdict(line.content["verdict"]))
+        self.trials[trial.number] = replace(trial, verdict=self.decision(trial, line.content))

     def _failed(self, line: Line) -> None:
         trial = self.open_trial(line.content["trial"])
+        _check_code(line.content["code"])
         self.trials[trial.number] = replace(trial, failure=line.content["code"])

     def _opening_authorized(self, line: Line) -> None:
@@ -154,13 +202,14 @@ class State:
         self.authorization, self.unconfirmed = line.sha256, batch

     def _confirmed(self, line: Line) -> None:
-        confirmed = self.trial_to_confirm(line.content["trial"]).number
+        confirmed = self.trial_to_confirm(line.content["trial"])
         _refuse_if(self.seen < len(ACCESSES), "opening_incomplete")
-        Verdict(line.content["verdict"])
-        self.unconfirmed = tuple(number for number in self.unconfirmed if number != confirmed)
+        self.decision(confirmed, line.content)
+        self.unconfirmed = tuple(number for number in self.unconfirmed if number != confirmed.number)

     def _confirmation_failed(self, line: Line) -> None:
         _refuse_if(not self.unconfirmed, "not_pending")
+        _check_code(line.content["code"])
         self.confirmation_failed, self.unconfirmed = True, ()

     def _closed(self, line: Line) -> None:
@@ -199,7 +248,13 @@ def _reconcile(state: State, log: Sequence[Line]) -> None:
     """At most one opening, the authorised one, then its end; and nothing after a final line."""
     kinds = tuple(line.content["kind"] for line in log)
     _refuse_if(kinds != ACCESSES[: len(kinds)], "reconciliation_failed")
-    _refuse_if(bool(log) and log[0].content["authorization"] != state.authorization, "reconciliation_failed")
+    if log:
+        authorized = state.authorization is not None and log[0].content.get("authorization") == state.authorization
+        _refuse_if(not authorized, "reconciliation_failed")
+    for read in log[1:]:
+        size = read.content.get("size")
+        whole = is_sha256(read.content.get("sha256")) and type(size) is int and size >= 0
+        _refuse_if(not whole, "reconciliation_failed")
     _refuse_if((state.closed or state.confirmation_failed) and state.seen != len(log), "reconciliation_failed")


@@ -251,21 +306,9 @@ def open_campaign(content: bytes) -> str:
     return charter.id


-def _check_hypothesis(hypothesis: Hypothesis) -> None:
-    require(type(hypothesis) is Hypothesis, "hypothesis")
-    for name in ("family", "statement", "strategy_sha256", "justification"):
-        value = getattr(hypothesis, name)
-        require(type(value) is str and bool(value.strip()), name)
-    require(SHA256.fullmatch(hypothesis.strategy_sha256) is not None, "strategy_sha256")
-    parameters = hypothesis.parameters
-    require(type(parameters) is dict, "parameters")
-    require(all(type(text) is str for pair in parameters.items() for text in pair), "parameters")
-    require(is_finite(hypothesis.expected_annual_excess), "expected_annual_excess")
-
-
 def request_trial(campaign: str, hypothesis: Hypothesis, screening: Screening) -> Answer:
     """The answer of the filter and the debit are one line: an admission of A never pays for B."""
-    _check_hypothesis(hypothesis)
+    hypothesis = _checked(hypothesis)
     with held(campaign) as open_one:
         state, claim, effect = open_one.state, hypothesis.claim, hypothesis.expected_annual_excess
         reasons = refusal_reasons(state.rules(), hypothesis.family, effect, screening)
@@ -312,7 +355,7 @@ def record_result(campaign: str, number: int, evidence: Evidence) -> Verdict:
 def record_failure(campaign: str, number: int, code: str) -> None:
     """A trial that will have no result, an interrupted one included. Its debit remains."""
     require(type(number) is int, "trial")
-    require(type(code) is str and CODE.fullmatch(code) is not None, "code")
+    _check_code(code)
     with held(campaign) as open_one:
         open_one.write("failed", trial=number, code=code)

@@ -332,7 +375,7 @@ def record_confirmation(campaign: str, number: int, evidence: Evidence) -> Verdi

 def record_confirmation_failure(campaign: str, code: str) -> None:
     """Final: no opening and no confirmation after it. The research verdicts stay, as history."""
-    require(type(code) is str and CODE.fullmatch(code) is not None, "code")
+    _check_code(code)
     with held(campaign) as open_one:
         open_one.write("confirmation_failed", code=code)
```

**E2** — the tests on damaged files. `tests/test_registry_integrity.py`, lines 1–288:

```python
"""Files that say something impossible: no operation goes on, whatever their hashes."""

import shutil
import sqlite3
from pathlib import Path
from typing import Any

import pytest

from cvntradeag import registry
from cvntradeag.journal import EMPTY, RegistryError, locked
from cvntradeag.reader import open_once
from cvntradeag.registry import (
    ACCESS_LOG,
    REGISTRY,
    authorize_opening,
    close_campaign,
    open_campaign,
    record_confirmation,
    record_confirmation_failure,
    record_failure,
    record_result,
    request_trial,
)
from tests.campaigns import (
    ID,
    PROMOTED,
    READY,
    ask,
    authorized,
    file,
    forge,
    hypothesis,
    lines,
    promote,
    refused,
    unreachable,
)
from tests.conftest import CHARTER


def request_line(name: str, **changes: Any) -> dict[str, Any]:
    """The fields of an admitted request, as the registry writes them."""
    asked = hypothesis(name)
    return {
        "access": EMPTY,
        "hypothesis": {**vars(asked), "expected_annual_excess": "8"},
        "claim": asked.claim,
        "screening": {**vars(READY), "mde": "6"},
        "outcome": "reserved",
        "reasons": [],
        "verdict": None,
    } | changes


EVIDENCE = {"excess": ["3", "9"], "absolute": None}
DECIDED = {"access": EMPTY, "trial": 1, "evidence": EVIDENCE, "excluded": [], "verdict": "PROMOTE"}
READ = {"sha256": "0" * 64, "size": 0}


def without(line: dict[str, Any], field: str) -> dict[str, Any]:
    return {name: value for name, value in line.items() if name != field}


@pytest.mark.parametrize(
    ("kind", "fields"),
    [
        ("requested", request_line("d")),  # a fourth debit
        ("requested", request_line("d", outcome="exhausted", reasons=["coverage"])),
        ("requested", request_line("d", outcome="refused", reasons=["SENTINEL"], verdict="INFEASIBLE")),
        ("judged", DECIDED | {"trial": 4}),
        ("judged", DECIDED | {"verdict": "SENTINEL"}),
        ("opened", {"access": EMPTY, "charter": CHARTER.decode()}),
        ("SENTINEL", {"access": EMPTY}),
        ("closed", {}),
        ("closed", {"access": EMPTY}),
    ],
)
def test_right_hashes_do_not_make_a_line_acceptable(campaign: str, kind: str, fields: dict[str, Any]) -> None:
    for name in "abc":
        ask(name)
    forge(REGISTRY, kind, **fields)
    with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
        record_failure(ID, 1, "interrupted")


REFUSED = request_line(
    "b",
    screening=request_line("b")["screening"] | {"coverage": False},
    outcome="refused",
    reasons=["coverage"],
    verdict="INFEASIBLE",
)
INCOMPLETE = [
    *(("requested", without(request_line("b"), name)) for name in request_line("b")),
    *(
        ("requested", request_line("b") | {"hypothesis": given})
        for given in (
            None,
            without(request_line("b")["hypothesis"], "justification"),
            request_line("b")["hypothesis"] | {"justification": ""},
            request_line("b")["hypothesis"] | {"expected_annual_excess": 8},
            request_line("b")["hypothesis"] | {"expected_annual_excess": "NaN"},
            request_line("c")["hypothesis"],  # not the one of the claim
        )
    ),
    *(
        ("requested", request_line("b") | {"screening": given})
        for given in (
            None,
            without(request_line("b")["screening"], "coverage"),
            request_line("b")["screening"] | {"coverage": "yes"},
            request_line("b")["screening"] | {"mde": None},
            request_line("b")["screening"] | {"mde": 6},
            request_line("b")["screening"] | {"coverage": False},  # refused by the filter, and yet reserved
            request_line("b")["screening"] | {"mde": "9"},
        )
    ),
    ("requested", request_line("b", verdict="PROMOTE")),
    ("requested", REFUSED | {"verdict": None}),
    ("requested", REFUSED | {"reasons": ["causality"]}),
    ("requested", REFUSED | {"reasons": ["coverage", "causality"]}),
    *(("judged", without(DECIDED, name)) for name in DECIDED),
    *(
        ("judged", DECIDED | {"evidence": given})
        for given in (
            None,
            {"excess": ["3", "9"]},
            {"excess": None, "absolute": None},
            {"excess": ["3"], "absolute": None},
            {"excess": [3, 9], "absolute": None},
            {"excess": "39", "absolute": None},
            {"excess": ["3", "NaN"], "absolute": None},
            {"excess": ["3", "9"], "absolute": ["3", "9"]},  # not required by the charter
        )
    ),
    *(("judged", DECIDED | {"verdict": given}) for given in (None, "INFEASIBLE", "KILL")),
    *(("judged", DECIDED | {"excluded": given}) for given in (None, ["excess"])),
    ("failed", {"access": EMPTY, "trial": 1}),
    ("failed", {"access": EMPTY, "trial": 1, "code": None}),
]


def test_a_line_without_all_its_evidence_stops_everything(campaign: str) -> None:
    """Each line is right but for one thing. The first loop shows that the whole lines are accepted."""
    ask()
    shutil.copy(file(REGISTRY), file("copy"))
    for kind, fields in (("requested", request_line("b")), ("requested", REFUSED), ("judged", DECIDED)):
        forge(REGISTRY, kind, **fields)
        assert ask("z").outcome == "reserved"
        shutil.copy(file("copy"), file(REGISTRY))
    for kind, fields in INCOMPLETE:
        forge(REGISTRY, kind, **fields)
        before = lines()
        for action in (lambda: ask("z"), lambda: record_result(ID, 1, PROMOTED), lambda: authorize_opening(ID, (1,))):
            with pytest.raises(RegistryError) as caught:
                action()
            assert caught.value.code == "journal_corrupt", (kind, fields)
        assert lines() == before
        shutil.copy(file("copy"), file(REGISTRY))


@pytest.mark.parametrize(
    ("kind", "fields"),
    [
        ("confirmed", without(DECIDED, "evidence")),
        ("confirmed", without(DECIDED, "excluded")),
        ("confirmed", DECIDED | {"verdict": "INFEASIBLE"}),
        ("confirmation_failed", {}),
        ("confirmation_failed", {"code": "The value was 87.5"}),
    ],
)
def test_an_end_of_confirmation_without_its_evidence_closes_nothing(
    approved: Path, kind: str, fields: dict[str, Any]
) -> None:
    authorized()
    open_once(ID, lambda: b"dummy")
    with locked(file(ACCESS_LOG)) as log:
        read = log.head
    forge(REGISTRY, kind, **fields | {"access": read})
    refused(lambda: close_campaign(ID), "journal_corrupt")


@pytest.mark.parametrize("name", [REGISTRY, ACCESS_LOG])
def test_a_line_that_changed_its_number_stops_everything(approved: Path, name: str) -> None:
    authorized()
    open_once(ID, lambda: b"dummy")
    connection = sqlite3.connect(file(name), autocommit=True)
    trigger = connection.execute("select sql from sqlite_master where name = 'no_update'").fetchone()[0]
    for statement in (
        "drop trigger no_update",
        "update line set number = 9 where number = (select max(number) from line)",
        trigger,
    ):
        connection.execute(statement)
    connection.close()
    for action in (lambda: record_confirmation(ID, 1, PROMOTED), lambda: open_once(ID, lambda: b"dummy")):
        with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
            action()


def test_the_registry_of_another_campaign_is_refused(approved: Path) -> None:
    open_campaign(CHARTER)
    shutil.copytree(registry.ROOT / ID, registry.ROOT / "other")
    with pytest.raises(RegistryError, match="journal_corrupt"):
        request_trial("other", hypothesis(), READY)


@pytest.mark.parametrize(
    "log",
    [
        [("read", READ)],
        [("opening", {"authorization": "0" * 64})],
        [("opening", {}), ("opening", {})],
        [("opening", {}), ("read", READ), ("read", READ)],
        [("SENTINEL", {})],
        [("opening", {}), ("read", {})],
        [("opening", {}), ("read", {"sha256": "0" * 64})],
        [("opening", {}), ("read", {"size": 5})],
        *([("opening", {}), ("read", READ | {"size": size})] for size in (-1, "5", 5.0, True, None)),
        *([("opening", {}), ("read", READ | {"sha256": sha256})] for sha256 in (None, "", "A" * 64)),
    ],
)
def test_an_abnormal_access_log_stops_everything(approved: Path, log: list[tuple[str, dict[str, Any]]]) -> None:
    authorized()
    with locked(file(REGISTRY)) as journal:
        authorization = journal.head
    for kind, fields in log:
        forge(ACCESS_LOG, kind, **{"authorization": authorization, **fields})
    for action in (
        lambda: record_confirmation_failure(ID, "cancelled"),
        lambda: record_confirmation(ID, 1, PROMOTED),
        lambda: open_once(ID, unreachable),
    ):
        refused(action, "reconciliation_failed")


def test_an_empty_read_is_a_whole_read(approved: Path) -> None:
    authorized()
    open_once(ID, lambda: b"")
    assert record_confirmation(ID, 1, PROMOTED) == "PROMOTE"


def test_a_confirmation_outside_the_batch_or_an_access_seen_backwards_is_refused(approved: Path) -> None:
    open_campaign(CHARTER)
    promote("a")
    promote("b")
    authorize_opening(ID, (1,))
    open_once(ID, lambda: b"dummy")
    with locked(file(ACCESS_LOG)) as log:
        read = log.head
    shutil.copy(file(REGISTRY), file("copy"))
    for changes in ({"trial": 2}, {"verdict": "SENTINEL"}):
        forge(REGISTRY, "confirmed", **DECIDED | {"access": read} | changes)
        with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
            record_confirmation(ID, 1, PROMOTED)
        shutil.copy(file("copy"), file(REGISTRY))
    record_confirmation(ID, 1, PROMOTED)
    forge(REGISTRY, "closed", access=EMPTY)
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)


def test_an_opening_that_nobody_authorised_stops_everything(campaign: str) -> None:
    ask()
    forge(ACCESS_LOG, "opening", authorization=None)
    with pytest.raises(RegistryError, match="reconciliation_failed"), registry.held(ID):
        raise AssertionError("the campaign was given")


def test_an_access_after_a_final_line_is_seen(approved: Path) -> None:
    authorized()
    with locked(file(REGISTRY)) as journal:
        authorization = journal.head
    record_confirmation_failure(ID, "cancelled")
    forge(ACCESS_LOG, "opening", authorization=authorization)
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)


def test_an_access_log_put_back_to_an_older_state_is_seen(approved: Path, tmp_path: Path) -> None:
    authorized()
    shutil.copy(file(ACCESS_LOG), tmp_path / "older")
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 1, PROMOTED)
    shutil.copy(tmp_path / "older", file(ACCESS_LOG))
    with pytest.raises(RegistryError, match="reconciliation_failed"):
        close_campaign(ID)
```

Differential diff: `git diff --no-ext-diff --no-color --full-index 9e9b6c9cf4c27982306af91b044091f8140ed6e5 c96a7e96c85533b36090ee7e9e154eca6c5d2926 -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-ED-S01-pr-review.md'`, SHA-256 of its output `96362884e077d52a5d465a536cc847e0d328e353c0d4d52b219edb83bf80a74f`. Only this dossier is excluded: revision 1 of it is between the two commits.

## 5. Question for the committee

1. Is each of B1 to B4 closed?
2. Can a line that is incomplete, or that contradicts its own inputs, still lead to a debit, a verdict, an opening or a closing?
3. Is the removed check of §1 covered by the new one?
4. Do ordinary campaigns keep the behaviour accepted by the first review?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-31 · **Committee session**: `48e65f57` · **Meeting**: `meeting#316`

**Blockers**: B3, stored evidence accepts invalid types; B5, a later closing can mask an access after a terminal failure

**Owner decision**:

**Waiver**:
