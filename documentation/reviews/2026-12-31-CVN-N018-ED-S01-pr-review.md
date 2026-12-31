# PR review — `CVN-N018-ED-S01` — PR #31 — The registry and the one opening

**Story**: `CVN-N018-ED-S01` · **PR**: #31 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-ED-S01-registry-plan.md` · **Date**: 2026-12-31 · **Revision**: 1 · **Size**: 875 lines, ~11,500 tokens
**Reviewed base**: `a623894fbc05fe306b26d8ab405c013ceb1c6c5d` · **Reviewed content**: commit `9e9b6c9cf4c27982306af91b044091f8140ed6e5`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every value in the code and the tests is invented.
>
> Above the soft limits (600 lines, 9,000 tokens): the four new modules are quoted whole. The debit, the reconciliation and the opening depend on each other, and an excerpt would hide the order of the checks.

## 1. What changed

The judge gets its memory: a private registry to which lines are only added, which debits a trial before it is evaluated, and one opening of the sealed data, simulated. Dummy data only: no campaign exists, and nothing computes the intervals yet.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `.claude/settings.json` | +3/−0 | control | Three deny rules added; `RegistryRulesTest` |
| `.github/workflows/ci.yml` | +4/−1 | control | E6 |
| `CLAUDE.md` | +2/−2 | control | Status and place of the campaigns |
| `SECURITY.md` | +4/−2 | control | Two residual risks added (§4) |
| `anchors/README.md` | +2/−1 | low | What is now checked |
| `documentation/adr/A0013-governance-observability-probe-fail-closed.md` | +5/−5 | critical | E7 |
| `documentation/adr/index.md` | +2/−2 | control | Title and summary of A0013 |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +17/−8 | low | Eight obligations met, six added |
| `documentation/process/COMMITTEE_CONTEXT.md` | +4/−3 | control | Version 11, in part 2 of the review file |
| `documentation/reviews/2026-12-31-CVN-N018-ED-S01-registry-plan.md` | +281/−0 | low | The approved plan |
| `documentation/stories/CVN-N018-EC-S02.md` | +4/−1 | low | Closing record of the previous Story |
| `documentation/stories/CVN-N018-ED-S01.md` | +37/−0 | low | Records |
| `observability/README.md` | +3/−3 | low | Follows A0013 |
| `scripts/hygiene.py` | +31/−0 | critical | E6 |
| `scripts/tests/test_hygiene.py` | +57/−0 | control | `AnchorsTest` |
| `scripts/tests/test_settings.py` | +10/−0 | control | `RegistryRulesTest` |
| `src/cvntradeag/anchors.py` | +42/−0 | critical | E4 |
| `src/cvntradeag/charter.py` | +10/−6 | control | E5 |
| `src/cvntradeag/journal.py` | +105/−0 | critical | E1 |
| `src/cvntradeag/reader.py` | +28/−0 | critical | E3 |
| `src/cvntradeag/registry.py` | +343/−0 | critical | E2 |
| `src/cvntradeag/verdict.py` | +16/−5 | critical | E5 |
| `tests/campaigns.py` | +69/−0 | low | Helpers of the tests |
| `tests/conftest.py` | +33/−0 | low | Temporary root and anchors |
| `tests/controls/test_reception.py` | +103/−0 | control | §3 |
| `tests/test_anchors.py` | +66/−0 | control | §3 |
| `tests/test_imports.py` | +20/−0 | control | One test added |
| `tests/test_journal.py` | +120/−0 | control | §3 |
| `tests/test_reader.py` | +247/−0 | control | §3 |
| `tests/test_registry.py` | +491/−0 | control | §3 |

No control, assertion or validation is removed.

**Maintenance delta**: `production +582/−12 | tests +1216/−0 | docs +361/−27 | files +12/−0 | dependencies +0/−0`

## 2. Sensitive paths touched

- `src/cvntradeag/`: four new modules (E1 to E4); `verdict.py` and `charter.py` changed without a change of rule (E5).
- `scripts/hygiene.py`, `.github/workflows/ci.yml`: one check added, one step added (E6). Control files: the PR has the owner checklist.
- `.claude/settings.json`: three rules added, which deny the root of the campaigns to Claude Code. None removed.
- `tests/controls/test_reception.py`: new. The dummy charter and the eleven reference verdicts do not change.
- A0013, its index line, `CLAUDE.md`, `COMMITTEE_CONTEXT.md` (version 11), `SECURITY.md`: E7 and the project context.

## 3. Conformance to the plan

