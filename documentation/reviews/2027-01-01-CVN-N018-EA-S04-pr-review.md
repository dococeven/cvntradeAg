# PR review — `CVN-N018-EA-S04` — PR #33 — Dry run that fails cleanly

**Story**: `CVN-N018-EA-S04` · **PR**: #33 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EA-S04-dry-run-plan.md` · **Date**: 2027-01-01 · **Revision**: 1 · **Size**: 799 lines, ~9,200 tokens
**Reviewed base**: `bcfef58a9529cba20284c06f5cc1b15166ac4509` · **Reviewed content**: commit `18f26a91784a07bfb6de89a0cec0c49538363352`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every effect and interval is invented.
>
> **Size.** Above the limits of a critical control (600 lines, 9,000 tokens): the command is given whole, since it writes the proof of its own success, and so are the tests that interrupt it, break its checks and substitute its cases.

## 1. What changed

One command runs every part of the judge together, once, on the frozen dummy campaign. It shows a free refusal, one debit for two requests at once, the four verdicts, and a reader killed while it reads, with no second opening and no confirmation. Another process then reports from the two files alone.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `.secrets.baseline` | +9/−0 | control | §5: one known value |
| `CLAUDE.md` | +2/−1 | control | One sentence of the status, one row of the commands |
| `Makefile` | +4/−1 | control | E5 |
| `anchors/anchors.txt` | +1/−0 | critical | E5: the hash of the dummy charter |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +2/−2 | low | Two obligations ticked |
| `documentation/process/COMMITTEE_CONTEXT.md` | +3/−2 | control | Version 13, in part 3 of the review file |
| `documentation/reviews/2027-01-01-CVN-N018-EA-S04-dry-run-plan.md` | +276/−0 | low | The approved plan |
| `documentation/stories/CVN-N018-EA-S04.md` | +38/−0 | low | Records, the owner's decision on Q1 included |
| `documentation/stories/CVN-N018-ED-S02.md` | +3/−1 | low | Closing record of the previous Story |
| `observability/README.md` | +28/−2 | low | The events, and how to read the trace; the table is in part 1 of the review file |
| `src/cvntradeag/dry_run.py` | +332/−0 | critical | E1 |
| `tests/controls/test_dry_run.py` | +472/−0 | control | E2 to E4 |
| `tests/test_imports.py` | +6/−2 | control | E5 |

No control, assertion or validation is removed. The eight modules of the judge and `__init__.py` do not change: the version of the judge is the same before and after.

**Maintenance delta**: `production +332/−0 | tests +478/−2 | other +366/−9 | files +4/−0 | dependencies +0/−0`

## 2. Sensitive paths touched

- `src/cvntradeag/dry_run.py`: new. Not a module of the judge.
- `anchors/anchors.txt`: one line appended. The merge by the owner approves the opening of this campaign. Its hash is the one that `tests/controls/test_reference.py` already pins.
- `.secrets.baseline`: §5.
- `Makefile`: one target. `tests/controls/`: one new file; the frozen charter and reference verdicts do not change.
- `CLAUDE.md`, `COMMITTEE_CONTEXT.md`: what exists.

## 3. Conformance to the plan

| Plan item | Where | Status |
|---|---|---|
| No option; fetch before the opening; a failed fetch stops (§3.3) | E1 `run`, `_fetch`; E2 | done |
| The scenario, each step checked (§3.3) | E1 `_research`, `_confirmation`; E3 | done |
| The marker, written in one place after the three checks (§3.5) | E1 `_confirmation`; E3 | done |
| The report: another process, the fixed list, every field (§3.4) | E1 `facts`, `report`; E4 | done |
| A later start: recovery, closing, or report only (§3.7) | E1 `run`, `_recover`; E2 | done |
| Two commands at once never make a false success (§3.7) | E2 | done |
| The trace: listed events, no verdict, no text (§3.6) | Every trace of the tests is matched against the full list of events and fields; §4 | done, one field added (§5) |
| Exit codes 0, 1, 2, and `make` (§3.4) | E1 `_guarded`; §4 | done (§5) |
| Import rule, in both directions (§3.2) | E5 | done |
| Each rule broken in turn (§7, item 9) | §4 | done |
| The third party (§3.6) | Part 1 of the review file | asked of this review |

**Recommendation of the plan review** (session `4b273b0b`): the check of the authorised trial in the report itself. Done in `test_the_report_compares_each_field` (E4): the record is changed just before the comparison, and the field `authorized` alone must fall to 0.

## 4. Tests and evidence

- CI on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails for the missing evidence block alone, as expected before this review. CodeRabbit: one remark, on a sentence of `CLAUDE.md`, corrected in the last commit of the reviewed content.
- **Whole suite, locally**: 807 tests, 51 of them in the new file, and 137 tests of the scripts.
- **The real command** runs in a temporary clone of a temporary origin. One launcher changes the root of the campaigns, in every process, and nothing else, unless it has to stop the command at a given point. The charter is anchored in the origin after the clone: only the fetch can bring it.
- **Broken rules**: 57 changes made one at a time in a copy, 56 in the command and one in its `make` recipe. The first pass left 18 undetected, among them most of the checks before the marker. Tests were added (E3, and the last ones of E4). The 18 were then run again and all are detected; the other 39 had been detected before these additions, and the command has not changed since.
- **Not in the excerpts**: the whole run, compared line by line with its expected trace, after which the test reads the two files by itself; the closed campaign, whose report is the same and whose files do not change by a byte; another version of the command, refused with `measure_changed`; an unexpected error, which shows its type and never its text; the recipe of `make`.

No test reads real market data or sealed data, calls the network or needs a real key. The command was never run on the real root.

**What this does not show** (plan, §3.8): that the judge is right on real data, that an approved judge was used, or that the files were not replaced.

## 5. Departures from the plan

- **`.secrets.baseline`, not in the file list of the plan.** The secret scan takes the hash of the charter for a secret, and the format of an anchor allows no comment. One entry of nine lines is added to the known values, for `anchors/anchors.txt`, line 4: the type `Hex High Entropy String` and the SHA-1 of the charter hash. Nothing else changes in that file: no filter, no detector, no excluded path. The file of the anchors stays scanned: another hash added to it is still reported (tried).
- **One more field in the trace**: `authorized`, in `confirmation_counted`, is 1 if the authorisation names the planned candidate and nothing else. Without it, a failure of that check would not be visible.
- **The test of `make`** uses a stand-in for `uv run`, and not the temporary clone: the real recipe would use the real root.
- **`_guarded` catches every exception**, logs its code or its type, and returns 2. The plan asks that no text be shown; a list of types left some out. It is the fifth known exception to the lint rules.

## 6. Critical excerpts

**E1** — the command, the whole module. `src/cvntradeag/dry_run.py`, lines 1–332:

```text
"""The dry run: every part of the judge together, once, on the frozen dummy campaign (Need, M1).

It has no option, and opens its campaign like any other: no charter, root or repository can be chosen here. It is not a
module of the judge. Its trace holds counts, codes and hashes, never a verdict or a line of the registry (A0008).
"""

import argparse
import hashlib
import multiprocessing
import os
import signal
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from decimal import Decimal
from json import loads
from multiprocessing.synchronize import Barrier
from pathlib import Path
from typing import Any

from cvntradeag import registry
from cvntradeag.admission import Reason, Screening
from cvntradeag.anchors import REPOSITORY
from cvntradeag.journal import Line, RegistryError, locked
from cvntradeag.log import log_event, show_logs
from cvntradeag.reader import open_once
from cvntradeag.registry import (
    Answer,
    Hypothesis,
    State,
    Trial,
    authorize_opening,
    close_campaign,
    open_campaign,
    record_confirmation,
    record_confirmation_failure,
    record_failure,
    record_result,
    request_trial,
)
from cvntradeag.replay import replay
from cvntradeag.verdict import Evidence, Interval

CONTROLS = REPOSITORY / "tests" / "controls"
ID = "dry-run"
MEASURE = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()  # this file holds the dummy measure
PROCESSES = multiprocessing.get_context("spawn")
WAIT_SECONDS = 30.0

# The cases that must run, and their roles. Two contenders ask for the last one, which is the candidate to confirm.
REFUSED = "R01"
JUDGED = ("R07", "R06", "R08")
CANDIDATE = len(JUDGED)  # the number of the last trial
CONTENDERS = ("1", "2")
# The code of the failed confirmation. The first is the proof that the exercise is complete: one place writes it.
COMPLETE, INTERRUPTED = "planned_interruption", "interrupted"

EXPECTED: dict[str, dict[str, int]] = {
    "requests_counted": {"requests": 5, "refused": 1, "reserved": 3, "exhausted": 1},
    "trials_counted": {"judged": 3, "failed": 0, "replayed": 3},
    "confirmation_counted": {
        "authorized": 1,  # the candidate, and nothing else
        "openings": 1,
        "reads": 0,
        "confirmed": 0,
        "failed": 1,
        "planned": 1,
    },
    "requests_compared": {"expected": 5, "equal": 5},
    "verdicts_compared": {"expected": 4, "equal": 4},
}


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise RegistryError(code)


# --- The dummy cases ---


def _case(name: str) -> dict[str, Any]:
    """As frozen before the judge was written (`CVN-N018-EA-S03`)."""
    text = (CONTROLS / "reference_verdicts.json").read_text(encoding="utf-8")
    cases: dict[str, dict[str, Any]] = {case["id"]: case for case in loads(text, parse_float=Decimal)["cases"]}
    return cases[name]


def _hypothesis(case: str, contender: str) -> Hypothesis:
    effect, parameters = Decimal(_case(case)["expected_effect"]), {"case": case, "contender": contender}
    return Hypothesis("dummy-family", "Invented", MEASURE, parameters, effect, "Invented")


def _screening(case: str) -> Screening:
    return Screening(True, True, True, True, Decimal(_case(case)["mde"]))


def measure(hypothesis: Hypothesis) -> Evidence:
    """A dummy: the interval of the case that the parameters name."""
    lower, upper = _case(hypothesis.parameters["case"])["interval"]
    return Evidence(Interval(Decimal(lower), Decimal(upper)), None)


def _ask(case: str, contender: str = CONTENDERS[0]) -> Answer:
    return request_trial(ID, _hypothesis(case, contender), _screening(case))


# --- Processes ---


def _guarded(action: Callable[..., int | None], *arguments: Any) -> int:
    """The exit code. An error shows its code or its type, never its text: it may quote the record (A0008)."""
    show_logs()
    try:
        return action(*arguments) or 0
    except Exception as error:  # noqa: BLE001 -- logged, and turned into an error state
        log_event("dry_run_refused", code=getattr(error, "code", type(error).__name__))
        return 2


def _child(action: Callable[..., int | None], *arguments: Any) -> None:
    sys.exit(_guarded(action, *arguments))


def _together(action: Callable[..., int | None], *calls: tuple[Any, ...]) -> list[int | None]:
    """The exit codes of one new process for each call."""
    processes = [PROCESSES.Process(target=_child, args=(action, *arguments), daemon=True) for arguments in calls]
    for process in processes:
        process.start()
    for process in processes:
        process.join(2 * WAIT_SECONDS)
    return [process.exitcode for process in processes]


def _contend(contender: str, start: Barrier) -> None:
    start.wait(WAIT_SECONDS)
    _ask(JUDGED[-1], contender)


def _killed_while_reading() -> None:
    def source() -> bytes:
        os.kill(os.getpid(), signal.SIGKILL)
        return b""

    open_once(ID, source)


# --- The record ---


@dataclass(frozen=True)
class Record:
    """A copy of the two files, checked by the registry."""

    state: State
    lines: tuple[Line, ...]
    accesses: tuple[str, ...]

    def of(self, kind: str) -> list[Any]:
        return [line.content for line in self.lines if line.content["kind"] == kind]


def _record() -> Record:
    with registry.held(ID) as campaign, locked(campaign.access_log) as log:
        accesses = tuple(line.content["kind"] for line in log.lines)
        return Record(campaign.state, tuple(campaign.journal.lines), accesses)


# --- The exercise ---


def _fetch() -> None:
    """The approval of the owner is on the remote branch. An old local copy is not enough."""
    branch = "+refs/heads/main:refs/remotes/origin/main"
    command = ["git", "-C", str(REPOSITORY), "fetch", "--quiet", "origin", branch]
    try:
        subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=2 * WAIT_SECONDS)
    except OSError, subprocess.SubprocessError:
        raise RegistryError("fetch_failed") from None


def _judge(case: str, trial: Trial | None) -> None:
    if trial is None or trial.hypothesis.parameters["case"] != case:
        raise RegistryError("trial_unexpected")
    decision = record_result(ID, trial.number, measure(trial.hypothesis))
    _require(decision == _case(case)["verdict"], "verdict_unexpected")


def _research() -> None:
    _require(_ask(REFUSED).outcome == "refused", "refusal_expected")
    *first, last = JUDGED
    for case in first:
        _judge(case, _ask(case).trial)
    debits, start = len(_record().state.trials), PROCESSES.Barrier(len(CONTENDERS))
    ends = _together(_contend, *((contender, start) for contender in CONTENDERS))
    trials = _record().state.trials
    log_event("requests_raced", requests=len(CONTENDERS), debits=len(trials) - debits)
    _require(ends == [0, 0] and len(trials) == debits + 1, "one_debit_expected")
    _judge(last, trials.get(CANDIDATE))


def _refusal(action: Callable[[], object], expected: str) -> None:
    try:
        action()
    except RegistryError as error:
        log_event("second_chance_refused", code=error.code)
        _require(error.code == expected, "refusal_unexpected")
    else:
        raise RegistryError("refusal_expected")


def _confirmation() -> None:
    """The reader is killed, and nothing can replace what it did not read."""
    authorize_opening(ID, (CANDIDATE,))
    ends, record = _together(_killed_while_reading, ()), _record()
    log_event("reader_stopped", openings=record.accesses.count("opening"), reads=record.accesses.count("read"))
    _require(ends == [-signal.SIGKILL] and record.accesses == ("opening",), "interruption_expected")
    evidence = measure(record.state.trials[CANDIDATE].hypothesis)
    _refusal(lambda: open_once(ID, lambda: b""), "already_opened")
    _refusal(lambda: record_confirmation(ID, CANDIDATE, evidence), "opening_incomplete")
    record_confirmation_failure(ID, COMPLETE)  # the end of the exercise: only the closing remains


def _recover(state: State) -> None:
    """What was interrupted is recorded as failed, never resumed (A0007 invariant 4)."""
    trials, waiting = [trial.number for trial in state.trials.values() if trial.is_open], bool(state.unconfirmed)
    log_event("campaign_recovered", trials=len(trials), confirmations=int(waiting))
    for number in trials:
        record_failure(ID, number, INTERRUPTED)
    if waiting:
        record_confirmation_failure(ID, INTERRUPTED)


# --- The report ---


def _as_recorded(case: str, contender: str, outcome: str, *reasons: Reason) -> dict[str, Any]:
    hypothesis, screening = _hypothesis(case, contender), _screening(case)
    return {
        "hypothesis": {**vars(hypothesis), "expected_annual_excess": str(hypothesis.expected_annual_excess)},
        "screening": {**vars(screening), "mde": str(screening.mde)},
        "outcome": outcome,
        "reasons": list(reasons),
    }


def _compared(expected: Sequence[Any], found: Sequence[Any]) -> dict[str, int]:
    equal = sum(one == other for one, other in zip(expected, found, strict=False))
    return {"expected": len(expected), "equal": equal}


def _compared_requests(requests: Sequence[dict[str, Any]], winner: str, loser: str) -> dict[str, int]:
    only, (*first, last) = CONTENDERS[0], JUDGED
    expected = [
        _as_recorded(REFUSED, only, "refused", Reason.EFFECT_BELOW_MDE),
        *(_as_recorded(case, only, "reserved") for case in first),
        _as_recorded(last, winner, "reserved"),
        _as_recorded(last, loser, "exhausted"),
    ]
    return _compared(expected, [{name: request[name] for name in expected[0]} for request in requests])


def facts(record: Record, replayed: int) -> dict[str, dict[str, int]]:
    """What the files say, against the cases that had to run: a record does not choose its own reference."""
    requests, trials, failures = record.of("requested"), record.state.trials.values(), record.of("confirmation_failed")
    outcomes = [request["outcome"] for request in requests]
    verdicts = [request["verdict"] for request in requests[:1]] + [trial.verdict for trial in trials]
    orders = (CONTENDERS, CONTENDERS[::-1])  # either may win
    return {
        "requests_counted": {
            "requests": len(requests),
            **{outcome: outcomes.count(outcome) for outcome in ("refused", "reserved", "exhausted")},
        },
        "trials_counted": {
            "judged": sum(trial.verdict is not None for trial in trials),
            "failed": sum(trial.failure is not None for trial in trials),
            "replayed": replayed,
        },
        "confirmation_counted": {
            "authorized": sum(line["trials"] == [CANDIDATE] for line in record.of("opening_authorized")),
            "openings": record.accesses.count("opening"),
            "reads": record.accesses.count("read"),
            "confirmed": len(record.of("confirmed")),
            "failed": len(failures),
            "planned": sum(line["code"] == COMPLETE for line in failures),
        },
        "requests_compared": max(
            (_compared_requests(requests, *order) for order in orders), key=lambda fields: fields["equal"]
        ),
        "verdicts_compared": _compared([_case(case)["verdict"] for case in (REFUSED, *JUDGED)], verdicts),
    }


def report() -> int:
    """From the two files alone. It writes nothing in them."""
    record = _record()
    charter, requests = record.state.rules(), record.of("requested")
    judge = record.lines[0].content["judge"]
    log_event("campaign_read", campaign=ID, charter=charter.sha256, judge=judge, measure=MEASURE)
    _require(all(line["hypothesis"]["strategy_sha256"] == MEASURE for line in requests), "measure_changed")
    _require(record.state.closed, "campaign_not_closed")
    found = facts(record, len(replay(ID, measure)))
    for event, fields in found.items():
        log_event(event, **fields)
    log_event("campaign_closed", sha256=record.lines[-1].sha256)
    passed = found == EXPECTED
    log_event("dry_run_ended", result="pass" if passed else "fail")
    return 0 if passed else 1


def run() -> int:
    if not (registry.ROOT / ID).exists():
        _fetch()
        open_campaign((CONTROLS / "dry_run_charter.toml").read_bytes())
        _research()
        _confirmation()
        close_campaign(ID)
    elif not (state := _record().state).closed:
        _recover(state)
        close_campaign(ID)
    end = _together(report, ())[0]
    return end if end in (0, 1) else 2


def main(arguments: list[str]) -> int:
    argparse.ArgumentParser(prog="dry-run", description="The dry run of the laboratory, once").parse_args(arguments)
    return _guarded(run)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

**E2** — the approval, the interruptions and the second command. `tests/controls/test_dry_run.py`, lines 62–74 and 180–231. `stop` holds or kills the command at the given call. `clone.run` checks every line of the trace against the allowed events and fields.

```text
# Function of the command, which call, before or after it; then the end of every later start. The marker is the line
# that `record_confirmation_failure` writes.
STOPS = [
    pytest.param(("record_result", 1, "before"), "fail", id="after a debit"),
    pytest.param(("record_result", 2, "after"), "fail", id="no trial open"),
    pytest.param(("authorize_opening", 1, "after"), "fail", id="after the authorisation"),
    pytest.param(("open_once", 1, "before"), "fail", id="after the opening"),
    pytest.param(("record_confirmation", 1, "before"), "fail", id="between the refusals"),
    pytest.param(("record_confirmation_failure", 1, "before"), "fail", id="just before the marker"),
    pytest.param(("record_confirmation_failure", 1, "after"), "pass", id="just after the marker"),
    pytest.param(("close_campaign", 1, "before"), "pass", id="before the closing"),
]
Stop = tuple[str, int, str]

[…]

def test_no_campaign_without_the_approval_of_the_remote_branch(clone: Clone) -> None:
    def refused(code: str) -> None:
        assert clone.run() == (2, [f"event=dry_run_refused code={code}"])
        assert not (clone.here / "campaigns").exists()

    anchor(clone.origin)
    refused("charter_not_anchored")
    anchor(clone.origin, CHARTER)
    git(
        clone.here / "clone", "fetch", "-q", "origin", "+main:refs/remotes/origin/main"
    )  # a local copy that approves, and is no longer true
    anchor(clone.origin, CHARTER, CHARTER + b"\n")
    refused("charter_not_anchored")
    clone.origin.rename(clone.here / "away")
    refused("fetch_failed")


def assert_ends(clone: Clone, result: str) -> None:
    """A start on a campaign that has begun: no second opening, read, confirmation or trial comes out of it."""
    asked = kinds().count("requested")
    code, trace = clone.run()
    assert (code, trace[-1]) == (0 if result == "pass" else 1, f"event=dry_run_ended result={result}")
    assert kinds(registry.ACCESS_LOG) in ([], ["opening"])
    assert kinds().count("requested") == asked and "confirmed" not in kinds() and kinds()[-1] == "closed"
    codes = [line["code"] for line in lines() if line["kind"] == "confirmation_failed"]
    assert (codes == [COMPLETE]) == (result == "pass")


@pytest.mark.parametrize(("stop", "result"), STOPS)
def test_a_command_that_is_killed_is_not_resumed(clone: Clone, stop: Stop, result: str) -> None:
    assert clone.run(*stop, "kill")[0] < 0
    assert_ends(clone, result)
    assert_ends(clone, result)


@pytest.mark.parametrize(("stop", "result"), STOPS)
def test_a_second_command_never_makes_a_false_success(clone: Clone, stop: Stop, result: str) -> None:
    first = clone.start(*stop, "hold")
    deadline = time.monotonic() + 30
    while not (clone.here / "held").exists():
        assert time.monotonic() < deadline
        time.sleep(0.01)
    assert_ends(clone, result)
    (clone.here / "go").touch()
    assert clone.end(first)[0] == 2
    assert_ends(clone, result)


def test_a_recovery_that_is_killed_is_taken_up_again(clone: Clone) -> None:
    assert clone.run("record_result", 1, "before", "kill")[0] < 0
    assert clone.run("close_campaign", 1, "before", "kill")[0] < 0
    assert_ends(clone, "fail")
```

**E3** — the checks of the exercise, each made to fail once. Same file, lines 234–308:

```text
# --- The checks of the exercise, in this process: each step goes wrong once ---


def dies() -> bytes:
    raise OSError


def raises(code: str) -> Callable[..., bytes]:
    def refused(*_: object) -> bytes:
        raise RegistryError(code)

    return refused


def instead(action: Callable[[], object], *ends: int) -> Callable[..., list[int]]:
    """In place of the processes: what they did, and how they ended."""

    def together(*_: object) -> list[int]:
        try:
            action()
        except RegistryError:
            pass
        return list(ends)

    return together


@pytest.mark.parametrize(
    ("name", "fault", "code"),
    [
        ("measure", lambda _: PROMOTED, "verdict_unexpected"),
        ("_together", instead(lambda: None, 0, 0), "one_debit_expected"),
        ("_together", instead(lambda: dry_run._ask("R08"), 0, 2), "one_debit_expected"),
        ("_together", instead(lambda: dry_run._ask("R11"), 0, 0), "trial_unexpected"),
    ],
    ids=["verdict", "no debit", "a contender that failed", "another case"],
)
def test_research_stops_at_the_first_surprise(
    approved: Path, monkeypatch: pytest.MonkeyPatch, name: str, fault: object, code: str
) -> None:
    registry.open_campaign(CHARTER)
    monkeypatch.setattr(dry_run, name, fault)
    with pytest.raises(RegistryError, match=f"^code={code}$"):
        dry_run._research()
    assert "opening_authorized" not in kinds()


KILLED = instead(lambda: open_once(ID, dies), -signal.SIGKILL)


@pytest.mark.parametrize(
    ("reader", "name", "fault", "code"),
    [
        (instead(lambda: open_once(ID, dies), 2), None, None, "interruption_expected"),
        (instead(lambda: open_once(ID, lambda: b""), -signal.SIGKILL), None, None, "interruption_expected"),
        (instead(lambda: None, -signal.SIGKILL), None, None, "interruption_expected"),
        (KILLED, "open_once", raises("campaign_busy"), "refusal_unexpected"),
        (KILLED, "open_once", lambda *_: b"", "refusal_expected"),
        (KILLED, "record_confirmation", raises("campaign_busy"), "refusal_unexpected"),
        (KILLED, "record_confirmation", lambda *_: "PROMOTE", "refusal_expected"),
    ],
    ids=["not killed", "read", "not opened", "opening busy", "opened twice", "confirmation busy", "confirmed"],
)
def test_the_proof_needs_every_check(
    approved: Path, monkeypatch: pytest.MonkeyPatch, reader: object, name: str | None, fault: object, code: str
) -> None:
    registry.open_campaign(CHARTER)
    for case in JUDGED:
        dry_run._judge(case, dry_run._ask(case).trial)
    monkeypatch.setattr(dry_run, "_together", reader)
    if name:
        monkeypatch.setattr(dry_run, name, fault)
    with pytest.raises(RegistryError, match=f"^code={code}$"):
        dry_run._confirmation()
    assert kinds()[-1] == "opening_authorized"
```

**E4** — the report, on campaigns that the test builds. Same file, lines 321–453:

```text
# --- The report alone, on campaigns that the test builds ---


def build(
    refused: str | None = "R01",
    judged: tuple[str, ...] = JUDGED,
    contenders: str = "111",
    code: str = COMPLETE,
    source: Callable[[], bytes] = dies,
    failed: int = 0,
) -> None:
    registry.open_campaign(CHARTER)
    if refused:
        dry_run._ask(refused)
    for number, (case, contender) in enumerate(zip(judged, contenders, strict=True), 1):
        trial = dry_run._ask(case, contender).trial
        assert trial is not None and trial.number == number
        if number == failed:
            registry.record_failure(ID, number, INTERRUPTED)
        else:
            registry.record_result(ID, number, dry_run.measure(trial.hypothesis))
    dry_run._ask("R08", "1" if contenders[-1] == "2" else "2")
    registry.authorize_opening(ID, (3,))
    try:
        open_once(ID, source)
    except RegistryError:
        pass
    registry.record_confirmation_failure(ID, code)
    registry.close_campaign(ID)


def unequal() -> dict[str, dict[str, int]]:
    """The facts that are not the expected ones."""
    found = facts(dry_run._record(), len(replay(ID, dry_run.measure)))
    return {
        event: wrong
        for event, fields in found.items()
        if (wrong := {name: value for name, value in fields.items() if value != EXPECTED[event][name]})
    }


@pytest.mark.parametrize("contenders", ["111", "112"])
def test_either_contender_may_win(approved: Path, contenders: str) -> None:
    build(contenders=contenders)
    assert unequal() == {}
    assert dry_run.report() == 0


SUBSTITUTIONS: dict[str, tuple[dict[str, Any], dict[str, dict[str, int]]]] = {
    "another case with the same verdict": ({"judged": ("R07", "R06", "R11")}, {"requests_compared": {"equal": 4}}),
    "a case twice, another missing": (
        {"judged": ("R07", "R07", "R08"), "contenders": "121"},
        {"requests_compared": {"equal": 4}, "verdicts_compared": {"equal": 3}},
    ),
    "two cases in the other order": (
        {"judged": ("R06", "R07", "R08")},
        {"requests_compared": {"equal": 3}, "verdicts_compared": {"equal": 2}},
    ),
    "another refused case": ({"refused": "R04"}, {"requests_compared": {"equal": 4}}),
    "no proof of the exercise": ({"code": INTERRUPTED}, {"confirmation_counted": {"planned": 0}}),
    "a read that ended": ({"source": lambda: b"dummy"}, {"confirmation_counted": {"reads": 1}}),
    "a failed trial": (
        {"failed": 2},
        {"trials_counted": {"judged": 2, "failed": 1, "replayed": 2}, "verdicts_compared": {"equal": 3}},
    ),
}


@pytest.mark.parametrize(("changes", "expected"), SUBSTITUTIONS.values(), ids=SUBSTITUTIONS)
def test_another_run_does_not_pass(
    approved: Path, changes: dict[str, Any], expected: dict[str, dict[str, int]]
) -> None:
    build(**changes)
    assert unequal() == expected
    assert dry_run.report() == 1


def test_a_refusal_for_another_reason_or_none_does_not_pass(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    screening = dry_run._screening
    with monkeypatch.context() as patch:  # R01 is refused for its data rights too
        patch.setattr(dry_run, "_screening", lambda case: replace(screening(case), data_rights=case != "R01"))
        build()
    assert unequal() == {"requests_compared": {"equal": 4}}
    monkeypatch.setattr(registry, "ROOT", registry.ROOT / "other")
    build(refused=None)
    assert unequal()["requests_counted"] == {"requests": 4, "refused": 0}
    assert dry_run.report() == 1


def test_the_report_compares_each_field(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The registry refuses most of these lines, so they are changed just before the comparison."""
    build()
    record = dry_run._record()
    assert facts(record, 3) == EXPECTED
    for kind, change, event, wrong in (
        ("opening_authorized", {"trials": [1]}, "confirmation_counted", {"authorized": 0}),
        ("opening_authorized", {"trials": [1, 3]}, "confirmation_counted", {"authorized": 0}),
        ("confirmation_failed", {"kind": "confirmed"}, "confirmation_counted", {"confirmed": 1}),
        ("requested", {"reasons": ["coverage"]}, "requests_compared", {"equal": 0}),
        ("requested", {"outcome": "duplicate"}, "requests_compared", {"equal": 0}),
    ):
        changed = tuple(
            replace(line, content={**line.content, **change}) if line.content["kind"] == kind else line
            for line in record.lines
        )
        assert facts(replace(record, lines=changed), 3)[event].items() >= wrong.items()
    monkeypatch.setattr(dry_run, "measure", lambda _: PROMOTED)
    with pytest.raises(RegistryError, match="verdict_not_reproduced"):
        dry_run.report()


def test_another_detectable_effect_does_not_pass(approved: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Same outcomes, reasons and verdicts."""
    screening = dry_run._screening
    with monkeypatch.context() as patch:
        patch.setattr(dry_run, "_screening", lambda case: replace(screening(case), mde=Decimal(7)))
        build()
    assert unequal() == {"requests_compared": {"equal": 0}}


def test_a_report_judges_neither_another_measure_nor_an_open_campaign(
    approved: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    registry.open_campaign(CHARTER)
    with pytest.raises(RegistryError, match="campaign_not_closed"):
        dry_run.report()
    registry.close_campaign(ID)
    assert dry_run.report() == 1
    monkeypatch.setattr(registry, "ROOT", registry.ROOT / "other")
    build()
    monkeypatch.setattr(dry_run, "MEASURE", "1" * 64)
    with pytest.raises(RegistryError, match="measure_changed"):
        dry_run.report()
```

**E5** — the anchor, the recipe and the import rule. The change of `.secrets.baseline` is described in §5: quoted here, the scan would report it again.

```diff
diff --git a/Makefile b/Makefile
index 18e4286..7029d3f 100644
--- a/Makefile
+++ b/Makefile
@@ -14,7 +14,7 @@ PYTHON ?= python3
 UV_RUN := uv run --locked

 .DEFAULT_GOAL := help
-.PHONY: help hooks obs-check lint typecheck test bench-image m0 policy-render script-tests \
+.PHONY: help hooks obs-check lint typecheck test bench-image m0 dry-run policy-render script-tests \
         committee story-create story-import story-sync story-state meeting

 help: ## List the targets
@@ -44,6 +44,9 @@ bench-image: ## Pull the container image of the bench, pinned by digest
 m0: ## Commands of M0: run, score, correct (ARGS="..."; run calls the real model and costs money)
 	@PYTHONPATH=src $(UV_RUN) python -m cvntradeag.m0 $(ARGS)

+dry-run: ## The dry run of the judge on dummy data, once; only the owner launches it
+	@PYTHONPATH=src $(UV_RUN) python -m cvntradeag.dry_run
+
 script-tests: ## Tests of the repository scripts (standard library only)
 	$(PYTHON) -m unittest discover -s scripts/tests -t .

diff --git a/anchors/anchors.txt b/anchors/anchors.txt
index e10e135..848e121 100644
--- a/anchors/anchors.txt
+++ b/anchors/anchors.txt
@@ -1,3 +1,4 @@
 # Hash anchors of the campaigns (A0002 invariants 4 and 5). Format and rules: anchors/README.md.
 # One anchor per line, appended, never edited:
 # <UTC date> <campaign id> <charter|registry> sha256:<64 hex>
+2027-01-01 dry-run charter sha256:36e2aff78201d5433f48d53cee9288224869cf2700411d7c481e4cef731dff03
diff --git a/tests/test_imports.py b/tests/test_imports.py
index ee1e1f4..3a1f55f 100644
--- a/tests/test_imports.py
+++ b/tests/test_imports.py
@@ -57,7 +57,7 @@ def test_lint_refuses_in_src(code: str, rule: str) -> None:


 def test_each_exception_to_the_lint_rules_is_known() -> None:
-    """One to the network ban, one for `logging`, and two so that no error about the data keeps its message."""
+    """One to the network ban, one for `logging`, and three so that no error about the data keeps its message."""
     lines = [
         (path.name, line.partition("  # noqa")[0].strip())
         for path in (ROOT / "src").rglob("*.py")
@@ -66,6 +66,7 @@ def test_each_exception_to_the_lint_rules_is_known() -> None:
     ]
     assert sorted(lines) == [
         ("client.py", "import http.client"),
+        ("dry_run.py", "except Exception as error:"),
         ("log.py", "import logging"),
         ("reader.py", "except Exception:"),
         ("replay.py", "except Exception:"),
@@ -85,6 +86,9 @@ def test_agents_and_judge_do_not_meet() -> None:
         return {name.split(".")[1] for name in names if name.startswith("cvntradeag.")}

     source = ROOT / "src" / "cvntradeag"
+    command = source / "dry_run.py"  # it runs the judge and logs its own trace: it meets no agent, and no one uses it
     outside = [path for path in source.rglob("*.py") if path.parent != source or path.stem not in MODULES]
-    assert outside and not any(modules(path) & set(MODULES) for path in outside)
+    outside.remove(command)
+    assert outside and not any(modules(path) & {*MODULES, "dry_run"} for path in outside)
+    assert modules(command) <= {*MODULES, "log"}
     assert all(modules(source / f"{name}.py") <= set(MODULES) for name in MODULES)
```

Full diff: `git diff --no-ext-diff --no-color --full-index bcfef58a9529cba20284c06f5cc1b15166ac4509 18f26a91784a07bfb6de89a0cec0c49538363352`, SHA-256 of its output `24f358139733577791b0ff73bf0173d6b8c1569d66eb99aae96a85cb5d9ce646`. This dossier is not in it: it is added after.

## 7. Question for the committee

1. Can an exercise that is not complete ever end with `result=pass`, now or at a later start, with one or two commands?
2. Can the report pass on other cases, roles or results than those of the plan?
3. Can the command open a campaign without the approval on the remote branch, or open the sealed data twice?
4. Can a verdict, an interval or a text leave through the trace?
5. Is the known value of §5 acceptable?
6. From part 1 of the review file alone: what happened in this run?

---

## Verdict

**Verdict**: pending · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
