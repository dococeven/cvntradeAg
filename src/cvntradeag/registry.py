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