| Plan item | Where | Test (`tests/`) |
|---|---|---|
| Decision and debit in one write transaction; full flush (§3.3) | E1 `locked`, E2 `request_trial` | `test_two_requests_for_the_last_trial_give_one_debit`, `test_a_debit_is_whole_or_absent_when_the_process_dies`, `test_the_lock_is_exclusive_and_writes_reach_the_disk` |
| Only the next line is accepted; an edit or a gap is seen (§3.3) | E1 `SCHEMA`, `Journal` | `test_the_file_refuses_anything_but_the_next_line`, `test_an_edit_around_the_triggers_is_seen` |
| One fixed root, one folder per campaign, created once, never completed (§3.4) | E2 `ROOT`, `open_campaign` | `test_a_campaign_has_one_place_whatever_the_caller_does`, `test_two_creations_give_one_campaign`, `test_an_incomplete_campaign_is_neither_used_nor_completed` |
| The same function checks a line on write and on read (§3.4) | E2 `State.apply` | `test_right_hashes_do_not_make_a_line_acceptable` |
| Anchored charter, last version, campaign not closed (§3.4) | E4 | `test_anchors.py`, `test_a_charter_that_is_not_approved_creates_nothing` |
| Four outcomes in their order, one line per request (§3.5) | E2 `State.outcome`, `request_trial` | `test_each_request_leaves_one_line_and_only_an_admission_is_debited` |
| Verdict from the recorded reasons; excluded effects named (§3.5) | E2 `_decide`, E5 | `test_the_verdict_is_computed_from_the_recorded_reasons`, `test_the_record_names_each_excluded_effect` |
| The reader holds the lock of the registry; one opening (§3.6) | E3 | `test_nothing_ends_while_the_reader_works`, `test_two_readers_read_once`, `test_the_opening_is_on_disk_before_the_source_is_called` |
| An interrupted read leaves only `confirmation_failed`, then `closed` (§3.6) | E2 `_confirmed`, `_closed`; E3 | `test_a_source_that_fails_ends_the_confirmation` (four kinds of failure), and the killed reader above |
| Reconciliation before every operation (§3.6) | E2 `_reconcile`, `held` | `test_an_abnormal_access_log_stops_everything`, `test_an_access_log_put_back_to_an_older_state_is_seen`, `test_an_access_after_a_final_line_is_seen` |
| No log line; errors hold a code only (§3.8, A0008 invariant 5) | E1 `RegistryError` | `test_no_value_leaves_the_judge` |
| Reception test of `SECURITY.md` (§7, item 10) | — | `controls/test_reception.py` |
| CI check of the anchors (§3.4) | E6 | `AnchorsTest`, in `scripts/tests/test_hygiene.py` |
| Methods and judge import nothing from each other (§7, item 9) | — | `test_agents_and_judge_do_not_meet` |
| Amendment of A0013, invariant 7 (§3.8) | E7 | Owner's decision, 2026-12-31 |

The eight carried obligations of the plan are met; the ones for later Stories (§3.9) are recorded in `CLAUDE_CODE_SESSIONS.md`.

**Recommendations of the plan review** (session `ca418170`): the window in which an access log put back to empty is not seen, a killed reader included, is described in `SECURITY.md` and given to `CVN-N018-ED-S05`.

## 4. Tests and evidence

- CI on the reviewed content: `qa` and `repo-hygiene` pass (run 52976116991). `guardrails` fails on G3 and G5 alone, both for the missing evidence block, as expected before this review.
- CodeRabbit: four remarks, all minor or trivial. **Two followed**: an anchor with an impossible date is refused by the judge too, and the boundary test refuses relative imports. **One not followed**: to answer `duplicate` after the opening is authorised; the plan (§3.4) accepts a request only while research is open, and the recorded trial stays readable in the registry. **One left to this review**: to hide every exception of the source (§5, question 5). Its warning on the closing record of the previous Story is not followed: the project puts that record in the next PR. No new remark on the reviewed content.
- **Real processes**: the races (two requests, two readers, two creations; several rounds each) and the interruptions (a process killed before and after its commit, a reader killed while it reads) use separate processes, not threads.
- **Broken rules**: 97 changes were made one at a time in a copy: the transaction, the flush, each trigger, each condition of each line, the reconciliation, the anchors, the reader, the CI check. The tests detect all 97; the unbroken copy passes.
- **Rules already accepted** (plan, R5): the 54 broken rules of the filter and the verdict are detected again. Their second writings, on 2,640 requests and 462 combinations of intervals, show no difference. Their tests do not change.
- **Whole suite, locally**: 675 tests and 137 tests of the scripts.

No test reads real market data or sealed data, calls the network or needs a real key. Registries of the tests live in temporary folders.

**What this does not show** (plan, §3.7). The chain of hashes shows an edit or a gap. It does not show a careful forgery by the person who holds the machine, a folder deleted and opened again, nor the removal of the last lines. An old local copy of `main` can hide a newer anchor. Both are in `SECURITY.md` and block a real campaign until `CVN-N018-ED-S05`. The power failure is not tested: only the settings of the flush are.

## 5. Departures from the plan

No change of rule. One narrowing and three precisions.

- **Errors of the source.** The plan (§3.8) says that errors hide the original exception. The reader hides `OSError` and `ValueError`, what a read or a decoding raises. Another exception, such as a bug in the source, keeps its own message. In every case the opening stays without a read, so no confirmation is possible. The lint rules of the project refuse to catch any exception (`BLE001`, A0007). The source is a dummy here; `CVN-N018-ED-S04` must hide every error that the real source can raise (obligation recorded).
- **A repeated claim** is answered `duplicate`, and its line also holds the reasons that the filter gives to this new request. They do not change the recorded trial. The plan did not say it.
- **Git working tree.** The root is refused inside one at every operation, not only when a campaign is opened.
- **Anchors.** CI also refuses a new comment line: an added line is an anchor.

## 6. Critical excerpts

**E1** — the journal. `src/cvntradeag/journal.py`, lines 1–105:

```python
"""A file to which lines are only added: the registry of a campaign, and the access log of its sealed data (A0002).

One SQLite file. The hash of a line covers the line before it, so an edit or a gap is seen. The removal of the last
lines is not. Both files are read through SQLite only: closing them otherwise would drop the locks of the process.
"""

import hashlib
import json
import sqlite3
from collections.abc import Iterator, Mapping
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

EMPTY = "0" * 64  # the hash before the first line
WAIT_SECONDS = 5.0  # for the write lock
SCHEMA = """
begin;
create table line (number integer primary key, content text not null, sha256 text not null) strict;
create trigger only_the_next before insert on line
    when new.number is not (select coalesce(max(number), 0) + 1 from line)
    begin select raise(abort, 'append_only'); end;
create trigger no_update before update on line begin select raise(abort, 'append_only'); end;
create trigger no_delete before delete on line begin select raise(abort, 'append_only'); end;
commit;
"""
MODULES = ("admission", "anchors", "charter", "journal", "reader", "registry", "verdict")
JUDGE = hashlib.sha256(b"".join(Path(__file__).with_name(f"{name}.py").read_bytes() for name in MODULES)).hexdigest()


class RegistryError(Exception):
    """An operation that stops. The code is stable and quotes nothing (A0008 invariant 3)."""

    def __init__(self, code: str) -> None:
        super().__init__(f"code={code}")
        self.code = code


@dataclass(frozen=True)
class Line:
    content: Mapping[str, Any]
    sha256: str


@contextmanager
def _coded() -> Iterator[None]:
    try:
        yield
    except sqlite3.Error as error:
        busy = getattr(error, "sqlite_errorcode", 0) & 0xFF == sqlite3.SQLITE_BUSY
        raise RegistryError("campaign_busy" if busy else "journal_failed") from None


def _hash(previous: str, number: int, text: str) -> str:
    return hashlib.sha256(f"{previous}\n{number}\n{text}".encode()).hexdigest()


class Journal:
    """The lines of a file whose write lock is held. A line is kept only if the block of `locked` ends normally."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self.lines: list[Line] = []
        rows = connection.execute("select content, sha256 from line order by number").fetchall()
        for number, (text, sha256) in enumerate(rows, 1):
            if sha256 != _hash(self.head, number, text):
                raise RegistryError("journal_corrupt")
            try:
                self.lines.append(Line(json.loads(text), sha256))
            except ValueError:
                raise RegistryError("journal_corrupt") from None

    @property
    def head(self) -> str:
        return self.lines[-1].sha256 if self.lines else EMPTY

    def append(self, kind: str, **fields: Any) -> Line:
        content = {"kind": kind, "at": datetime.now(UTC).isoformat(), "judge": JUDGE, **fields}
        text, number = json.dumps(content, sort_keys=True), len(self.lines) + 1
        line = Line(json.loads(text), _hash(self.head, number, text))
        self._connection.execute("insert into line values (?, ?, ?)", (number, text, line.sha256))
        self.lines.append(line)
        return line


def create(path: Path) -> None:
    """A new file, never one that exists."""
    path.touch(mode=0o600, exist_ok=False)
    with _coded(), closing(sqlite3.connect(path, autocommit=True)) as connection:
        connection.executescript(SCHEMA)


@contextmanager
def locked(path: Path) -> Iterator[Journal]:
    """Take the write lock before the first read, and keep it to the end: nobody can write between them."""
    uri = f"{path.as_uri()}?mode=rw"  # a file that is absent is an error, not a new journal
    # Closed without a commit, SQLite undoes the lines of this block.
    with _coded(), closing(sqlite3.connect(uri, uri=True, autocommit=True, timeout=WAIT_SECONDS)) as connection:
        connection.execute("pragma synchronous = extra")
        connection.execute("pragma fullfsync = on")
        connection.execute("begin immediate")
        yield Journal(connection)
        connection.execute("commit")
```

**E2** — the registry. `src/cvntradeag/registry.py`, lines 1–343:

```python
"""The memory of the judge: what was asked, debited, decided and closed in a campaign (A0002, A0004).

One campaign has one folder, named after it under `ROOT` and created once: no operation takes a folder. Each operation
holds the write lock, checks both files and adds one line, kept only if `State.apply` accepts it. The same function
checks every line when the file is read. Nothing is logged: a line never leaves the registry (A0008).
"""

import hashlib
import json
import os
import pwd
import re
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from decimal import Decimal
from pathlib import Path
from typing import Any

from cvntradeag.admission import PREREQUISITES, Reason, Screening, is_finite, refusal_reasons, require
from cvntradeag.anchors import CAMPAIGN, require_anchored
from cvntradeag.charter import Charter, parse_charter
from cvntradeag.journal import EMPTY, Journal, Line, RegistryError, create, locked
from cvntradeag.verdict import Evidence, Interval, Verdict, excluded_effects, verdict

# The home folder of the account, not the variable HOME: the caller cannot choose another place.
ROOT = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".cvntradeag" / "campaigns"
REGISTRY, ACCESS_LOG = "registry.sqlite", "access.sqlite"
ACCESSES = ("opening", "read")  # all that an access log may hold, in this order
SHA256, CODE = re.compile(r"[0-9a-f]{64}"), re.compile(r"[a-z][a-z_]*")


@dataclass(frozen=True)
class Hypothesis:
    family: str
    statement: str
    strategy_sha256: str  # of the reviewed code
    parameters: Mapping[str, str]
    expected_annual_excess: Decimal  # percentage points, net, over the benchmark: the scale of the charter
    justification: str

    @property
    def claim(self) -> str:
        """What is tested. Another statement, expected effect or justification does not make another claim."""
        tested = [self.family, self.strategy_sha256, dict(self.parameters)]
        return hashlib.sha256(json.dumps(tested, sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class Trial:
    number: int
    claim: str
    reasons: tuple[Reason, ...]  # as recorded at admission
    verdict: Verdict | None = None
    failure: str | None = None

    @property
    def is_open(self) -> bool:
        return self.verdict is None and self.failure is None


@dataclass(frozen=True)
class Answer:
    outcome: str  # only a fresh "reserved" gives the right to evaluate
    reasons: tuple[Reason, ...]
    trial: Trial | None


def _refuse_if(condition: bool, code: str) -> None:
    if condition:
        raise RegistryError(code)


@dataclass
class State:
    """What the lines of a registry say. `apply` refuses a line that the ones before it do not allow."""

    campaign: str
    access: Sequence[str]  # the hashes of the access log, from the empty one
    charter: Charter | None = None
    trials: dict[int, Trial] = field(default_factory=dict)
    authorization: str | None = None  # hash of the line that authorised the opening
    unconfirmed: tuple[int, ...] = ()  # the trials that still wait for their confirmation
    confirmation_failed: bool = False
    closed: bool = False
    seen: int = 0  # lines of the access log when the last line was written

    def rules(self) -> Charter:
        if self.charter is None:
            raise RegistryError("campaign_incomplete")
        return self.charter

    def trial_of(self, claim: str) -> Trial | None:
        return next((trial for trial in self.trials.values() if trial.claim == claim), None)

    def outcome(self, claim: str, reasons: Sequence[Reason]) -> str:
        if self.trial_of(claim):
            return "duplicate"
        if reasons:
            return "refused"
        return "reserved" if len(self.trials) < self.rules().trials else "exhausted"

    def open_trial(self, number: int) -> Trial:
        trial = self.trials.get(number)
        if trial is None or not trial.is_open:
            raise RegistryError("trial_not_open")
        return trial

    def trial_to_confirm(self, number: int) -> Trial:
        _refuse_if(number not in self.unconfirmed, "not_pending")
        return self.trials[number]

    def require_unopened(self) -> None:
        _refuse_if(not self.unconfirmed, "not_pending")
        _refuse_if(len(self.access) > 1, "already_opened")

    def apply(self, line: Line) -> None:
        content = line.content
        _refuse_if(self.closed, "campaign_closed")
        _refuse_if(content["access"] not in self.access, "reconciliation_failed")
        _refuse_if((self.charter is None) != (content["kind"] == "opened"), "campaign_incomplete")
        self.seen = self.access.index(content["access"])
        _refuse_if(self.authorization is None and self.seen > 0, "reconciliation_failed")
        KINDS[content["kind"]](self, line)

    def _opened(self, line: Line) -> None:
        self.charter = parse_charter(line.content["charter"].encode("utf-8"))
        _refuse_if(self.charter.id != self.campaign, "campaign_mismatch")

    def _requested(self, line: Line) -> None:
        content = line.content
        claim, reasons = content["claim"], tuple(map(Reason, content["reasons"]))
        _refuse_if(self.authorization is not None, "research_closed")
        _refuse_if(content["outcome"] != self.outcome(claim, reasons), "outcome_mismatch")
        if content["outcome"] == "reserved":
            number = len(self.trials) + 1
            self.trials[number] = Trial(number, claim, reasons)

    def _judged(self, line: Line) -> None:
        trial = self.open_trial(line.content["trial"])
        self.trials[trial.number] = replace(trial, verdict=Verdict(line.content["verdict"]))

    def _failed(self, line: Line) -> None:
        trial = self.open_trial(line.content["trial"])
        self.trials[trial.number] = replace(trial, failure=line.content["code"])

    def _opening_authorized(self, line: Line) -> None:
        batch = tuple(line.content["trials"])
        _refuse_if(self.authorization is not None, "already_authorized")
        _refuse_if(any(trial.is_open for trial in self.trials.values()), "trial_open")
        _refuse_if(not 1 <= len(batch) <= self.rules().confirmation_slots or len(set(batch)) < len(batch), "batch")
        promoted = {number for number, trial in self.trials.items() if trial.verdict is Verdict.PROMOTE}
        _refuse_if(not promoted.issuperset(batch), "batch")
        self.authorization, self.unconfirmed = line.sha256, batch

    def _confirmed(self, line: Line) -> None:
        confirmed = self.trial_to_confirm(line.content["trial"]).number
        _refuse_if(self.seen < len(ACCESSES), "opening_incomplete")
        Verdict(line.content["verdict"])
        self.unconfirmed = tuple(number for number in self.unconfirmed if number != confirmed)

    def _confirmation_failed(self, line: Line) -> None:
        _refuse_if(not self.unconfirmed, "not_pending")
        self.confirmation_failed, self.unconfirmed = True, ()

    def _closed(self, line: Line) -> None:
        _refuse_if(any(trial.is_open for trial in self.trials.values()), "trial_open")
        _refuse_if(bool(self.unconfirmed), "confirmation_pending")
        self.closed = True


KINDS = {
    "opened": State._opened,
    "requested": State._requested,
    "judged": State._judged,
    "failed": State._failed,
    "opening_authorized": State._opening_authorized,
    "confirmed": State._confirmed,
    "confirmation_failed": State._confirmation_failed,
    "closed": State._closed,
}


@dataclass(frozen=True)
class Campaign:
    """A campaign whose write lock is held, with both files checked."""

    journal: Journal
    state: State
    access_log: Path

    def write(self, kind: str, **fields: Any) -> Line:
        line = self.journal.append(kind, access=self.state.access[-1], **fields)
        self.state.apply(line)  # a refusal here undoes the line: the transaction is not committed
        return line


def _reconcile(state: State, log: Sequence[Line]) -> None:
    """At most one opening, the authorised one, then its end; and nothing after a final line."""
    kinds = tuple(line.content["kind"] for line in log)
    _refuse_if(kinds != ACCESSES[: len(kinds)], "reconciliation_failed")
    _refuse_if(bool(log) and log[0].content["authorization"] != state.authorization, "reconciliation_failed")
    _refuse_if((state.closed or state.confirmation_failed) and state.seen != len(log), "reconciliation_failed")


def _folder(campaign: str) -> Path:
    root = ROOT.resolve()
    _refuse_if(any((folder / ".git").exists() for folder in (root, *root.parents)), "root_in_git")
    return ROOT / campaign


@contextmanager
def held(campaign: str) -> Iterator[Campaign]:
    """The campaign, locked until the end of the block. Used by the reader too, which writes in the access log only."""
    require(type(campaign) is str and re.fullmatch(CAMPAIGN, campaign) is not None, "campaign")
    registry, access_log = (_folder(campaign) / name for name in (REGISTRY, ACCESS_LOG))
    _refuse_if(not (registry.is_file() and access_log.is_file()), "campaign_incomplete")
    with locked(registry) as journal:
        with locked(access_log) as log:
            lines = tuple(log.lines)
        state = State(campaign, (EMPTY, *(line.sha256 for line in lines)))
        _refuse_if(not journal.lines, "campaign_incomplete")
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


def open_campaign(content: bytes) -> str:
    """From the bytes of the charter. The folder is created once: nothing is recreated, completed or replaced."""
    require(type(content) is bytes, "charter")
    charter = parse_charter(content)
    _refuse_if(re.fullmatch(CAMPAIGN, charter.id) is None, "campaign_id")
    require_anchored(charter)
    folder = _folder(charter.id)
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        folder.mkdir(mode=0o700)
    except FileExistsError:
        raise RegistryError("campaign_exists") from None
    create(folder / ACCESS_LOG)
    create(folder / REGISTRY)
    with locked(folder / REGISTRY) as journal:
        Campaign(journal, State(charter.id, (EMPTY,)), folder / ACCESS_LOG).write("opened", charter=content.decode())
    return charter.id


def _check_hypothesis(hypothesis: Hypothesis) -> None:
    require(type(hypothesis) is Hypothesis, "hypothesis")
    for name in ("family", "statement", "strategy_sha256", "justification"):
        value = getattr(hypothesis, name)
        require(type(value) is str and bool(value.strip()), name)
    require(SHA256.fullmatch(hypothesis.strategy_sha256) is not None, "strategy_sha256")
    parameters = hypothesis.parameters
    require(type(parameters) is dict, "parameters")
    require(all(type(text) is str for pair in parameters.items() for text in pair), "parameters")
    require(is_finite(hypothesis.expected_annual_excess), "expected_annual_excess")


def request_trial(campaign: str, hypothesis: Hypothesis, screening: Screening) -> Answer:
    """The answer of the filter and the debit are one line: an admission of A never pays for B."""
    _check_hypothesis(hypothesis)
    with held(campaign) as open_one:
        state, claim, effect = open_one.state, hypothesis.claim, hypothesis.expected_annual_excess
        reasons = refusal_reasons(state.rules(), hypothesis.family, effect, screening)
        outcome = state.outcome(claim, reasons)
        open_one.write(
            "requested",
            hypothesis={**vars(hypothesis), "expected_annual_excess": str(effect)},
            claim=claim,
            screening={
                **{name: getattr(screening, name) for name in PREREQUISITES},
                "mde": None if screening.mde is None else str(screening.mde),
            },
            outcome=outcome,
            reasons=reasons,
            verdict=Verdict.INFEASIBLE if outcome == "refused" else None,
        )
        return Answer(outcome, reasons, state.trial_of(claim))


def _bounds(interval: Interval | None) -> list[str] | None:
    return None if interval is None else [str(interval.lower), str(interval.upper)]


def _decide(open_one: Campaign, kind: str, trial: Trial, evidence: Evidence) -> Verdict:
    """From the reasons recorded at admission, never computed again, and the evidence."""
    charter = open_one.state.rules()
    decision = verdict(charter, trial.reasons, evidence)
    open_one.write(
        kind,
        trial=trial.number,
        evidence={"excess": _bounds(evidence.excess), "absolute": _bounds(evidence.absolute)},
        excluded=excluded_effects(charter, evidence),
        verdict=decision,
    )
    return decision


def record_result(campaign: str, number: int, evidence: Evidence) -> Verdict:
    require(type(number) is int, "trial")
    with held(campaign) as open_one:
        return _decide(open_one, "judged", open_one.state.open_trial(number), evidence)


def record_failure(campaign: str, number: int, code: str) -> None:
    """A trial that will have no result, an interrupted one included. Its debit remains."""
    require(type(number) is int, "trial")
    require(type(code) is str and CODE.fullmatch(code) is not None, "code")
    with held(campaign) as open_one:
        open_one.write("failed", trial=number, code=code)


def authorize_opening(campaign: str, trials: tuple[int, ...]) -> None:
    """Research ends here: no new trial once fresh data may have been seen."""
    require(type(trials) is tuple and all(type(number) is int for number in trials), "trials")
    with held(campaign) as open_one:
        open_one.write("opening_authorized", trials=trials)


def record_confirmation(campaign: str, number: int, evidence: Evidence) -> Verdict:
    require(type(number) is int, "trial")
    with held(campaign) as open_one:
        return _decide(open_one, "confirmed", open_one.state.trial_to_confirm(number), evidence)


def record_confirmation_failure(campaign: str, code: str) -> None:
    """Final: no opening and no confirmation after it. The research verdicts stay, as history."""
    require(type(code) is str and CODE.fullmatch(code) is not None, "code")
    with held(campaign) as open_one:
        open_one.write("confirmation_failed", code=code)


def close_campaign(campaign: str) -> str:
    """The hash to anchor. It covers the access log, whose last hash is in the line."""
    with held(campaign) as open_one:
        return open_one.write("closed").sha256
```

**E3** — the reader. `src/cvntradeag/reader.py`, lines 1–28:

```python
"""The one opening of the sealed data of a campaign, simulated until `CVN-N018-ED-S04` (A0002 invariant 7).

The write lock of the registry is held from the first check to the end of the read: a campaign cannot fail or close
meanwhile. If the reader stops, the lock is free and the access log has an opening without a read, for good.
"""

import hashlib
from collections.abc import Callable

from cvntradeag.admission import require
from cvntradeag.journal import RegistryError, locked
from cvntradeag.registry import held


def open_once(campaign: str, source: Callable[[], bytes]) -> bytes:
    with held(campaign) as open_one:
        state = open_one.state
        state.require_unopened()
        with locked(open_one.access_log) as log:
            log.append("opening", authorization=state.authorization)
        try:
            data = source()
        except OSError, ValueError:  # what a read or a decoding raises; the message may quote the data
            raise RegistryError("source_failed") from None
        require(type(data) is bytes, "source")
        with locked(open_one.access_log) as log:
            log.append("read", sha256=hashlib.sha256(data).hexdigest(), size=len(data))
        return data
```

**E4** — the anchors. `src/cvntradeag/anchors.py`, lines 1–42:

```python
"""The owner's approval of a campaign: the hash of its charter in the anchors of the default branch (A0002)."""

import re
import subprocess
from datetime import date
from pathlib import Path

from cvntradeag.charter import Charter
from cvntradeag.journal import RegistryError

REPOSITORY = Path(__file__).resolve().parents[2]
# The local copy of the remote branch. The caller fetches it first: the judge has no network.
ANCHORS = "refs/remotes/origin/main:anchors/anchors.txt"
CAMPAIGN = r"[a-z0-9][a-z0-9-]{0,62}"
ANCHOR = re.compile(rf"([0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}) ({CAMPAIGN}) (charter|registry) sha256:([0-9a-f]{{64}})")


def _is_date(text: str) -> bool:
    try:
        return bool(date.fromisoformat(text))
    except ValueError:
        return False


def require_anchored(charter: Charter) -> None:
    """The last charter anchored for this campaign is this one, and the campaign is not closed."""
    command = ["git", "-C", str(REPOSITORY), "show", ANCHORS]
    try:
        text = subprocess.run(command, capture_output=True, check=True).stdout.decode("utf-8")
    except OSError, subprocess.CalledProcessError, UnicodeDecodeError:
        raise RegistryError("anchors_unreadable") from None
    mine = []
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        anchor = ANCHOR.fullmatch(line)
        if anchor is None or not _is_date(anchor[1]):
            raise RegistryError("anchors_unreadable")
        if anchor[2] == charter.id:
            mine.append((anchor[3], anchor[4]))
    if not mine or mine[-1] != ("charter", charter.sha256) or any(kind == "registry" for kind, _ in mine):
        raise RegistryError("charter_not_anchored")
```

**E5** — the changes of the verdict rule and of the charter reader.

```diff
diff --git a/src/cvntradeag/charter.py b/src/cvntradeag/charter.py
index 20fa13a..27fd6b0 100644
--- a/src/cvntradeag/charter.py
+++ b/src/cvntradeag/charter.py
@@ -116,12 +116,8 @@ def _check_values(charter: Charter) -> None:
     _require(first <= charter.confirmation_end, "charter_periods", "periods.confirmation_end")


-def load_charter(path: Path) -> Charter:
-    """The charter in the file, or a `CharterError`. The hash and the values come from the same bytes."""
-    try:
-        content = path.read_bytes()
-    except OSError as error:
-        raise CharterError("charter_unreadable", "file") from error
+def parse_charter(content: bytes) -> Charter:
+    """The charter in the bytes of a file, or a `CharterError`. The hash and the values come from the same bytes."""
     data = _parse(content)
     _require(type(data.get("schema")) is int and data.pop("schema") == 1, "charter_schema", "schema")
     sections = {name: data.pop(name, {}) for name in FIELDS if name != "campaign"}
@@ -132,3 +128,11 @@ def load_charter(path: Path) -> Charter:
     charter = Charter(**values)
     _check_values(charter)
     return charter
+
+
+def load_charter(path: Path) -> Charter:
+    try:
+        content = path.read_bytes()
+    except OSError as error:
+        raise CharterError("charter_unreadable", "file") from error
+    return parse_charter(content)
diff --git a/src/cvntradeag/verdict.py b/src/cvntradeag/verdict.py
index 2f724ed..a10194b 100644
--- a/src/cvntradeag/verdict.py
+++ b/src/cvntradeag/verdict.py
@@ -53,16 +53,27 @@ def _check_request(charter: Charter, reasons: tuple[Reason, ...], evidence: Evid
         _check_interval(evidence.absolute, "absolute")


+def _required(charter: Charter, evidence: Evidence) -> dict[str, tuple[Interval, Decimal]]:
+    """Each required effect, with its threshold."""
+    required = {"excess": (evidence.excess, charter.e_min)}
+    if evidence.absolute is not None:
+        required["absolute"] = (evidence.absolute, Decimal(0))
+    return required
+
+
+def excluded_effects(charter: Charter, evidence: Evidence) -> tuple[str, ...]:
+    """The required effects that the evidence excludes. One is enough for `KILL`. The request is already checked."""
+    required = _required(charter, evidence).items()
+    return tuple(name for name, (interval, threshold) in required if interval.upper < threshold)
+
+
 def verdict(charter: Charter, reasons: tuple[Reason, ...], evidence: Evidence | None) -> Verdict:
     """The verdict on a hypothesis, from the answer of the filter at admission and the evidence of its trial."""
     _check_request(charter, reasons, evidence)
     if evidence is None:
         return Verdict.INFEASIBLE
-    required = [(evidence.excess, charter.e_min)]
-    if evidence.absolute is not None:
-        required.append((evidence.absolute, Decimal(0)))
-    if any(interval.upper < threshold for interval, threshold in required):
+    if excluded_effects(charter, evidence):
         return Verdict.KILL
-    if all(interval.lower > threshold for interval, threshold in required):
+    if all(interval.lower > threshold for interval, threshold in _required(charter, evidence).values()):
         return Verdict.PROMOTE
     return Verdict.INCONCLUSIVE
```

**E6** — the CI check.

```diff
diff --git a/.github/workflows/ci.yml b/.github/workflows/ci.yml
index d31fdc9..e46a70d 100644
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -21,7 +21,7 @@ jobs:
     steps:
       - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
         with:
-          # Full history: kept for the gate's compatibility test with the bootstrap commit
+          # Full history: for the check of the anchors, and for the gate's compatibility test with the bootstrap commit
           # (carried obligation, documentation/process/CLAUDE_CODE_SESSIONS.md).
           fetch-depth: 0
           persist-credentials: false
@@ -52,6 +52,9 @@ jobs:
       - name: private_files
         if: ${{ !cancelled() }}
         run: python3 scripts/hygiene.py private-files
+      - name: anchors_append_only
+        if: ${{ !cancelled() }}
+        run: python3 scripts/hygiene.py anchors-append-only
       - name: pin check
         if: ${{ !cancelled() }}
         run: python3 scripts/check_pins.py
diff --git a/scripts/hygiene.py b/scripts/hygiene.py
index 369d1db..11a9f10 100755
--- a/scripts/hygiene.py
+++ b/scripts/hygiene.py
@@ -9,6 +9,8 @@ Each subcommand is one rule and prints `rule=<id> result=pass|fail`:
                           status, and the founding ones (A0002 to A0004) are present
   policy-render           .coderabbit.yaml policy block matches policy.toml (--write regenerates)
   secrets-scan            detect-secrets against .secrets.baseline, on every tracked file
+  anchors-append-only     anchors/anchors.txt only grows, by well-formed lines, since the first parent of HEAD: the
+                          base branch for the merge commit of a PR, the previous state after a squash merge
   private-files [FILE..]  no private, data, log, registry or database file (tracked, or the given files)
 """

@@ -21,6 +23,7 @@ import shutil
 import subprocess
 import sys
 import tomllib
+from datetime import date
 from pathlib import Path
 from typing import Any, Callable

@@ -197,12 +200,40 @@ def check_private_files(root: Path, files: list[str], policy: Policy) -> list[st
     return [f for f in files if any(p.search(f) for p in patterns)]


+ANCHORS_REL = "anchors/anchors.txt"
+# The judge has its own copy of this format (src/cvntradeag/anchors.py): scripts import nothing from src/.
+ANCHOR = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}) [a-z0-9][a-z0-9-]{0,62} (?:charter|registry) sha256:[0-9a-f]{64}")
+
+
+def _is_anchor(line: str) -> bool:
+    match = ANCHOR.fullmatch(line)
+    try:
+        return match is not None and bool(date.fromisoformat(match[1]))
+    except ValueError:
+        return False
+
+
+def check_anchors_append_only(root: Path, files: list[str], policy: Policy) -> list[str]:
+    shown = subprocess.run(["git", "show", f"HEAD^1:{ANCHORS_REL}"], cwd=root, capture_output=True)
+    if shown.returncode != 0:
+        return ["the previous version cannot be read: nothing was compared"]
+    path = root / ANCHORS_REL
+    current = path.read_bytes() if path.is_file() else b""
+    if not current.startswith(shown.stdout):
+        return ["an existing line was edited, moved or removed"]
+    added = current[len(shown.stdout) :].decode("utf-8", errors="replace")
+    if added and not (added.endswith("\n") and shown.stdout.endswith(b"\n")):
+        return ["the last line has no end"]
+    return [f"added line {n} is not an anchor" for n, line in enumerate(added.split("\n")[:-1], 1) if not _is_anchor(line)]
+
+
 CHECKS: dict[str, tuple[str, Check]] = {
     "actions-unpinned": ("actions_unpinned", check_actions_unpinned),
     "publish-permission": ("publish_permission", check_publish_permission),
     "adr-index": ("adr_index", check_adr_index),
     "policy-render": ("policy_render_stale", check_policy_render),
     "secrets-scan": ("secrets_scan", check_secrets_scan),
+    "anchors-append-only": ("anchors_append_only", check_anchors_append_only),
     "private-files": ("private_files", check_private_files),
 }
```

**E7** — the amendment of A0013.

```diff
diff --git a/documentation/adr/A0013-governance-observability-probe-fail-closed.md b/documentation/adr/A0013-governance-observability-probe-fail-closed.md
index c287257..a78972f 100644
--- a/documentation/adr/A0013-governance-observability-probe-fail-closed.md
+++ b/documentation/adr/A0013-governance-observability-probe-fail-closed.md
@@ -1,10 +1,10 @@
-# A0013 — Governance observability probe, fail-closed; run telemetry is decided with the judge
+# A0013 — Governance observability probe, fail-closed; judge runs export no telemetry

 **Status**: draft
 **Date**: 2026-12-26
 **Introduced by**: `CVN-N018-EA-S01`
 **Supersedes**: none · **Superseded by**: none
-**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories, where it also governs a running service. This repository has no service: the part that concerns the governance skills is kept, and the telemetry of the laboratory's own runs is left as an open decision. Amended 2026-12-27 (plan revisions 2 and 2.1): the runs of M0 are allowed without export, and every attempt counts.
+**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories, where it also governs a running service. This repository has no service: the part that concerns the governance skills is kept, and the telemetry of the laboratory's own runs is left as an open decision. Amended 2026-12-27 (plan revisions 2 and 2.1): the runs of M0 are allowed without export, and every attempt counts. Amended 2026-12-31 by `CVN-N018-ED-S01`, on the owner's decision (plan session `ca418170`): judge runs export no telemetry.

 ## Context

@@ -12,7 +12,7 @@ In the owner's other repositories, nothing runs without the full chain OpenTelem

 ## Decision

-Every governance skill starts with `make obs-check`, an end-to-end probe through the owner's observability chain, with no default success. Whether the laboratory's runs also export telemetry, and with which fail-closed rule, is decided by the Story that builds the judge (`CVN-N018-ED`), by amending this ADR before any judge run. The runs of the agentic MVP (M0) precede the judge: they are allowed without telemetry export, with a local trace and their cost.
+Every governance skill starts with `make obs-check`, an end-to-end probe through the owner's observability chain, with no default success. The runs of the judge export no telemetry: the registry and the access log are the proof and must work without a network, and an export would add a way out for results that agents must not see. The owner looks at this decision again before the first real campaign (`CVN-N018-ED-S05`). The runs of the agentic MVP (M0) precede the judge: they are allowed without telemetry export, with a local trace and their cost.

 ## Invariants

@@ -22,7 +22,7 @@ Every governance skill starts with `make obs-check`, an end-to-end probe through
 4. The collector's address and credentials are runtime configuration on the owner's machine only; none appears in this repository (A0009, A0011).
 5. Dashboards, if any, are JSON under `observability/dashboards/`, with no address.
 6. No telemetry field carries market data, a candidate result or registry content (A0008 invariant 2).
-7. No judge run exports telemetry before this ADR is amended with the rule that governs it *(process: the plan dossier of the first `CVN-N018-ED` Story)*.
+7. Judge runs export no telemetry. The audit trail is the registry and the access log; if either cannot be written or read, the run stops. A Story that needs an export amends this ADR first. Checked by the sentinel test (`tests/controls/test_reception.py`) and the import boundary (`tests/test_imports.py`).
 8. M0 runs export no telemetry. Each attempt is recorded outside the repository before its launch (method and version, case id), then completed with its output, outcome and cost. Every assigned attempt stays in the denominator, for every method: an error, a timeout, an invalid output or a lost trace scores zero, and a relaunch never replaces an attempt. A justified abstention is not an error; the correction grid scores it. If a trace or a cost that the comparison needs cannot be recovered, no positive conclusion is drawn. This rule is frozen before any M0 evaluation *(process: the plan dossiers of the M0 Stories)*.

 ## Alternatives rejected
@@ -31,7 +31,7 @@ Requiring an OTLP export for every local run now (a decision about a judge that

 ## Consequences

-The skills behave as in the owner's other repositories. One decision stays open and is named.
+The skills behave as in the owner's other repositories. A campaign has no live dashboard.

 ## Rollback
```

Full diff: `git diff --no-ext-diff --no-color --full-index a623894fbc05fe306b26d8ab405c013ceb1c6c5d 9e9b6c9cf4c27982306af91b044091f8140ed6e5`, SHA-256 of its output `00465496985c4f4287a939bb85715a98c0e9ccba90fc3019fcd9edc9ff3bed0b`. This dossier is not in it: it is added after.

## 7. Question for the committee

1. Can one campaign give more trials than its charter allows, or debit a trial for another claim than the one admitted?
2. Is there an order of events in which the source is read twice, or read after `confirmation_failed` or `closed`?
3. After an interrupted read, is there a path to a confirmation or a normal closing?
4. Is there a state of the two files, among those the plan calls abnormal, that an operation accepts?
5. Is the narrowing of §5 (errors of the source) acceptable on dummy data, with the obligation given to `CVN-N018-ED-S04`?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-31 · **Committee session**: `16ee26d8` · **Meeting**: `meeting#315`

**Blockers**: B1, ordinary source exceptions leak their messages; B2, claim identity and recorded parameters can diverge; B3, a valid event name can substitute for missing evidence; B4, journal verification ignores the stored line number

**Owner decision**:

**Waiver**:
