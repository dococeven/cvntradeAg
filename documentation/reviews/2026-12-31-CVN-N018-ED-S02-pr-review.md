# PR review — `CVN-N018-ED-S02` — PR #32 — Replay of the recorded decisions

**Story**: `CVN-N018-ED-S02` · **PR**: #32 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-ED-S02-replay-plan.md` · **Date**: 2026-12-31 · **Revision**: 1 · **Size**: 652 lines, ~8,400 tokens
**Reviewed base**: `11ed9037344ce91c4db42559b390a4479bb9eac4` · **Reviewed content**: commit `df89fe2635ad9bac52287fe1425e539ce9e559c6`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every effect and interval is invented.
>
> **Size.** Within the token budget of a critical control (9,000), above its line limit (600): the tests of the replay are given whole, because each refusal is proved there.

## 1. What changed

A recorded decision can be found again from its record: the recorded hypothesis is measured again by a function given by the caller, then judged again. The verdict must be the same; each bound within a tolerance. And every operation of the registry now refuses the lines of another version of the judge. The measure is still a dummy.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `CLAUDE.md` | +1/−1 | control | One sentence of the status |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +8/−1 | low | One obligation ticked, four carried |
| `documentation/process/COMMITTEE_CONTEXT.md` | +3/−2 | control | Version 12, in part 2 of the review file |
| `documentation/reviews/2026-12-31-CVN-N018-ED-S02-replay-plan.md` | +212/−0 | low | The approved plan |
| `documentation/stories/CVN-N018-ED-S01.md` | +3/−2 | low | Closing record of the previous Story |
| `documentation/stories/CVN-N018-ED-S02.md` | +36/−0 | low | Records, the owner's decision on Q1 included |
| `src/cvntradeag/journal.py` | +1/−1 | critical | E2 |
| `src/cvntradeag/registry.py` | +14/−11 | critical | E2, E3 |
| `src/cvntradeag/replay.py` | +44/−0 | critical | E1 |
| `tests/campaigns.py` | +9/−0 | control | E5 |
| `tests/controls/test_reception.py` | +2/−6 | control | E5: the leak check moves to a shared helper, same assertions |
| `tests/test_imports.py` | +2/−1 | control | E5: one more known exception to the lint rules, for `replay.py` |
| `tests/test_replay.py` | +336/−0 | control | E4 |

No control, assertion or validation is removed.

**Maintenance delta**: `production +59/−12 | tests +349/−7 | docs +263/−6 | files +4/−0 | dependencies +0/−0`

## 2. Sensitive paths touched

- `src/cvntradeag/replay.py`: new. It reads the registry and writes nothing.
- `src/cvntradeag/registry.py`: the version of the judge is compared before any rule; a trial keeps in memory its hypothesis, instead of the claim alone, and its evidence. The content of the recorded lines does not change.
- `src/cvntradeag/journal.py`: `replay` joins the modules that make the version of the judge, now eight.
- `tests/controls/test_reception.py`: E5. The frozen charter and the eleven reference verdicts do not change, and their hashes are still tested.
- `CLAUDE.md`, `COMMITTEE_CONTEXT.md`: what exists.

## 3. Conformance to the plan

| Plan item | Where | Status |
|---|---|---|
| Version compared after both hash chains and before any rule, in every line of both files, for every operation (§3.3) | E3; two tests in E4 | done |
| The measure receives the recorded hypothesis only, after the lock is freed (§3.4) | E1; E4 | done; it receives a copy (§5) |
| Verdict from the recorded reasons and the new evidence, compared first and exactly (§3.4) | E1; E4 | done |
| Each bound within 0.000001 point, included, whatever the decimal context (§3.4, Q1) | E1; E4 | done; accepted by the owner |
| The codes of the table of §3.4; no value in an error | E1; E4 | done |
| A confirmation is judged again from its record, never measured again (§3.4) | E1; E4 | done |
| The tolerance is part of the version of the judge (§3.4) | E2; E4 | done |
| Tests 1 to 9 (§7) | E4 | done |
| Boundary with the agents (§7, item 10) | The existing test reads `MODULES`, so it covers `replay` | done |
| Broken rules and exact fractions (§7, item 11) | §4 | done |
| Obligations for later Stories (§3.6) | `CLAUDE_CODE_SESSIONS.md` | done |

**Recommendations of the plan review** (session `c11f1642`):

| Recommendation | Treatment |
|---|---|
| Eight modules; show that the tolerance alone changes the version and stops the old campaign before any measure | Last test of E4, on a copy of the real modules, in another process |
| The eleven cases by their own path; a refusal has no debit and no measure | `test_the_reference_verdicts_are_replayed` |
| The trials returned are those of the locked snapshot | `test_a_measure_leaves_the_campaign_free_…`: a result added during a measure waits for the next replay |
| Record the decimal context and the comparison with exact fractions; the absolute return at zero | §4; `test_a_verdict_has_no_tolerance` |

## 4. Tests and evidence

- CI on the reviewed content: `qa` and `repo-hygiene` pass (run 53026634651). `guardrails` fails for the missing evidence block alone, as expected before this review.
- CodeRabbit: no comment on commit `c3fb399`, which holds everything but the last correction (the copy of §5).
- **Whole suite, locally**: 753 tests and 137 tests of the scripts.
- **Broken rules**: 154 changes made one at a time in a copy, 25 of them for this Story (a check of the version removed or limited to one file or one line, a rounding or a limit changed, a bound or a trial ignored, an error shown, the record compared with itself). The tests detect all 154; the unbroken copy passes. The 129 older ones were run on commit `c3fb399`, before the correction of §5, which touches `replay.py` alone; the 25 were run on the reviewed content.
- **Comparison of two bounds**, on the final function: `subtract` in a context of precision 28, rounding away from zero, without traps, then `<=`. Against exact fractions: 6,435,661 pairs, under caller contexts of precision 1 to 28, four roundings and three sets of traps. No difference.
- **Earlier checks run again**: the filter (2,640 requests) and the verdict rule (462 combinations of intervals) agree with their second writings; every field of whole campaigns spoiled in turn, and round trips under varied decimal contexts, pass.

No test reads real market data or sealed data, calls the network or needs a real key.

**What this does not show** (plan, §3.5). That a decision is right: the same measure is run twice (`CVN-N018-EE-S05`). That the data, the code of the strategy, the seed or the environment are the same: nothing produces the evidence yet (`CVN-N018-EC-S04`, `CVN-N018-EE-S01`). An empty result means that nothing was measured; the dry run must count (`CVN-N018-EA-S04`).

## 5. Departures from the plan

None on the rules. Two details:
- The measure receives a **copy** of the recorded hypothesis. The plan did not say it. Without it, a measure that changes the parameters would change the trials that the replay returns.
- `registry.py` stays at 400 lines, the size at which a module is reviewed.

## 6. Critical excerpts

**E1** — the replay, the whole module. `src/cvntradeag/replay.py`, lines 1–44:

```text
"""The replay of a campaign: the recorded hypotheses are measured and judged again (Need, K3).

It shows that a decision is reproducible, not that it is right: the same measure is run twice. It only reads the
registry, and logs nothing. The sealed data is never measured again: a confirmation is judged from its record.
"""

from collections.abc import Callable
from copy import deepcopy
from decimal import ROUND_UP, Context, Decimal

from cvntradeag.journal import RegistryError
from cvntradeag.registry import Hypothesis, Trial, held
from cvntradeag.verdict import Evidence, verdict

TOLERANCE = Decimal("0.000001")  # percentage points, included, on each bound; the verdict has none
# Rounded away from zero, a difference above the tolerance never comes down to it. The context of the caller could.
AWAY = Context(prec=28, rounding=ROUND_UP, traps=[])


def _bounds(evidence: Evidence) -> list[Decimal]:
    intervals = (evidence.excess, evidence.absolute)
    return [bound for interval in intervals if interval is not None for bound in (interval.lower, interval.upper)]


def _is_near(recorded: Decimal, measured: Decimal) -> bool:
    return AWAY.subtract(max(recorded, measured), min(recorded, measured)) <= TOLERANCE


def replay(campaign: str, measure: Callable[[Hypothesis], Evidence]) -> tuple[Trial, ...]:
    """The trials that were measured again, or an error at the first one that differs. Empty: nothing was measured."""
    with held(campaign) as open_one:  # every line is checked here: refusals and confirmations are judged again
        charter = open_one.state.rules()
        judged = [(trial, trial.evidence) for trial in open_one.state.trials.values() if trial.evidence is not None]
    # The lock is free: a long measure does not stop the campaign.
    for trial, recorded in judged:
        try:
            measured = measure(deepcopy(trial.hypothesis))  # whatever the measure does to it, the record is returned
        except Exception:  # noqa: BLE001 -- any error of the measure may quote the data; a coded one replaces it
            raise RegistryError("measure_failed") from None
        if verdict(charter, trial.reasons, measured) is not trial.verdict:
            raise RegistryError("verdict_not_reproduced")
        if not all(map(_is_near, _bounds(recorded), _bounds(measured), strict=True)):
            raise RegistryError("metric_not_reproduced")
    return tuple(trial for trial, _ in judged)
```

**E2** — the changes of the journal and of the registry.

```diff
diff --git a/src/cvntradeag/journal.py b/src/cvntradeag/journal.py
index afc88f8..920e808 100644
--- a/src/cvntradeag/journal.py
+++ b/src/cvntradeag/journal.py
@@ -28,7 +28,7 @@ create trigger no_update before update on line begin select raise(abort, 'append
 create trigger no_delete before delete on line begin select raise(abort, 'append_only'); end;
 commit;
 """
-MODULES = ("admission", "anchors", "charter", "journal", "reader", "registry", "verdict")
+MODULES = ("admission", "anchors", "charter", "journal", "reader", "registry", "replay", "verdict")
 JUDGE = hashlib.sha256(b"".join(Path(__file__).with_name(f"{name}.py").read_bytes() for name in MODULES)).hexdigest()


diff --git a/src/cvntradeag/registry.py b/src/cvntradeag/registry.py
index 6fe62d3..ed0ca8a 100644
--- a/src/cvntradeag/registry.py
+++ b/src/cvntradeag/registry.py
@@ -2,7 +2,7 @@

 One campaign has one folder, named after it under `ROOT` and created once: no operation takes a folder. Each operation
 holds the write lock, checks both files and adds one line, kept only if `State.apply` accepts it. The same function
-checks every line when the file is read. Nothing is logged: a line never leaves the registry (A0008).
+checks every line when the file is read. No other judge may go on with it. Nothing is logged (A0008).
 """

 import hashlib
@@ -21,7 +21,7 @@ from cvntradeag import admission
 from cvntradeag.admission import PREREQUISITES, Reason, Screening, is_finite, refusal_reasons, require
 from cvntradeag.anchors import CAMPAIGN, require_anchored
 from cvntradeag.charter import Charter, parse_charter
-from cvntradeag.journal import EMPTY, Journal, Line, RegistryError, create, is_sha256, locked
+from cvntradeag.journal import EMPTY, JUDGE, Journal, Line, RegistryError, create, is_sha256, locked
 from cvntradeag.verdict import Evidence, Interval, Verdict, excluded_effects, verdict

 # The home folder of the account, not the variable HOME: the caller cannot choose another place.
@@ -50,8 +50,9 @@ class Hypothesis:
 @dataclass(frozen=True)
 class Trial:
     number: int
-    claim: str
+    hypothesis: Hypothesis
     reasons: tuple[Reason, ...]  # as recorded at admission
+    evidence: Evidence | None = None  # of the research; that of a confirmation stays in its line
     verdict: Verdict | None = None
     failure: str | None = None

@@ -126,7 +127,7 @@ class State:
         return self.charter

     def trial_of(self, claim: str) -> Trial | None:
-        return next((trial for trial in self.trials.values() if trial.claim == claim), None)
+        return next((trial for trial in self.trials.values() if trial.hypothesis.claim == claim), None)

     def outcome(self, claim: str, reasons: Sequence[Reason]) -> str:
         if self.trial_of(claim):
@@ -141,14 +142,14 @@ class State:
             raise RegistryError("trial_not_open")
         return trial

-    def decision(self, trial: Trial, content: Mapping[str, Any]) -> Verdict:
-        """The verdict of a line, if its evidence is whole and gives that verdict."""
+    def decided(self, trial: Trial, content: Mapping[str, Any]) -> Trial:
+        """The trial with the result of a line, if the evidence is whole and gives the verdict of the line."""
         excess, absolute = (content["evidence"][name] for name in ("excess", "absolute"))
         evidence = Evidence(_interval(excess), None if absolute is None else _interval(absolute))
         decision = verdict(self.rules(), trial.reasons, evidence)
         named = (content["verdict"], content["excluded"])
         _refuse_if(named != (decision, list(excluded_effects(self.rules(), evidence))), "verdict_mismatch")
-        return decision
+        return replace(trial, evidence=evidence, verdict=decision)

     def trial_to_confirm(self, number: int) -> Trial:
         _refuse_if(type(number) is not int or number not in self.unconfirmed, "not_pending")
@@ -192,11 +193,11 @@ class State:
         _refuse_if(content["verdict"] != (Verdict.INFEASIBLE if outcome == "refused" else None), "verdict_mismatch")
         if outcome == "reserved":
             number = len(self.trials) + 1
-            self.trials[number] = Trial(number, claim, reasons)
+            self.trials[number] = Trial(number, hypothesis, reasons)

     def _judged(self, line: Line) -> None:
         trial = self.open_trial(line.content["trial"])
-        self.trials[trial.number] = replace(trial, verdict=self.decision(trial, line.content))
+        self.trials[trial.number] = self.decided(trial, line.content)

     def _failed(self, line: Line) -> None:
         trial = self.open_trial(line.content["trial"])
@@ -215,7 +216,7 @@ class State:
     def _confirmed(self, line: Line) -> None:
         confirmed = self.trial_to_confirm(line.content["trial"])
         _refuse_if(self.seen < len(ACCESSES), "opening_incomplete")
-        self.decision(confirmed, line.content)
+        self.decided(confirmed, line.content)
         self.unconfirmed = tuple(number for number in self.unconfirmed if number != confirmed.number)

     def _confirmation_failed(self, line: Line) -> None:
@@ -277,7 +278,7 @@ def _folder(campaign: str) -> Path:

 @contextmanager
 def held(campaign: str) -> Iterator[Campaign]:
-    """The campaign, locked until the end of the block. Used by the reader too, which writes in the access log only."""
+    """The campaign, locked to the end of the block. The reader and the replay use it too, and write nothing in it."""
     require(type(campaign) is str and re.fullmatch(CAMPAIGN, campaign) is not None, "campaign")
     registry, access_log = (_folder(campaign) / name for name in (REGISTRY, ACCESS_LOG))
     _refuse_if(not (registry.is_file() and access_log.is_file()), "campaign_incomplete")
@@ -286,6 +287,8 @@ def held(campaign: str) -> Iterator[Campaign]:
             lines = tuple(log.lines)
         state = State(campaign, (EMPTY, *(line.sha256 for line in lines)))
         _refuse_if(not journal.lines, "campaign_incomplete")
+        # Before any rule: the lines of another judge may be right under its own rules.
+        _refuse_if(any(line.content["judge"] != JUDGE for line in (*journal.lines, *lines)), "judge_changed")
         try:
             for line in journal.lines:
                 state.apply(line)
```

