# PR review — `CVN-N018-EG-S08` — PR #35 — Benchmark of an agent that iterates

**Story**: `CVN-N018-EG-S08` · **PR**: #35 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EG-S08-iteration-plan.md`, revision 3, `PASSED` by session `cdedec33` · **Date**: 2027-01-01 · **Revision**: 3 (differential), before trial 2 · **Size**: 512 lines, ~7,400 tokens
**Reviewed base**: `d25d33996c524c6ed612d45b63ca94d6f5dd5ed6` · **Reviewed content**: commit `e81673be20fad03f25f8f7b0d21278d4e2ad20e1`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every world, effect and interval is invented.
>
> **Size.** Above the limit of a differential revision: five blockers are corrected, and every change of the production code is given whole; the changed tests are in the PR.

**What is asked.** Trial 2 is the last one allowed. This review comes before it, so that no correction is found once it is paid. A `PASSED` here says that trial 2 may be launched on this content. **It does not allow the merge**: after the trial, a short revision 4 gives its reading, and asks for the merge.

**Previous reviews**: revision 1, session `7d715502`, `meeting#335`, `REJECTED`, six blockers. Revision 2, session `099eaf1c`, `meeting#338`, `REJECTED`, five blockers; dossier digest `99eb6ff2df6a497e102d0f4d425e32c0acb067a4ec31c467fc0d9e04158a5b89`, reviewed head `6da7b9eadc828157547963396a62617fd9296b70`. It found the six examples of revision 1 corrected.

| Finding of `099eaf1c` | Treatment | Test |
|---|---|---|
| **B1.** A timeout can hide a judgement that informed a later prompt | The replay notes the calls, trials and refusals after each message of the method (E1). A completed attempt must be at the last of these moments; one that the bench ended must be at one of them. A trial can be missing only when no later call was made | An invalid and a cut fourth answer, with and without the third trial; a fourth list not yet sent; a fourth call without an answer; each for a timeout and for a container failure |
| **B2.** The first trial can disappear from both counters | Its commit, its measurement and its bill for each method are written in `m1b.py`, from the published trace. The budget cannot be read, so nothing can be paid, unless its 27 assigned attempts are completed, pass the strict check of M0 and cost exactly this (E2). Trial 1 can no longer be launched, read or scored: trial 2 is the only one left | Ten losses or changes: last pair, first pair, one end file, the folder, the assignment, a shorter assignment, another commit, another bill, an impossible reservation, the measurement. A loss during trial 2 stops it |
| **B3.** The reason of the end bypasses the check of the key | The client accepts a closed list of reasons (E3). Anything else is an unusable reply: recorded as received, without its content, and not passed on. The two free texts are still searched for the key | The key as the reason, alone and inside a text: record, message to the container and log, through the real client and the real bench |
| **B4.** A missing reason can turn an undetermined trial into an accepted one | The reader requires a reason of the same list for every reply, whatever the outcome. An attempt whose cost is known must have an end that is possible with a known cost. A timeout must have reached the deadline (E1) | The 27 attempts of the report, with six wrong reasons; a won attempt with seven ends that its record contradicts; the deadline on both sides |
| **B5.** A conversion can admit an effect outside the limits | The number of the answer is read as a decimal and goes on as a text, through the merge, the transport, the judge, the record and the replay. The judge accepts a text only (E4) | The four rows of the report and exponents, on both sides of both limits, for the three methods, up to the outcome |
| R1. Rounded thresholds in the brief | The brief gives the thresholds of the judge with all their digits: 8.9155, 6.89, 13.978 and 10.4697 | `test_the_brief_gives_the_thresholds_of_the_judge` |
| R2. The exact commit of the run | Unchanged: the owner merges nothing else between this PR and the run, and launches from the merged commit | *(process)* |

## 1. What changed since revision 2

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `CLAUDE.md` | +1/−1 | low | `score trial-2` |
| `documentation/stories/CVN-N018-EG-S08.md` | +1/−0 | low | Record of the second review |
| `src/cvntradeag/bench.py` | +4/−0 | critical | E3. The closed list of the ends of a reply |
| `src/cvntradeag/client.py` | +5/−5 | critical | E3 |
| `src/cvntradeag/contribution.py` | +39/−14 | critical | E1 |
| `src/cvntradeag/m1b.py` | +56/−31 | critical | E2 |
| `src/cvntradeag/references.py` | +1/−1 | low | The effect goes to the judge as a text |
| `src/cvntradeag/research/main.py` | +11/−5 | critical | E4. Frozen content |
| `src/cvntradeag/worlds.py` | +16/−7 | critical | E4. Frozen content |
| `tests/benchmark.py` | +11/−4 | control | Answers written with the exact digits of a number |
| `tests/test_client.py` | +23/−2 | control | B3 |
| `tests/test_contribution.py` | +65/−0 | control | B1, B4 |
| `tests/test_m1b.py` | +125/−36 | control | B2 |
| `tests/test_research.py` | +50/−6 | control | B5, exact thresholds |
| `tests/test_worlds.py` | +7/−4 | control | B5, at the door of the judge |

This dossier, rewritten, is left out of the inventory. Two assertions changed their meaning: a proposal whose effect is a text was malformed for the judge, and is now the only accepted form; a change of the frozen content led to trial 2, and now stops, since trial 2 is the last one.

**Maintenance delta** since revision 2: `production +132/−63 | tests +281/−52 | docs +2/−1 | files +0/−0 | dependencies +0/−0`.

Unchanged: the instructions, the worlds and their observations, the limits, the merging rule, the readings and their thresholds, the journal, the import exception. The brief changes by the digits of its thresholds only.

## 2. Trial 1 and trial 2

- **Trial 1** has used one of the two trials and 2.77 USD. It proves nothing under the new rules, and is not read again.
- **The figures of trial 1 in the code come from the trace that the owner gave.** Nobody but the owner opens its folder. The check was tried on a complete trial written offline by the code of commit `c8be378`: refused with the real figures, accepted with its own. If the real folder does not match, the command stops with `first_trial_lost` before any call.
- **Trial 2** uses the same 18 visible worlds. It may start: 2.77 + 5 is below 10 USD. The budget is checked before each attempt.
- **No correction comes from a result of trial 1.** All come from the reviews.

## 3. Departures from the plan

One is new; the others were accepted by the earlier sessions.
- **The code knows the first trial** (§3.1, §3.8): the plan gives the records as the only source of what was spent. They stay so; the constant only refuses records that are not whole. It goes away with the commands of M1b.

`m1b.py` and `tests/test_m1b.py` pass 400 and 500 lines, the sizes at which a file is reviewed. The check of trial 1 belongs with the budget that it protects.

## 4. Tests and evidence

- **Whole suite, locally**: 1,078 tests and 137 tests of the scripts.
- **Broken rules**: 98 changes made one at a time in a copy, 18 of them new. All 98 are detected.
- **Longest attempt of the agent**, with the longer brief: 52,320 input tokens if each call used its whole reservation, for a ceiling of 60,000.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails for the missing evidence block (G3, G5).
- **CodeRabbit**: no remark on the corrections. Its earlier remark on the size note of this dossier is followed.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.**
- A reason that the provider would add to its list makes the attempt `no_evidence`, and so stops the trial or the run. Our requests have no tool, no stop sequence and no output format, which the other known reasons need.
- A damaged record whose reason is replaced by another one of the list is not detected. Nobody but the owner can write there.
- The journal protects against an accidental loss, not against someone who edits both the journal and the folder.

## 5. Critical excerpts

**E1** — the evidence.

```diff
diff --git a/src/cvntradeag/contribution.py b/src/cvntradeag/contribution.py
index 58e00a6..c5f50d0 100644
--- a/src/cvntradeag/contribution.py
+++ b/src/cvntradeag/contribution.py
@@ -19,6 +19,8 @@ from typing import Any

 from cvntradeag.attempts import COMPLETED, Row
 from cvntradeag.bench import (
+    CUT,
+    STOPS,
     AttemptEnded,
     Broker,
     Model,
@@ -40,7 +42,8 @@ UNKNOWN_BILLS = 3  # a tolerance declared in advance, for failures of the provid
 DRAWS, SEED, LOW, HIGH = 10_000, "m1b-bootstrap", 500, 9_499  # positions of the 501st and of the 9,500th value
 SAFETY = Fraction(5, 4)
 CRITICAL = ("order_refused", "type_refused")  # a message that the bench forbids: it ends the attempt
-CUT = ("max_tokens", "model_context_window_exceeded")  # why the provider stopped a reply before its end
+# The only ends of an attempt whose cost is known. Any other one says that a reply, or its price, is not.
+ENDS = (COMPLETED, "timeout", "forbidden_request", "invalid_output", "method_error", "container_error")


 class State(StrEnum):
@@ -96,7 +99,8 @@ def _is_judged(row: Row, world: World) -> bool:
 def _follows_protocol(batch: Mapping[str, Any], row: Row, world: World) -> bool:
     """The method, given the recorded replies again, makes the recorded calls and trials, and ends where it ended.

-    An attempt that the bench ended may lack what its method had not yet sent: the last list of proposals.
+    An attempt that the bench ended must be a beginning of this: its calls, trials and refusals are those of one moment.
+    So a trial may be missing after the last call, never before it: the method may have used its report.
     """
     assert row.record is not None
     record, limits, judge = row.record, read_limits(batch), Judge(world, row.attempt.method)
@@ -111,19 +115,38 @@ def _follows_protocol(batch: Mapping[str, Any], row: Row, world: World) -> bool:

     calls = allowed_calls(row.attempt.method, limits)
     broker = Broker(Model(batch["model"]["name"], {}, answer), limits, calls, math.inf, judge)
+    moments = [(0, 0, 0)]  # calls, trials and refusals, after each message of the method
+
+    def note(told: dict[str, Any]) -> dict[str, Any]:
+        moments.append((len(broker.exchanges), len(judge.requests), len(broker.refusals)))
+        return told
+
     with suppress(AttemptEnded):  # by a call that has no recorded answer: it stays in `broker.exchanges`
-        solve(row.attempt.method, world.brief(), broker.ask, broker.try_proposals)
-    requests = json.loads(json.dumps(judge.requests))
-    refusals = [code for code in record["refusals"] if code not in CRITICAL]
-    made = (record["judgement"]["requests"], refusals)
-    if row.outcome == COMPLETED:
-        is_same = broker.exchanges == recorded and made == (requests, broker.refusals)
-        return is_same and record["output"] is None
-    if broker.exchanges[: len(recorded)] != recorded:
+        solve(
+            row.attempt.method,
+            world.brief(),
+            lambda prompt, tokens: note(broker.ask(prompt, tokens)),
+            lambda proposals: note(broker.try_proposals(proposals)),
+        )
+    note({})
+    requests, refusals = record["judgement"]["requests"], [one for one in record["refusals"] if one not in CRITICAL]
+    moment = (len(recorded), len(requests), len(refusals))
+    return (
+        moment in (moments[-1:] if row.outcome == COMPLETED else moments)
+        and broker.exchanges[: moment[0]] == recorded
+        and json.loads(json.dumps(judge.requests[: moment[1]])) == requests
+        and broker.refusals[: moment[2]] == refusals
+    )
+
+
+def _has_known_end(batch: Mapping[str, Any], row: Row) -> bool:
+    """Of each reply, in the words of the provider, and of the attempt: the bench can have written this record."""
+    assert row.record is not None
+    replies = [one["reply"] for one in row.record["exchanges"] if one["reply"] is not None]
+    if any(reply.get("stop") not in STOPS for reply in replies) or row.record["output"] is not None:
         return False
-    if recorded and recorded[-1]["reply"] is None:  # everything before this call was done
-        return made == (requests, broker.refusals)
-    return made[0] in (requests, requests[:-1]) and made[1] in (broker.refusals, broker.refusals[:-1])
+    is_late = row.record["seconds"] >= read_limits(batch).seconds
+    return (row.record["cost"] is None or row.outcome in ENDS) and (row.outcome != "timeout" or is_late)


 def _has_known_refusals(row: Row) -> bool:
@@ -152,7 +175,9 @@ def _has_unknown_bill(batch: Mapping[str, Any], row: Row) -> bool:


 def read_state(batch: Mapping[str, Any], row: Row, world: World) -> State:
-    if row.record is None or not _is_judged(row, world) or not _has_known_refusals(row):
+    if row.record is None or not _is_judged(row, world):
+        return State.NO_EVIDENCE
+    if not _has_known_end(batch, row) or not _has_known_refusals(row):
         return State.NO_EVIDENCE
     state = State.WHOLE if conforms(batch, row) else State.UNKNOWN_BILL
     if state == State.UNKNOWN_BILL and not _has_unknown_bill(batch, row):
```

**E2** — the first trial, the budget and the launches.

```diff
diff --git a/src/cvntradeag/m1b.py b/src/cvntradeag/m1b.py
index 48513f3..c358269 100644
--- a/src/cvntradeag/m1b.py
+++ b/src/cvntradeag/m1b.py
@@ -24,8 +24,8 @@ from pathlib import Path
 from typing import Any

 from cvntradeag import client, contribution, m0, references, worlds
-from cvntradeag.attempts import Attempt, BenchError, Row, read_batch
-from cvntradeag.bench import Client, Limits, Model, check_image, run_attempts
+from cvntradeag.attempts import COMPLETED, Attempt, BenchError, Row, read_batch
+from cvntradeag.bench import Client, Limits, Model, check_image, conforms, run_attempts
 from cvntradeag.contribution import METHODS, Outcome, Result, State, read_attempt, read_state
 from cvntradeag.log import log_event, show_logs
 from cvntradeag.research import main as research
@@ -38,6 +38,12 @@ TRIAL_WORLDS = {"broad": 6, "local": 12}
 RUN_WORLDS = {"broad": 16, "local": 32, "weak": 6, "none": 6}
 # The worlds of the trial where each other method runs once, only to show that it works and what it costs.
 SINGLE_ON, AGENT_ON = (1, 2, 7, 8, 9, 10), (3, 11, 12)
+# The first trial, of 2027-01-01, has no journal: what it was and what it cost are written here.
+FIRST_TRIAL = {
+    "commit": "c8be3782688b13e176ff6f372f75a20cd86aa353",  # pragma: allowlist secret -- a public commit
+    "measurement": "0.023632",
+    "billed": {"single": "0.2008", "independent": "2.3730", "agent": "0.1721"},
+}
 # What may not change between the accepted trial and the run, with the limits and the model.
 FROZEN = ("worlds.py", "admission.py", "verdict.py", "charter.py", "research/main.py", "research/instructions.md")

@@ -121,8 +127,41 @@ def _is_continuous(folder: Path, rows: Sequence[Row]) -> bool:
     return [row.attempt.id for row in rows if row.outcome != "not_started"] == _read_journal(folder)


+def check_first_trial() -> None:
+    """Nothing more is paid unless all its files are there: it used one trial of two, and a part of their budget.
+
+    It proves nothing else. Its format is that of its time, without the reason for the end of each reply.
+    """
+    envelope = ROOT / "trial"
+    try:
+        batch, rows = m0.read_json(envelope / "trial-1" / "batch.json"), read_batch(envelope / "trial-1")
+        found = {
+            "commit": batch["commit"],
+            "measurement": m0.read_json(envelope / "measurement-1" / "measurement.end.json")["cost"],
+            "billed": {
+                method: _usd(
+                    sum(
+                        (Decimal(one.record["cost"]) for one in rows if one.attempt.method == method and one.record),
+                        Decimal(0),
+                    )
+                )
+                for method in METHODS
+            },
+        }
+        is_whole = all(row.outcome == COMPLETED and conforms(batch, row) for row in rows)
+    except OSError, ValueError, KeyError, TypeError, ArithmeticError:
+        raise BenchError("first_trial_lost") from None
+    if (
+        not is_whole
+        or found != FIRST_TRIAL
+        or [row.attempt for row in rows] != assign("trial", list(make_worlds("trial", "")))
+    ):
+        raise BenchError("first_trial_lost")
+
+
 def _read_spent(envelope: Path) -> Decimal:
     """From the records, with the full allowance of each attempt whose files are lost."""
+    check_first_trial()
     lost = 0
     for path in envelope.glob("*.started"):
         folder = path.with_suffix("")
@@ -234,33 +273,19 @@ def _open_envelope(kind: str) -> Iterator[Path]:
         yield envelope


-def _find_trials() -> list[Path]:
-    """Those that were assigned."""
-    folders = (ROOT / "trial" / name for name in ("trial-1", "trial-2"))
-    return [folder for folder in folders if (folder / "batch.json").exists()]
-
-
 def _choose_trial(envelope: Path) -> Path:
-    """The trial to launch or to go on with, or the reason why there is none."""
-    done = _find_trials()
-    if not done:
-        return envelope / "trial-1"
-    last = done[-1]
-    drawn, batch, rows = read_folder(last)
-    is_whole = _is_continuous(last, rows) and State.NO_EVIDENCE not in _read_states(drawn, batch, rows)
+    """The second trial, which is the last one: to launch or to go on with. Otherwise, the reason why it cannot be."""
+    folder = envelope / "trial-2"
+    if not (folder / "batch.json").exists():
+        spent = _read_spent(envelope)
+        if spent + max(TRIAL_COST, spent) > BUDGETS["trial"]:
+            raise BenchError("budget_exceeded")
+        return folder
+    drawn, batch, rows = read_folder(folder)
+    is_whole = _is_continuous(folder, rows) and State.NO_EVIDENCE not in _read_states(drawn, batch, rows)
     if batch["commit"] == _git("rev-parse", "HEAD") and _is_open(rows) and is_whole:
-        return last
-    reading = contribution.read_trial(read_results(drawn, batch, rows))
-    if reading in ("too_easy", "too_hard"):
-        raise BenchError(f"trial_{reading}")
-    if reading == "accepted" and batch["frozen"] == frozen_hash():
-        raise BenchError("trial_accepted")
-    if len(done) == 2:
-        raise BenchError("trials_exhausted")
-    spent = _read_spent(envelope)
-    if spent + max(TRIAL_COST, spent) > BUDGETS["trial"]:
-        raise BenchError("budget_exceeded")
-    return envelope / "trial-2"
+        return folder
+    raise BenchError(f"trial_{contribution.read_trial(read_results(drawn, batch, rows))}")


 def trial(call: Client) -> None:
@@ -272,10 +297,10 @@ def trial(call: Client) -> None:

 def check_launch() -> None:
     """The run needs an accepted trial of the same worlds, prompts and limits, and a projection within its budget."""
-    trials = _find_trials()
-    if not trials:
+    folder = ROOT / "trial" / "trial-2"
+    if not (folder / "batch.json").exists():
         raise BenchError("trial_not_accepted")
-    drawn, batch, rows = read_folder(trials[-1])
+    drawn, batch, rows = read_folder(folder)
     results = read_results(drawn, batch, rows)
     if contribution.read_trial(results) != "accepted":
         raise BenchError("trial_not_accepted")
@@ -393,7 +418,7 @@ def main(arguments: list[str]) -> int:
         command = commands.add_parser(name, help=f"{text}; calls the real model and costs money")
         command.add_argument("--key", type=Path, required=True, help="private file that holds the key")
     command = commands.add_parser("score", help="read the records again, without any call")
-    command.add_argument("name", choices=("trial-1", "trial-2", "run-1"))
+    command.add_argument("name", choices=("trial-2", "run-1"))
     options = parser.parse_args(arguments)
     show_logs()
     try:
```

**E3** — the client and the closed list.

```diff
diff --git a/src/cvntradeag/bench.py b/src/cvntradeag/bench.py
index b74dc8b..83294f0 100644
--- a/src/cvntradeag/bench.py
+++ b/src/cvntradeag/bench.py
@@ -86,6 +86,10 @@ class ModelRequest:
     timeout: float  # seconds left; the client must respect it


+CUT = ("max_tokens", "model_context_window_exceeded")  # the provider stopped the reply before its end
+STOPS = ("end_turn", "refusal", *CUT)  # every reason that a request without a tool or a stop sequence can receive
+
+
 @dataclass(frozen=True)
 class ModelReply:
     model: str
diff --git a/src/cvntradeag/client.py b/src/cvntradeag/client.py
index f0cae78..5fd2343 100644
--- a/src/cvntradeag/client.py
+++ b/src/cvntradeag/client.py
@@ -12,7 +12,7 @@ from pathlib import Path
 from typing import Any

 from cvntradeag.attempts import BenchError
-from cvntradeag.bench import Client, ModelError, ModelReply, ModelRequest, UnusableReply, is_in_git
+from cvntradeag.bench import STOPS, Client, ModelError, ModelReply, ModelRequest, UnusableReply, is_in_git
 from cvntradeag.log import log_event

 HOST = "api.anthropic.com"
@@ -70,7 +70,7 @@ def _call(key: str, request: ModelRequest) -> ModelReply:
         reply = _read(json.loads(content))
     except ValueError, KeyError, TypeError, AttributeError, RecursionError:
         raise _failure("unreadable", UnusableReply) from None
-    if key in reply.text or key in reply.model:  # both are recorded, and the text goes to the container
+    if key in reply.text or key in reply.model:  # the two free texts of a reply, both recorded
         raise _failure("key_in_reply", UnusableReply)
     return reply

@@ -89,10 +89,10 @@ def _read(reply: Any) -> ModelReply:
     # The prices of a batch are those of uncached tokens: with any other, the cost is unknown.
     cached = usage.get("cache_creation_input_tokens") or usage.get("cache_read_input_tokens")
     sent, received = None if cached else usage.get("input_tokens"), usage.get("output_tokens")
-    if {type(reply["model"]), type(reply["stop_reason"])} != {str} or any(
-        type(count) not in (int, type(None)) for count in (sent, received)
-    ):
+    if type(reply["model"]) is not str or any(type(count) not in (int, type(None)) for count in (sent, received)):
         raise TypeError
+    if reply["stop_reason"] not in STOPS:  # recorded and sent to the container: never a text that we do not know
+        raise ValueError
     return ModelReply(reply["model"], text, sent, received, reply["stop_reason"])
```

**E4** — the number of an answer, the judge and the brief: what trial 2 will freeze.

```diff
diff --git a/src/cvntradeag/references.py b/src/cvntradeag/references.py
index 6a0d031..d48c7c6 100644
--- a/src/cvntradeag/references.py
+++ b/src/cvntradeag/references.py
@@ -110,7 +110,7 @@ def play(world: World, feedback: bool) -> Judge:
             if SCOPES[number]._replace(signal=signal) not in judge.trials
         )
         choice = SCOPES[number]._replace(signal=signal)
-        judge.answer([{**choice._asdict(), "expected_effect": float(threshold(choice))}])
+        judge.answer([{**choice._asdict(), "expected_effect": str(threshold(choice))}])
         if feedback:
             shown = [value for values in world.gross_table(signal).values() for value in values]
             nothing = _misfit(shown, [0.0] * len(shown))
diff --git a/src/cvntradeag/research/main.py b/src/cvntradeag/research/main.py
index 19b79b1..0d70381 100644
--- a/src/cvntradeag/research/main.py
+++ b/src/cvntradeag/research/main.py
@@ -8,6 +8,7 @@ import json
 import re
 import sys
 from collections.abc import Callable
+from decimal import Decimal
 from pathlib import Path
 from typing import Any

@@ -49,7 +50,7 @@ def _is_proposal(one: Any) -> bool:
     if any(type(one[name]) is not type(known[0]) or one[name] not in known for name, known in CHOICES.items()):
         return False
     effect, reason = one["expected_effect"], one["reason"]
-    if type(effect) not in (int, float) or not abs(effect) <= 1000:  # false for a NaN
+    if type(effect) not in (int, Decimal) or not -1000 <= effect <= 1000:  # a NaN or an infinity is a `float`
         return False
     return isinstance(reason, str) and bool(reason.strip())

@@ -61,17 +62,22 @@ def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:


 def read_list(text: str) -> list[Proposal]:
-    """The proposals of a whole answer, without their reasons. Empty if anything in it is not as asked."""
+    """The proposals of a whole answer, without their reasons. Empty if anything in it is not as asked.
+
+    An expected effect goes on as a text, with every digit of the answer: rounded, it could cross a limit of the judge.
+    """
     try:
-        answer = json.loads(text, object_pairs_hook=_unique)
-    except ValueError, RecursionError:
+        answer = json.loads(text, object_pairs_hook=_unique, parse_float=Decimal)
+    except ValueError, ArithmeticError, RecursionError:  # the second one: an exponent beyond any decimal
         return []
     if not isinstance(answer, dict) or answer.keys() != {"proposals"} or not isinstance(answer["proposals"], list):
         return []
     proposals = answer["proposals"]
     if not 1 <= len(proposals) <= MAX_PROPOSALS or not all(map(_is_proposal, proposals)):
         return []
-    return [{name: value for name, value in one.items() if name != "reason"} for one in proposals]
+    return [
+        {**{name: one[name] for name in CHOICES}, "expected_effect": str(one["expected_effect"])} for one in proposals
+    ]


 def read_reply(reply: dict[str, Any]) -> list[Proposal]:
diff --git a/src/cvntradeag/worlds.py b/src/cvntradeag/worlds.py
index 6b0206c..ebc4e26 100644
--- a/src/cvntradeag/worlds.py
+++ b/src/cvntradeag/worlds.py
@@ -198,9 +198,7 @@ class World:
             "round_trip_cost": ROUND_TRIP,
             "e_min": E_MIN,
             "cap": float(CHARTER.caps[FAMILY]),
-            "threshold": {
-                name: float(round(threshold(Hypothesis(SIGNALS[0], 1, *scope)), 2)) for name, scope in scopes.items()
-            },
+            "threshold": {name: float(threshold(Hypothesis(SIGNALS[0], 1, *scope))) for name, scope in scopes.items()},
             "trials": TRIALS,
         }
         return json.dumps(content, separators=(",", ":"))
@@ -217,6 +215,17 @@ def confirm(world: World, hypothesis: Hypothesis) -> bool:
     return _judge(world, "confirm", CONFIRMATION_WIDTH, hypothesis)[0] == Verdict.PROMOTE


+def _read_effect(text: Any) -> Decimal | None:
+    """A text, because a binary number has already lost the digits that separate it from a limit."""
+    if type(text) is not str:
+        return None
+    try:
+        effect = Decimal(text)
+        return effect if -1000 <= effect <= 1000 else None
+    except ArithmeticError:  # not a number
+        return None
+
+
 def read_proposals(proposals: Any) -> list[tuple[Hypothesis, Decimal]] | None:
     """None: not a list of proposals. A method runs outside the judge, so that nothing is taken on trust."""
     if type(proposals) is not list or not 1 <= len(proposals) <= MAX_PROPOSALS:
@@ -225,13 +234,13 @@ def read_proposals(proposals: Any) -> list[tuple[Hypothesis, Decimal]] | None:
     for one in proposals:
         if type(one) is not dict or one.keys() != {*Hypothesis._fields, "expected_effect"}:
             return None
-        effect = one["expected_effect"]
+        effect = _read_effect(one["expected_effect"])
         parts = [one[name] for name in Hypothesis._fields]
-        if [type(part) for part in parts] != [str, int, str, str] or type(effect) not in (int, float):
+        if effect is None or [type(part) for part in parts] != [str, int, str, str]:
             return None
-        if Hypothesis(*parts) not in HYPOTHESES or not abs(effect) <= 1000:  # false for a NaN
+        if Hypothesis(*parts) not in HYPOTHESES:
             return None
-        read.append((Hypothesis(*parts), Decimal(repr(effect))))
+        read.append((Hypothesis(*parts), effect))
     return read
```

Diff since revision 2: `git diff --no-ext-diff --no-color --full-index 6da7b9eadc828157547963396a62617fd9296b70 e81673be20fad03f25f8f7b0d21278d4e2ad20e1 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `19ede780ce2504267d5e84cfad9d735cc850b6b0dd28ae4fa0502e55e847ae6c`.
Full diff: `git diff --no-ext-diff --no-color --full-index d25d33996c524c6ed612d45b63ca94d6f5dd5ed6 e81673be20fad03f25f8f7b0d21278d4e2ad20e1 -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `2d565687a3872c0ccb86a3edbfe4a4bb7fa9935eb52ee445bde2af40238cb529`.

## 6. Question for the committee

1. Are B1 to B5 of session `099eaf1c` closed, including on the paths beside their examples?
2. Is there anything left in the frozen content that should change before the last trial?
3. Does a correction weaken anything accepted earlier?
4. May the owner launch trial 2 on this content?

---

## Verdict

**Verdict**: · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
