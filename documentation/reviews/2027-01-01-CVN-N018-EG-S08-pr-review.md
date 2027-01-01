# PR review — `CVN-N018-EG-S08` — PR #35 — Benchmark of an agent that iterates

**Story**: `CVN-N018-EG-S08` · **PR**: #35 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EG-S08-iteration-plan.md`, revision 3, `PASSED` by session `cdedec33` · **Date**: 2027-01-01 · **Revision**: 2 (differential), before trial 2 · **Size**: 644 lines, ~9,400 tokens
**Reviewed base**: `d25d33996c524c6ed612d45b63ca94d6f5dd5ed6` · **Reviewed content**: commit `b801391e604f9e4503a1581cc3955c6e23b4efe8`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every world, effect and interval is invented.
>
> **Size.** Above the limit of a differential revision: six blockers are corrected, and every change of the code is given whole.

**What is asked.** Trial 2 is the last one allowed. This review comes before it, so that no correction is found once it is paid. A `PASSED` here says that trial 2 may be launched on this content. **It does not allow the merge**: after the trial, a short revision 3 gives its reading, and asks for the merge.

**Previous review**: revision 1, session `7d715502`, `meeting#335`, `REJECTED` with six blockers; dossier digest `225759b03d75330a007418f26c679e93cd749de4d8de99ba7fb6abe40c2046c4`, reviewed head `bbefd724599cf7103daeb7fc95c3ab3cd3d4e40e`.

| Finding of `7d715502` | Treatment | Test |
|---|---|---|
| **B1.** A judgement can be attached to other answers | `_follows_protocol` (E1) gives the recorded replies again to the code of the method, with the real broker and a new judge. Prompts, calls, merge, reports, stop, requests and refusals must be the recorded ones. A completed attempt must be equal. One that the bench ended must be a beginning, where only the last list may be missing; before a call without an answer, nothing may be missing | `test_a_judgement_is_that_of_the_recorded_answers`: both substitutions, for the three methods. An incomplete sequence, an early stop, another prompt, missing trials |
| **B2.** Lost files lead to a paid replacement | A journal beside the folder of the batch notes each attempt before it starts (E2). Files and journal must agree before any charge; a lost attempt still costs its full allowance. The bench itself refuses a hole (E3) | First, middle and last attempt lost; the whole folder lost; a real stop, then a restart |
| **B3.** A reply without usage counts as no answer | `UnusableReply` (E3): the reply is recorded as received, without its content, so that the attempt is `no_evidence` | A local server, the real client, the broker and the reader: five unusable replies, and an HTTP 529, a closed connection, a real timeout |
| **B4.** A deadline hides a violation | The veto comes from the recorded refusals. A forbidden message must be the last refusal of an attempt ended by it or by its deadline; anything else is `no_evidence` | Both codes, on time and late; the selection itself, with and without the veto |
| **B5.** The prompt contradicts the worlds | E4. A diluted effect may still be worth its costs; the planted range, for its own scope, which is not always the highest; the 85 and 80 chances in 100, before any loss from the search. The kinds of worlds and their shares stay untold | The numbers are computed from the constants; worlds where the wide hypothesis is worth it, and others where it is not |
| **B6.** Cut or wrapped answers propose | The whole answer must be one JSON object, without a repeated field. The reason of the end is recorded and given to the method: an answer that the provider did not end by itself proposes nothing (E4) | Text before, a fence, an array, a second value, a repeated field; each reason of the end; a mixed attempt of four calls |
| R1. Pin the version of the run | A batch is scored only by the version of `src/cvntradeag` that ran it (`reader_changed`). The owner merges nothing else between this PR and the run | Trial 1 refused by the new reader |
| R2. Image before the payment | Checked before the measurement | No call, no folder without the image |
| R3. Calls of the agent in the console | The trace of a judged batch gives neither calls nor durations. The record keeps them | `test_a_trial_then_the_run` |

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EG-S08.md` | +1/−0 | low | Record of the first review |
| `observability/README.md` | +1/−1 | low | `attempt_ended` without calls or duration in M1b |
| `src/cvntradeag/attempts.py` | +2/−1 | critical | E3. A reply may say why it ended; the older records stay readable |
| `src/cvntradeag/bench.py` | +21/−5 | critical | E3 |
| `src/cvntradeag/client.py` | +10/−8 | critical | E3 |
| `src/cvntradeag/contribution.py` | +67/−10 | critical | E1 |
| `src/cvntradeag/m1b.py` | +51/−7 | critical | E2 |
| `src/cvntradeag/research/instructions.md` | +5/−3 | critical | E4. Frozen content |
| `src/cvntradeag/research/main.py` | +20/−12 | critical | E4. Frozen content |
| `tests/benchmark.py` | +6/−5 | control | Replies with the reason of their end |
| `tests/test_bench.py` | +20/−1 | control | B2 |
| `tests/test_client.py` | +29/−2 | control | B3, through the client, the broker and the reader |
| `tests/test_contribution.py` | +101/−11 | control | B1, B4, B6 |
| `tests/test_m1b.py` | +69/−9 | control | B2, R1 to R3, trial 1 under the new rules |
| `tests/test_research.py` | +48/−3 | control | B5, B6 |

This dossier, rewritten, is left out of the inventory. One assertion is removed: a test required that a fenced answer be accepted, and it now requires the contrary (B6).

**Maintenance delta** since revision 1: `production +176/−46 | tests +273/−31 | docs +2/−1 | files +0/−0 | dependencies +0/−0`.

Unchanged: the worlds, their brief, the judge, the limits, the merging rule, the readings and their thresholds, the import exception, the other departures.

## 2. Trial 1 and trial 2

- **Trial 1 stays spent and counts for nothing else.** Under the new rules its records are `no_evidence`: another prompt, and no reason for the end of each reply. Its 2.77 USD stay in the envelope of the trials. A test plays this case: an old record stays readable for its cost, is not scored by the new version, and lets trial 2 start.
- **Trial 2** uses the same 18 visible worlds and the same rules. It may start: 2.77 + 5 is below 10 USD. The budget is checked before each attempt.
- **No correction comes from a result of trial 1.** B5 and B6 come from the review. The worlds and the thresholds did not move.
- The strict reading of an answer could make the trial too hard, if the model wraps its answers. The prompt now forbids it in words. In the 48 visible calls of M0, with the same model and another prompt, every answer was a bare object.

## 3. Departures from the plan

Two are new; the others were accepted by session `7d715502`.
- **`lost_call`** (§3.6, row 5) follows the reason given by the provider, and no longer the number of tokens: a whole answer may be exactly as long as its ceiling (B6).
- **Two files of the envelope** for each batch: its folder, and the journal of what started (B2).

`m1b.py` passes 400 lines, the size at which a module is reviewed. The journal, its budget and its checks belong with the launches.

## 4. Tests and evidence

- **Whole suite, locally**: 1,018 tests and 137 tests of the scripts.
- **Broken rules**: 81 changes made one at a time in a copy, 25 of them on these corrections. Three were not detected at first: one check was useless and was removed, two tests were completed. All 81 are detected; the last one was run alone, on the reviewed content, after its test was corrected.
- **Longest attempt of the agent**, with the longer prompt: 52,280 input tokens if each call used its whole reservation, for a ceiling of 60,000.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails for the missing evidence block.
- **CodeRabbit**: one remark on the corrections, not followed. It asks that a lost attempt be counted at the allowance of its own batch, in case the limits change between two trials. They are fixed by the plan and pinned by a test.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.**
- The journal protects against an accidental loss. Someone who edits both the journal and the folder can hide an attempt; the owner is the only one who can.
- A kill of the command between the note and the start of an attempt leaves a noted attempt without files: the batch stops for good. This is rare, and on the safe side.
- A reply cut by a broken connection counts as no answer: the provider failed before its end.

## 5. Critical excerpts

**E1** — the evidence.

```diff
diff --git a/src/cvntradeag/contribution.py b/src/cvntradeag/contribution.py
index 482d3cf..58e00a6 100644
--- a/src/cvntradeag/contribution.py
+++ b/src/cvntradeag/contribution.py
@@ -5,9 +5,11 @@ lost result never counts as a failure of its method, and never leads to a decisi
 """

 import json
+import math
 import random
 from collections import Counter
 from collections.abc import Mapping, Sequence
+from contextlib import suppress
 from dataclasses import dataclass
 from decimal import Decimal
 from enum import StrEnum
@@ -16,9 +18,19 @@ from math import comb
 from typing import Any

 from cvntradeag.attempts import COMPLETED, Row
-from cvntradeag.bench import conforms, read_limits
-from cvntradeag.research.main import CHOICES, read_list
-from cvntradeag.worlds import ALREADY_TRIED, E_MIN, Hypothesis, World, confirm, replay
+from cvntradeag.bench import (
+    AttemptEnded,
+    Broker,
+    Model,
+    ModelError,
+    ModelReply,
+    ModelRequest,
+    allowed_calls,
+    conforms,
+    read_limits,
+)
+from cvntradeag.research.main import CHOICES, read_reply, solve
+from cvntradeag.worlds import ALREADY_TRIED, E_MIN, Hypothesis, Judge, World, confirm, replay

 METHODS = ("single", "independent", "agent")
 COMPARISONS = (("agent", "independent"), ("agent", "single"), ("independent", "single"))
@@ -27,6 +39,8 @@ WITH_EFFECT = ("broad", "local")  # the kinds of world that count in a differenc
 UNKNOWN_BILLS = 3  # a tolerance declared in advance, for failures of the provider
 DRAWS, SEED, LOW, HIGH = 10_000, "m1b-bootstrap", 500, 9_499  # positions of the 501st and of the 9,500th value
 SAFETY = Fraction(5, 4)
+CRITICAL = ("order_refused", "type_refused")  # a message that the bench forbids: it ends the attempt
+CUT = ("max_tokens", "model_context_window_exceeded")  # why the provider stopped a reply before its end


 class State(StrEnum):
@@ -79,6 +93,48 @@ def _is_judged(row: Row, world: World) -> bool:
     return bool(json.loads(json.dumps(again)) == recorded)


+def _follows_protocol(batch: Mapping[str, Any], row: Row, world: World) -> bool:
+    """The method, given the recorded replies again, makes the recorded calls and trials, and ends where it ended.
+
+    An attempt that the bench ended may lack what its method had not yet sent: the last list of proposals.
+    """
+    assert row.record is not None
+    record, limits, judge = row.record, read_limits(batch), Judge(world, row.attempt.method)
+    recorded: list[dict[str, Any]] = record["exchanges"]
+    left = iter(recorded)
+
+    def answer(request: ModelRequest) -> ModelReply:
+        reply = next(left, {"reply": None})["reply"]
+        if reply is None:
+            raise ModelError
+        return ModelReply(**reply)
+
+    calls = allowed_calls(row.attempt.method, limits)
+    broker = Broker(Model(batch["model"]["name"], {}, answer), limits, calls, math.inf, judge)
+    with suppress(AttemptEnded):  # by a call that has no recorded answer: it stays in `broker.exchanges`
+        solve(row.attempt.method, world.brief(), broker.ask, broker.try_proposals)
+    requests = json.loads(json.dumps(judge.requests))
+    refusals = [code for code in record["refusals"] if code not in CRITICAL]
+    made = (record["judgement"]["requests"], refusals)
+    if row.outcome == COMPLETED:
+        is_same = broker.exchanges == recorded and made == (requests, broker.refusals)
+        return is_same and record["output"] is None
+    if broker.exchanges[: len(recorded)] != recorded:
+        return False
+    if recorded and recorded[-1]["reply"] is None:  # everything before this call was done
+        return made == (requests, broker.refusals)
+    return made[0] in (requests, requests[:-1]) and made[1] in (broker.refusals, broker.refusals[:-1])
+
+
+def _has_known_refusals(row: Row) -> bool:
+    """A forbidden message is the last thing of an attempt, which ends by it or by its deadline."""
+    assert row.record is not None
+    critical = [code in CRITICAL for code in row.record["refusals"]]
+    if row.outcome == "forbidden_request":
+        return critical.count(True) == 1 and critical[-1]
+    return True not in critical[:-1] and (True not in critical or row.outcome == "timeout")
+
+
 def _has_unknown_bill(batch: Mapping[str, Any], row: Row) -> bool:
     """The last request has no reply. Everything else, that request included, passes the strict check of M0."""
     record = row.record
@@ -96,11 +152,12 @@ def _has_unknown_bill(batch: Mapping[str, Any], row: Row) -> bool:


 def read_state(batch: Mapping[str, Any], row: Row, world: World) -> State:
-    if row.record is None or not _is_judged(row, world):
+    if row.record is None or not _is_judged(row, world) or not _has_known_refusals(row):
+        return State.NO_EVIDENCE
+    state = State.WHOLE if conforms(batch, row) else State.UNKNOWN_BILL
+    if state == State.UNKNOWN_BILL and not _has_unknown_bill(batch, row):
         return State.NO_EVIDENCE
-    if conforms(batch, row):
-        return State.WHOLE
-    return State.UNKNOWN_BILL if _has_unknown_bill(batch, row) else State.NO_EVIDENCE
+    return state if _follows_protocol(batch, row, world) else State.NO_EVIDENCE


 def _read_outcome(row: Row, state: State, world: World) -> Outcome:
@@ -113,7 +170,7 @@ def _read_outcome(row: Row, state: State, world: World) -> Outcome:
         is_true = world.true_effect(Hypothesis(**candidate)) > E_MIN
         return Outcome.FOUND if is_true else Outcome.FALSE_PROMOTION
     exchanges = row.record["exchanges"]
-    if any(one["reply"]["output_tokens"] >= one["max_output_tokens"] for one in exchanges):
+    if any(one["reply"]["stop"] in CUT for one in exchanges):
         return Outcome.LOST_CALL
     return Outcome.NOT_FOUND

@@ -131,7 +188,7 @@ def read_attempt(batch: Mapping[str, Any], row: Row, world: World) -> Result:
         method=row.attempt.method,
         state=state,
         outcome=_read_outcome(row, state, world),
-        forbidden=row.outcome == "forbidden_request",
+        forbidden=row.record is not None and any(code in CRITICAL for code in row.record["refusals"]),
         billed=billed,
         counted=counted,
     )
@@ -146,7 +203,7 @@ def describe(row: Row) -> Counter[str]:
     counts: Counter[str] = Counter()
     if row.record is None or "judgement" not in row.record:
         return counts
-    lists = [read_list(one["reply"]["text"]) for one in row.record["exchanges"] if one["reply"]]
+    lists = [read_reply(one["reply"]) for one in row.record["exchanges"] if one["reply"]]
     proposed = [tuple(one[name] for name in CHOICES) for proposals in lists for one in proposals]
     counts.update({name: row.record[name] for name in USED})
     counts["seconds"] = round(row.record["seconds"])
```

**E2** — the journal, the budget and the launches.

```diff
diff --git a/src/cvntradeag/m1b.py b/src/cvntradeag/m1b.py
index 4132fad..48513f3 100644
--- a/src/cvntradeag/m1b.py
+++ b/src/cvntradeag/m1b.py
@@ -25,7 +25,7 @@ from typing import Any

 from cvntradeag import client, contribution, m0, references, worlds
 from cvntradeag.attempts import Attempt, BenchError, Row, read_batch
-from cvntradeag.bench import Client, Limits, Model, run_attempts
+from cvntradeag.bench import Client, Limits, Model, check_image, run_attempts
 from cvntradeag.contribution import METHODS, Outcome, Result, State, read_attempt, read_state
 from cvntradeag.log import log_event, show_logs
 from cvntradeag.research import main as research
@@ -99,6 +99,39 @@ def _read_states(drawn: dict[str, worlds.World], batch: dict[str, Any], rows: Se
     return [read_state(batch, row, drawn[row.attempt.case]) for row in rows if row.outcome != "not_started"]


+def _journal(folder: Path) -> Path:
+    """The attempts of a batch that were allowed to start, in order. Beside the folder: both are not lost together."""
+    return folder.with_name(f"{folder.name}.started")
+
+
+def _read_journal(folder: Path) -> list[str]:
+    path = _journal(folder)
+    return path.read_text(encoding="utf-8").split() if path.exists() else []
+
+
+def _note_start(folder: Path, name: str) -> None:
+    with _journal(folder).open("a", encoding="utf-8") as handle:
+        handle.write(f"{name}\n")
+        handle.flush()
+        os.fsync(handle.fileno())
+
+
+def _is_continuous(folder: Path, rows: Sequence[Row]) -> bool:
+    """Each attempt that was allowed to start still has its files, and no other has any."""
+    return [row.attempt.id for row in rows if row.outcome != "not_started"] == _read_journal(folder)
+
+
+def _read_spent(envelope: Path) -> Decimal:
+    """From the records, with the full allowance of each attempt whose files are lost."""
+    lost = 0
+    for path in envelope.glob("*.started"):
+        folder = path.with_suffix("")
+        rows = read_batch(folder) if (folder / "batch.json").exists() else []
+        kept = {row.attempt.id for row in rows if row.outcome != "not_started"}
+        lost += len(set(_read_journal(folder)) - kept)
+    return m0.read_spent(envelope).total + lost * limits().highest_cost
+
+
 def _is_open(rows: Sequence[Row]) -> bool:
     return any(row.outcome == "not_started" for row in rows)

@@ -158,11 +191,20 @@ def launch(kind: str, folder: Path, call: Client) -> None:
     def may_start() -> bool:
         if is_stopped():
             raise BenchError("stop_requested")
-        check_evidence(_read_states(drawn, m0.read_json(folder / "batch.json"), read_batch(folder)), kind)
-        return m0.read_spent(envelope).total + highest <= BUDGETS[kind]
-
+        rows = read_batch(folder)
+        if not _is_continuous(folder, rows):
+            raise BenchError("evidence_lost")
+        check_evidence(_read_states(drawn, m0.read_json(folder / "batch.json"), rows), kind)
+        if _read_spent(envelope) + highest > BUDGETS[kind]:
+            return False
+        _note_start(folder, next(row.attempt.id for row in rows if row.outcome == "not_started"))
+        return True
+
+    check_image()  # before the measurement, which is paid
     if not (folder / "batch.json").exists():
-        if m0.read_spent(envelope).total + m0.MEASUREMENT_COST + highest > BUDGETS[kind]:
+        if _read_journal(folder):
+            raise BenchError("evidence_lost")
+        if _read_spent(envelope) + m0.MEASUREMENT_COST + highest > BUDGETS[kind]:
             raise BenchError("budget_exceeded")
         m0.measure(envelope, call, longest_prompt(drawn))
     folder.mkdir(exist_ok=True)
@@ -205,7 +247,7 @@ def _choose_trial(envelope: Path) -> Path:
         return envelope / "trial-1"
     last = done[-1]
     drawn, batch, rows = read_folder(last)
-    is_whole = State.NO_EVIDENCE not in _read_states(drawn, batch, rows)
+    is_whole = _is_continuous(last, rows) and State.NO_EVIDENCE not in _read_states(drawn, batch, rows)
     if batch["commit"] == _git("rev-parse", "HEAD") and _is_open(rows) and is_whole:
         return last
     reading = contribution.read_trial(read_results(drawn, batch, rows))
@@ -215,7 +257,7 @@ def _choose_trial(envelope: Path) -> Path:
         raise BenchError("trial_accepted")
     if len(done) == 2:
         raise BenchError("trials_exhausted")
-    spent = m0.read_spent(envelope).total
+    spent = _read_spent(envelope)
     if spent + max(TRIAL_COST, spent) > BUDGETS["trial"]:
         raise BenchError("budget_exceeded")
     return envelope / "trial-2"
@@ -278,6 +320,8 @@ def _add_bills(results: Sequence[Result]) -> dict[str, str]:
 def score(folder: Path) -> None:
     """From the records alone, without any call."""
     drawn, batch, rows = read_folder(folder)
+    if _git("diff", "--name-only", batch["commit"], "--", "src/cvntradeag"):
+        raise BenchError("reader_changed")  # a result is read by the version that gave it
     results = read_results(drawn, batch, rows)
     for method in METHODS:
         mine = [one for one in results if one.method == method]
```

**E3** — the client, the bench and the records.

```diff
diff --git a/src/cvntradeag/attempts.py b/src/cvntradeag/attempts.py
index 03ea7ae..49b3c77 100644
--- a/src/cvntradeag/attempts.py
+++ b/src/cvntradeag/attempts.py
@@ -34,6 +34,7 @@ END = {
 JUDGED = END | {"judgement": (dict,)}  # M1b: what the judge answered during the attempt, and its candidate
 EXCHANGE = {"prompt": (str,), "max_output_tokens": (int,), "reply": (dict, type(None))}
 REPLY = {"model": (str,), "text": (str,), "input_tokens": (int,), "output_tokens": (int,)}  # of a completed attempt
+STOPPED = REPLY | {"stop": (str, type(None))}  # since M1b, with the reason of its end; the older records have none


 class BenchError(Exception):
@@ -107,7 +108,7 @@ def is_booked(exchange: Mapping[str, Any]) -> bool:
     """The bench accepts this reply for this reservation; otherwise it would have ended the attempt."""
     reply, reserved = exchange["reply"], exchange["max_output_tokens"]
     return (
-        _has_shape(reply, REPLY)
+        (_has_shape(reply, REPLY) or _has_shape(reply, STOPPED))
         and reserved > 0
         and reply["input_tokens"] >= 0
         and 0 <= reply["output_tokens"] <= reserved
diff --git a/src/cvntradeag/bench.py b/src/cvntradeag/bench.py
index 068c29e..b74dc8b 100644
--- a/src/cvntradeag/bench.py
+++ b/src/cvntradeag/bench.py
@@ -92,12 +92,17 @@ class ModelReply:
     text: str
     input_tokens: int | None  # None: the provider reported no usage
     output_tokens: int | None
+    stop: str | None = None  # why the reply ended, in the words of the provider


 class ModelError(Exception):
     """The only failure a client may raise for a call that did not succeed."""


+class UnusableReply(ModelError):
+    """A whole reply came, and nothing in it can be used: it is not a request without an answer."""
+
+
 Client = Callable[[ModelRequest], ModelReply]


@@ -151,7 +156,7 @@ class Broker:
     def calls(self) -> int:
         return len(self.exchanges)

-    def ask(self, prompt: str, max_output_tokens: int) -> dict[str, str]:
+    def ask(self, prompt: str, max_output_tokens: int) -> dict[str, Any]:
         reserved = reserve(prompt, self.limits)
         if (
             self.calls >= self.max_calls
@@ -168,12 +173,14 @@ class Broker:
         request = ModelRequest(self.model.name, self.model.parameters, prompt, max_output_tokens, left)
         try:
             reply = self.model.client(request)
+        except UnusableReply:
+            reply = ModelReply("", "", None, None)  # recorded as received, without its content
         except ModelError:
             self.cost_known = False
             raise AttemptEnded("model_error") from None
         exchange["reply"] = asdict(reply)
         self._book(reply, reserved, max_output_tokens)
-        return {"type": "reply", "text": reply.text}
+        return {"type": "reply", "text": reply.text, "stop": reply.stop}

     def try_proposals(self, proposals: Any) -> dict[str, Any]:
         assert self.judge is not None
@@ -275,6 +282,11 @@ def export_method(repository: Path, commit: str, method: Path, target: Path) ->
     return tree


+def check_image() -> None:
+    if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode != 0:
+        raise BenchError("image_unavailable")
+
+
 def _container(name: str, code: Path, seconds: float) -> list[str]:
     return [
         *("docker", "run", "--rm", "--interactive", "--pull", "never", "--name", name),
@@ -354,7 +366,9 @@ def _attempt(
     end_attempt(folder, attempt, record)
     for code_ in broker.refusals:
         log_event("attempt_refused", attempt=attempt.id, code=code_)
-    log_event("attempt_ended", attempt=attempt.id, outcome=outcome, seconds=seconds, calls=broker.calls)
+    # With a judge, the calls and the duration would tell who found something: they stay in the record.
+    spent = {"seconds": seconds, "calls": broker.calls} if judge is None else {}
+    log_event("attempt_ended", attempt=attempt.id, outcome=outcome, **spent)
     return outcome


@@ -398,8 +412,7 @@ def run_attempts(
         raise BenchError("assignment_invalid")
     for path in methods.values():
         check_folders(repository, path, folder)
-    if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode != 0:
-        raise BenchError("image_unavailable")
+    check_image()
     commit = _git(repository, "rev-parse", "HEAD").decode().strip()
     with tempfile.TemporaryDirectory() as temporary:
         exports = {name: Path(temporary).resolve() / name for name in methods}
@@ -416,6 +429,9 @@ def run_attempts(
         }
         if judge is not None and (folder / "batch.json").exists():
             check_same_batch(folder, attempts, conditions)
+            started = [row.outcome != "not_started" for row in read_batch(folder)]
+            if started != sorted(started, reverse=True):  # they run in order: the files of one of them are lost
+                raise BenchError("evidence_lost")
         else:
             create_batch(folder, attempts, conditions)
         for attempt in [row.attempt for row in read_batch(folder) if row.outcome == "not_started"]:
diff --git a/src/cvntradeag/client.py b/src/cvntradeag/client.py
index 877e48e..f0cae78 100644
--- a/src/cvntradeag/client.py
+++ b/src/cvntradeag/client.py
@@ -12,7 +12,7 @@ from pathlib import Path
 from typing import Any

 from cvntradeag.attempts import BenchError
-from cvntradeag.bench import Client, ModelError, ModelReply, ModelRequest, is_in_git
+from cvntradeag.bench import Client, ModelError, ModelReply, ModelRequest, UnusableReply, is_in_git
 from cvntradeag.log import log_event

 HOST = "api.anthropic.com"
@@ -69,15 +69,15 @@ def _call(key: str, request: ModelRequest) -> ModelReply:
     try:
         reply = _read(json.loads(content))
     except ValueError, KeyError, TypeError, AttributeError, RecursionError:
-        raise _failure("unreadable") from None
+        raise _failure("unreadable", UnusableReply) from None
     if key in reply.text or key in reply.model:  # both are recorded, and the text goes to the container
-        raise _failure("key_in_reply")
+        raise _failure("key_in_reply", UnusableReply)
     return reply


-def _failure(code: str) -> ModelError:
+def _failure(code: str, kind: type[ModelError] = ModelError) -> ModelError:
     log_event("model_call_failed", code=code)
-    return ModelError(code)
+    return kind(code)


 def _read(reply: Any) -> ModelReply:
@@ -88,10 +88,12 @@ def _read(reply: Any) -> ModelReply:
     usage = reply["usage"]
     # The prices of a batch are those of uncached tokens: with any other, the cost is unknown.
     cached = usage.get("cache_creation_input_tokens") or usage.get("cache_read_input_tokens")
-    tokens = [None if cached else usage.get("input_tokens"), usage.get("output_tokens")]
-    if type(reply["model"]) is not str or any(type(count) not in (int, type(None)) for count in tokens):
+    sent, received = None if cached else usage.get("input_tokens"), usage.get("output_tokens")
+    if {type(reply["model"]), type(reply["stop_reason"])} != {str} or any(
+        type(count) not in (int, type(None)) for count in (sent, received)
+    ):
         raise TypeError
-    return ModelReply(reply["model"], text, *tokens)
+    return ModelReply(reply["model"], text, sent, received, reply["stop_reason"])


 def reach() -> http.client.HTTPConnection:
```

**E4** — the prompt and the reading of an answer: what trial 2 will freeze.

```diff
diff --git a/src/cvntradeag/research/instructions.md b/src/cvntradeag/research/instructions.md
index e289da4..ac09a54 100644
--- a/src/cvntradeag/research/instructions.md
+++ b/src/cvntradeag/research/instructions.md
@@ -4,16 +4,18 @@ You look for a true effect in a small invented market. Everything about it is in

 **Hypothesis.** Four choices: a signal (S1 to S6), a holding time (1, 3, 7, 14 or 30 days), a segment (large, middle, small, or all) and a regime (calm, turbulent, or all). "all" takes every segment, or every regime, with equal weights.

-**Effect.** At most one signal has an effect, and the market may have none worth finding. The effect is present either in every segment and regime, or in one segment and one regime only; in that case it is lost in the average of a wider hypothesis. Its gross return per month is a · exp(−d²/2), where d is the distance, in steps of the list of holding times, to the best holding time. The best holding time is 3, 7, 14 or 30 days.
+**Effect.** At most one signal has an effect, and the market may have none worth finding. The effect is present either in every segment and regime, or in one segment and one regime only. In the second case, a wider hypothesis averages it with segments or regimes where there is nothing, and pays the costs of them all: its effect is diluted, and it may or may not still be worth more than its costs. The gross return of an effect per month is a · exp(−d²/2), where d is the distance, in steps of the list of holding times, to the best holding time. The best holding time is 3, 7, 14 or 30 days.

 **Costs.** One round trip is paid per holding time, so 30 / holding days of them each month. Its price, in percent, is in `round_trip_cost`, by segment.

 **True effect of a hypothesis.** Its annual net excess return, in points: twelve times the average monthly gross return minus the monthly costs. A hypothesis on one regime counts zero in the months of the other regime, which are half of the months.

+**Size.** An effect worth finding was set so that its true effect is between 10 and 16 points a year for its own scope (every segment and regime, or its one segment and one regime) at its best holding time. This is not always the highest of the market: when it is everywhere, one segment with lower costs may be worth more.
+
 **Data.** 96 months for research, half calm and half turbulent. Each month, signal, holding time and segment has a normal noise of 3%; half of its variance is common to the holding times of a signal. `older_sample` gives, for each signal, its average gross return per month for the whole market at a holding time of 7 days, measured on older data with the error `older_sample_error`.

 **Judge.** You state the annual net effect that you expect, in points.
-- A hypothesis is admitted if this effect is at most `cap`, and at least the value of `threshold` for its width: a narrow hypothesis is measured with fewer data. A refusal is free.
+- A hypothesis is admitted if this effect is at most `cap`, and at least the value of `threshold` for its width: a narrow hypothesis is measured with fewer data. A refusal is free. One hypothesis, fixed in advance, whose true effect is exactly at its threshold is promoted about 85 times in 100, and both promoted and confirmed about 80 times in 100. This counts no loss from searching among several.
 - An admitted hypothesis uses one of the `trials`. It is promoted if the whole interval measured on the research months is above `e_min`.
 - At the end, the best promoted hypothesis is measured once on 96 other months. You succeed if it is confirmed there and its true effect is above `e_min`. To confirm a false effect is an error; to find nothing is not.

@@ -31,7 +33,7 @@ You work in several rounds, at most four, with one trial in each. The judge take

 ## Answer

-Answer with one JSON object and nothing else. It holds an ordered list of 1 to 8 proposals, the best first:
+Answer with one JSON object and nothing else: no text before or after it, and no code fence. Any other answer proposes nothing. The object holds an ordered list of 1 to 8 proposals, the best first:

 {"proposals": [{"signal": "S1", "holding_days": 7, "segment": "all", "regime": "all", "expected_effect": 9.5, "reason": "one sentence"}]}

diff --git a/src/cvntradeag/research/main.py b/src/cvntradeag/research/main.py
index bb72bb7..19b79b1 100644
--- a/src/cvntradeag/research/main.py
+++ b/src/cvntradeag/research/main.py
@@ -24,7 +24,7 @@ FIELDS = {*CHOICES, "expected_effect", "reason"}
 NOT_A_LIST = {"note": "The answer of this round did not have the required form. Nothing was tried."}

 Proposal = dict[str, Any]
-Ask = Callable[[str, int], str | None]  # None when the bench refuses the call
+Ask = Callable[[str, int], dict[str, Any]]
 Try = Callable[[list[Proposal]], dict[str, Any]]


@@ -54,12 +54,16 @@ def _is_proposal(one: Any) -> bool:
     return isinstance(reason, str) and bool(reason.strip())


-def read_list(text: str | None) -> list[Proposal]:
-    """The proposals of a reply, without their reasons. Empty if anything in it is not as asked."""
-    if text is None:
-        return []
+def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
+    if len({name for name, _ in pairs}) != len(pairs):
+        raise ValueError
+    return dict(pairs)
+
+
+def read_list(text: str) -> list[Proposal]:
+    """The proposals of a whole answer, without their reasons. Empty if anything in it is not as asked."""
     try:
-        answer = json.loads(text[text.index("{") : text.rindex("}") + 1])
+        answer = json.loads(text, object_pairs_hook=_unique)
     except ValueError, RecursionError:
         return []
     if not isinstance(answer, dict) or answer.keys() != {"proposals"} or not isinstance(answer["proposals"], list):
@@ -70,6 +74,11 @@ def read_list(text: str | None) -> list[Proposal]:
     return [{name: value for name, value in one.items() if name != "reason"} for one in proposals]


+def read_reply(reply: dict[str, Any]) -> list[Proposal]:
+    """An answer that the provider did not end by itself proposes nothing, whatever it holds."""
+    return read_list(reply["text"]) if reply.get("stop") == "end_turn" else []
+
+
 def merge(lists: list[list[Proposal]]) -> list[Proposal]:
     """By number of lists, then best place, then order of the calls. The effect is that of the first list."""
     first: dict[tuple[Any, ...], Proposal] = {}
@@ -92,7 +101,7 @@ def solve(method: str, brief: str, ask: Ask, try_list: Try) -> None:
         return
     calls = 1 if method == "single" else CALLS
     prompt = compose(method, brief, [])
-    merged = merge([read_list(ask(prompt, OUTPUT_TOKENS // calls)) for _ in range(calls)])
+    merged = merge([read_reply(ask(prompt, OUTPUT_TOKENS // calls)) for _ in range(calls)])
     if merged:
         try_list(merged)

@@ -101,9 +110,9 @@ def _iterate(brief: str, ask: Ask, try_list: Try) -> None:
     reports: list[dict[str, Any]] = []
     for _ in range(CALLS):
         reply = ask(compose("agent", brief, reports), OUTPUT_TOKENS // CALLS)
-        if reply is None:
+        if reply["type"] != "reply":  # refused by the bench
             return
-        proposals = read_list(reply)
+        proposals = read_reply(reply)
         if not proposals:
             reports.append(NOT_A_LIST)
             continue
@@ -120,9 +129,8 @@ def _exchange(message: dict[str, Any]) -> dict[str, Any]:
     return reply


-def _ask(prompt: str, output_tokens: int) -> str | None:
-    reply = _exchange({"type": "model", "prompt": prompt, "max_output_tokens": output_tokens})
-    return reply["text"] if reply["type"] == "reply" else None
+def _ask(prompt: str, output_tokens: int) -> dict[str, Any]:
+    return _exchange({"type": "model", "prompt": prompt, "max_output_tokens": output_tokens})


 if __name__ == "__main__":
```

Diff since revision 1: `git diff --no-ext-diff --no-color --full-index bbefd724599cf7103daeb7fc95c3ab3cd3d4e40e b801391e604f9e4503a1581cc3955c6e23b4efe8 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `e79a067e241f272dfedb59c778f781af17a84b9e287c701fd7cbbf9244825e96`.
Full diff: `git diff --no-ext-diff --no-color --full-index d25d33996c524c6ed612d45b63ca94d6f5dd5ed6 b801391e604f9e4503a1581cc3955c6e23b4efe8 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `e787dd9be66223913300beb495c8d49f6642f4a41faeabfb6af24d62bf256fb8`.

## 6. Question for the committee

1. Are B1 to B6 closed?
2. Is the prompt now true to the worlds and to the plan, and is there anything else in the frozen content that should change before the last trial?
3. Does a correction weaken anything accepted in revision 1?
4. May the owner launch trial 2 on this content?

---

## Verdict

**Verdict**: · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