**E3** — the common entry of all operations but the creation of a campaign. `src/cvntradeag/registry.py`, lines 279–301. `locked` takes the write lock and checks the hash chain of its file.

```text
@contextmanager
def held(campaign: str) -> Iterator[Campaign]:
    """The campaign, locked to the end of the block. The reader and the replay use it too, and write nothing in it."""
    require(type(campaign) is str and re.fullmatch(CAMPAIGN, campaign) is not None, "campaign")
    registry, access_log = (_folder(campaign) / name for name in (REGISTRY, ACCESS_LOG))
    _refuse_if(not (registry.is_file() and access_log.is_file()), "campaign_incomplete")
    with locked(registry) as journal:
        with locked(access_log) as log:
            lines = tuple(log.lines)
        state = State(campaign, (EMPTY, *(line.sha256 for line in lines)))
        _refuse_if(not journal.lines, "campaign_incomplete")
        # Before any rule: the lines of another judge may be right under its own rules.
        _refuse_if(any(line.content["judge"] != JUDGE for line in (*journal.lines, *lines)), "judge_changed")
        try:
            for line in journal.lines:
                state.apply(line)
            _reconcile(state, lines)
        except RegistryError as error:
            unreconciled = error.code == "reconciliation_failed"
            raise RegistryError(error.code if unreconciled else "journal_corrupt") from None
        except ValueError, LookupError, TypeError, ArithmeticError, AttributeError:
            raise RegistryError("journal_corrupt") from None
        yield Campaign(journal, state, access_log)
```

**E4** — the tests. `tests/test_replay.py`, lines 58–336 (the imports are left out). `refused`, in `tests/campaigns.py`, checks the code of the error and that the registry has not changed.

```text
TINY = Decimal("1e-30")
SOURCE = Path(registry.__file__).parents[1]


def measure(given: Hypothesis) -> Evidence:
    """A dummy measure: its last digits depend on the precision of the computation."""
    center, noise, size = (Decimal(given.parameters[name]) for name in ("center", "noise", "size"))
    margin = Decimal("1.96") * noise / size.sqrt()
    return Evidence(Interval(center - margin, center + margin), None)


def parameters(center: int) -> dict[str, str]:
    return {"center": str(center), "noise": "10", "size": "70"}  # a margin of about 2.34


def judge(center: int) -> str:
    trial = ask(parameters=parameters(center)).trial
    assert trial is not None
    return record_result(ID, trial.number, measure(trial.hypothesis))


def replayed(precision: int) -> tuple[Trial, ...]:
    with localcontext(prec=precision):
        return replay(ID, measure)


def at(root: Path, function: Callable[..., Any], *arguments: Any) -> Any:
    registry.ROOT = root
    return function(*arguments)


def in_another_process(function: Callable[..., Any], *arguments: Any) -> Any:
    with ProcessPoolExecutor(1, multiprocessing.get_context("spawn")) as pool:
        return pool.submit(at, registry.ROOT, function, *arguments).result(60)


def test_another_process_finds_the_same_verdicts(campaign: str) -> None:
    """With another precision: the bounds differ in their last digits, the verdicts do not."""
    assert ask("weak", 4).outcome == "refused"
    assert [judge(center) for center in (-2, 3, 6)] == ["KILL", "INCONCLUSIVE", "PROMOTE"]
    assert ask(parameters=parameters(6)).outcome == "duplicate"
    assert ask("one too many").outcome == "exhausted"
    for wrong in ("-2", "3", "6"):  # one trial that differs is enough, whichever it is

        def other(given: Hypothesis, wrong: str = wrong) -> Evidence:
            center = given.parameters["center"]
            return measure(hypothesis(parameters={**given.parameters, "center": center + ".1" * (center == wrong)}))

        refused(lambda other=other: replay(ID, other), "metric_not_reproduced")  # type: ignore[misc]
    again = in_another_process(replayed, 12)
    assert [(trial.number, trial.verdict) for trial in again] == [(1, "KILL"), (2, "INCONCLUSIVE"), (3, "PROMOTE")]
    with localcontext(prec=12):
        assert all(measure(trial.hypothesis) != trial.evidence for trial in again)
    authorize_opening(ID, (3,))
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 3, PROMOTED)
    close_campaign(ID)
    closed = lines()
    assert in_another_process(replayed, 12) == again
    assert lines() == closed


@pytest.mark.parametrize("case_id", cases())
def test_the_reference_verdicts_are_replayed(campaign: str, case_id: str) -> None:
    case = cases()[case_id]
    holds = {name: name not in case["missing"] for name in PREREQUISITES}
    given = hypothesis(expected_annual_excess=Decimal(case["expected_effect"]))
    answer = request_trial(ID, given, Screening(**holds, mde=Decimal(case["mde"])))
    received = []

    def reference(asked: Hypothesis) -> Evidence:
        received.append(asked)
        return Evidence(Interval(*map(Decimal, case["interval"])), None)

    if case["verdict"] == "INFEASIBLE":  # no debit, and nothing to measure
        assert (answer.outcome, answer.trial) == ("refused", None)
        assert (replay(ID, reference), received) == ((), [])
        return
    assert record_result(ID, 1, reference(given)) == case["verdict"]
    received.clear()
    assert [trial.verdict for trial in replay(ID, reference)] == [case["verdict"]]
    assert received == [given]


def test_only_the_judged_trials_are_measured_again(approved: Path) -> None:
    """Neither a refusal, nor a failure, nor a confirmation."""
    open_campaign(CHARTER)
    ask("weak", 4)
    promote("a")
    ask("failed")
    record_failure(ID, 2, "interrupted")
    received: list[Hypothesis] = []

    def recorded(given: Hypothesis) -> Evidence:
        received.append(replace(given, parameters=dict(given.parameters)))
        given.parameters.clear()  # type: ignore[attr-defined]
        return PROMOTED

    ask("open")
    assert [trial.number for trial in replay(ID, recorded)] == [1]
    record_failure(ID, 3, "interrupted")
    authorize_opening(ID, (1,))
    open_once(ID, lambda: b"dummy")
    record_confirmation(ID, 1, evidence(4, 5))
    assert [trial.number for trial in replay(ID, recorded)] == [1]
    assert received == [hypothesis("a")] * 2
    assert [trial.hypothesis for trial in replay(ID, recorded)] == [hypothesis("a")]


# What differs


ABSOLUTE = CHARTER.replace(b"absolute_return_required = false", b"absolute_return_required = true")


@pytest.fixture
def absolute(approved: Path) -> None:
    """A campaign whose charter requires a positive absolute return too, with one open trial."""
    anchor(approved, ABSOLUTE)
    open_campaign(ABSOLUTE)
    ask()


def four(bounds: Iterable[Decimal | str]) -> Evidence:
    values = list(map(Decimal, bounds))
    return Evidence(Interval(*values[:2]), Interval(*values[2:]))


def test_the_tolerance_is_included_and_exact(absolute: None) -> None:
    bounds = list(map(Decimal, (3, 9, 1, 7)))
    assert record_result(ID, 1, four(bounds)) == "PROMOTE"
    differences = ((TOLERANCE, True), (TOLERANCE + TINY, False), (TOLERANCE - TINY, True))
    for changed, sign, precision, (difference, near) in product(range(4), (-1, 1), (1, 28), differences):
        with localcontext(prec=60):
            moved = four(bound + sign * difference * (place == changed) for place, bound in enumerate(bounds))
        with localcontext(prec=precision, rounding=ROUND_DOWN):
            if near:
                assert len(replay(ID, lambda _, moved=moved: moved)) == 1, (changed, sign, precision)  # type: ignore[misc]
            else:
                refused(lambda moved=moved: replay(ID, lambda _: moved), "metric_not_reproduced")  # type: ignore[misc]


def test_extreme_numbers_are_compared(campaign: str) -> None:
    ask()
    lowest, highest = Decimal("-9E+999999999"), Decimal("9E+999999999")
    record_result(ID, 1, Evidence(Interval(Decimal("1E-999999999"), highest), None))
    assert replay(ID, lambda _: Evidence(Interval(Decimal(0), highest), None))
    refused(lambda: replay(ID, lambda _: Evidence(Interval(lowest, highest), None)), "metric_not_reproduced")


@pytest.mark.parametrize(
    ("recorded", "measured"),
    [
        (("2.0000004", "9", "1", "7"), ("2", "9", "1", "7")),  # E_min: PROMOTE, then INCONCLUSIVE
        (("-3", "1.9999999", "1", "7"), ("-3", "2", "1", "7")),  # KILL, then INCONCLUSIVE
        (("3", "9", "0.0000004", "7"), ("3", "9", "0", "7")),  # the absolute return, at zero
        (("3", "9", "-7", "-0.0000001"), ("3", "9", "-7", "0")),
        (("3", "9", "1", "7"), ("-3", "1", "1", "7")),  # far away: the verdict is what is reported
    ],
)
def test_a_verdict_has_no_tolerance(absolute: None, recorded: tuple[str, ...], measured: tuple[str, ...]) -> None:
    record_result(ID, 1, four(recorded))
    refused(lambda: replay(ID, lambda _: four(measured)), "verdict_not_reproduced")


# The measure


def test_a_measure_that_fails_or_gives_no_evidence_stops_the_replay(
    campaign: str, caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str]
) -> None:
    caplog.set_level(logging.DEBUG)
    marked = Decimal("87.654321")
    ask(statement="SENTINEL", justification="SENTINEL", parameters={"SENTINEL": "SENTINEL"})
    record_result(ID, 1, Evidence(Interval(marked, marked + 1), None))
    shown: list[str] = []

    def stops(result: Any, message: str) -> None:
        def given(_: Hypothesis) -> Any:
            if isinstance(result, BaseException):
                raise result
            return result

        with pytest.raises((RegistryError, RequestError)) as caught:
            replay(ID, given)
        assert str(caught.value) == message
        shown.extend(traceback.format_exception(caught.value))

    for error in (OSError("SENTINEL"), ValueError("SENTINEL"), KeyError("SENTINEL")):
        stops(error, "code=measure_failed")
    for result in (None, "SENTINEL", (marked, marked + 1)):
        stops(result, "code=judge_request field=evidence")
    stops(Evidence(Interval(marked, marked), None), "code=judge_request field=excess")
    stops(Evidence(PROMOTED.excess, PROMOTED.excess), "code=judge_request field=absolute")
    stops(Evidence(Interval(marked, marked + 2), None), "code=metric_not_reproduced")
    stops(Evidence(Interval(Decimal(1), marked), None), "code=verdict_not_reproduced")
    assert_silent(shown, caplog, capfd)


def test_a_measure_leaves_the_campaign_free_and_its_trials_are_those_of_the_start(campaign: str) -> None:
    promote("a")
    ask("b")

    def slow(_: Hypothesis) -> Evidence:
        if len(lines()) == 4:
            record_result(ID, 2, PROMOTED)
            assert in_another_process(ask, "late").outcome == "reserved"
        return PROMOTED

    assert [trial.number for trial in replay(ID, slow)] == [1]
    assert [trial.number for trial in replay(ID, slow)] == [1, 2]


# One judge per campaign


OPERATIONS: tuple[Callable[[], object], ...] = (
    lambda: ask("z"),
    lambda: record_result(ID, 1, PROMOTED),
    lambda: record_failure(ID, 1, "interrupted"),
    lambda: authorize_opening(ID, (1,)),
    lambda: open_once(ID, unreachable),
    lambda: record_confirmation(ID, 1, PROMOTED),
    lambda: record_confirmation_failure(ID, "interrupted"),
    lambda: close_campaign(ID),
    lambda: replay(ID, lambda _: unreachable()),
)


@pytest.mark.parametrize("name", [REGISTRY, ACCESS_LOG])
def test_no_operation_goes_on_with_the_lines_of_another_judge(
    approved: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    authorized()
    with monkeypatch.context() as patch:
        patch.setattr(journal, "JUDGE", "f" * 64)
        if name == ACCESS_LOG:
            open_once(ID, lambda: b"dummy")
        else:
            forge(REGISTRY, "judged", trial="a rule that this judge does not know")
    accesses = lines(ACCESS_LOG)
    for action in OPERATIONS:
        refused(action, "judge_changed")
    assert lines(ACCESS_LOG) == accesses


def test_a_version_changed_by_hand_is_a_corrupt_file(campaign: str) -> None:
    promote()
    with journal.locked(file(REGISTRY)) as opened:
        connection = opened._connection
        connection.execute("drop trigger no_update")
        connection.execute("update line set content = replace(content, ?, ?)", (journal.JUDGE, "f" * 64))
    with pytest.raises(RegistryError, match="^code=journal_corrupt$"):
        replay(ID, lambda _: unreachable())


def test_another_tolerance_is_another_judge(campaign: str, tmp_path: Path) -> None:
    """With the real modules, copied: the constant alone is changed."""
    promote()
    code = (
        "import sys, pathlib\n"
        "from cvntradeag import registry, replay\n"
        "registry.ROOT = pathlib.Path(sys.argv[1])\n"
        "try: print(len(replay.replay('dry-run', lambda _: print('measured'))))\n"
        "except Exception as error: print(error)\n"
    )
    copy = shutil.copytree(SOURCE, tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))

    def run() -> str:
        command = [sys.executable, "-c", code, str(registry.ROOT)]
        environment = os.environ | {"PYTHONPATH": str(copy)}
        return subprocess.run(command, env=environment, capture_output=True, text=True, check=True).stdout

    assert run() == "measured\ncode=judge_request field=evidence\n"  # the same judge: it calls the measure
    module = copy / "cvntradeag" / "replay.py"
    text = module.read_text(encoding="utf-8")
    assert text.count('"0.000001"') == 1
    module.write_text(text.replace('"0.000001"', '"0.000002"'), encoding="utf-8")
    assert run() == "code=judge_changed\n"
```

**E5** — the shared leak check, and the known exceptions to the lint rules.

```diff
diff --git a/tests/campaigns.py b/tests/campaigns.py
index 14b3888..3c1b863 100644
--- a/tests/campaigns.py
+++ b/tests/campaigns.py
@@ -87,3 +87,12 @@ def forge(name: str, kind: str, **fields: Any) -> None:
     """A line with the right hashes, added without the checks of the registry."""
     with locked(file(name)) as journal:
         journal.append(kind, **fields)
+
+
+def assert_silent(errors: list[str], caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str]) -> None:
+    """No marked value in an error, a log or the standard output."""
+    # A traceback quotes the lines of the test, where the word is written: only the messages count.
+    messages = [line for text in errors for line in text.splitlines() if not line.startswith(" ")]
+    printed = capfd.readouterr()
+    for text in (*messages, caplog.text, printed.out, printed.err):
+        assert "SENTINEL" not in text and "87.65" not in text
diff --git a/tests/controls/test_reception.py b/tests/controls/test_reception.py
index bf48127..a23f037 100644
--- a/tests/controls/test_reception.py
+++ b/tests/controls/test_reception.py
@@ -24,7 +24,7 @@ from cvntradeag.registry import (
     record_result,
 )
 from cvntradeag.verdict import Evidence, Interval
-from tests.campaigns import ID, PROMOTED, ask, file, kinds, lines
+from tests.campaigns import ID, PROMOTED, ask, assert_silent, file, kinds, lines
 from tests.conftest import CHARTER


@@ -95,9 +95,5 @@ def test_no_value_leaves_the_judge(
     path.write_bytes(b"SENTINEL 87.654321" * 200)
     fails(lambda: close_campaign(ID))
     assert len(errors) == 10
-    # A traceback quotes the lines of this file, where the word is written: only the messages count.
-    messages = [line for text in errors for line in text.splitlines() if not line.startswith(" ")]
-    printed = capfd.readouterr()
-    for text in (*messages, caplog.text, printed.out, printed.err):
-        assert "SENTINEL" not in text and "87.65" not in text
+    assert_silent(errors, caplog, capfd)
     assert not caplog.records
diff --git a/tests/test_imports.py b/tests/test_imports.py
index 93feb9c..9558c96 100644
--- a/tests/test_imports.py
+++ b/tests/test_imports.py
@@ -57,7 +57,7 @@ def test_lint_refuses_in_src(code: str, rule: str) -> None:


 def test_each_exception_to_the_lint_rules_is_known() -> None:
-    """One to the network ban, one for `logging`, and one so that no error of the sealed data keeps its message."""
+    """One to the network ban, one for `logging`, and two so that no error about the data keeps its message."""
     lines = [
         (path.name, line.partition("  # noqa")[0].strip())
         for path in (ROOT / "src").rglob("*.py")
@@ -68,6 +68,7 @@ def test_each_exception_to_the_lint_rules_is_known() -> None:
         ("client.py", "import http.client"),
         ("log.py", "import logging"),
         ("reader.py", "except Exception:"),
+        ("replay.py", "except Exception:"),
     ]
```

Full diff: `git diff --no-ext-diff --no-color --full-index 11ed9037344ce91c4db42559b390a4479bb9eac4 df89fe2635ad9bac52287fe1425e539ce9e559c6`, SHA-256 of its output `e4bd84b8e701a540389163ba48dece4baecdd937d08ad10ced666ec11f7c4419`. This dossier is not in it: it is added after.

## 7. Question for the committee

1. Can the replay accept a verdict that differs, or a bound beyond the tolerance, or compare the record with itself?
2. Can an operation, the reader and the replay included, go on with a line of another judge, in either file?
3. Can a confirmation be measured again, or a value of the campaign leave through an error of the replay?
4. Does the change of `Trial` weaken a rule of the registry accepted with `CVN-N018-ED-S01`?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-31 · **Committee session**: `6fa5997f` · **Meeting**: `meeting#322`

**Blockers**: B1, the registered judge can run a different tolerance

**Owner decision**:

**Waiver**:
