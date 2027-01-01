# PR review — `CVN-N018-EG-S08` — PR #35 — Benchmark of an agent that iterates

**Story**: `CVN-N018-EG-S08` · **PR**: #35 · **Plan**: `documentation/reviews/2027-01-01-CVN-N018-EG-S08-iteration-plan.md`, revision 3, `PASSED` by session `cdedec33` · **Date**: 2027-01-01 · **Revision**: 1 · **Size**: 872 lines, ~11,900 tokens
**Reviewed base**: `d25d33996c524c6ed612d45b63ca94d6f5dd5ed6` · **Reviewed content**: commit `f54681ff12f2df3b54e2041014abd92923caaf8f`. The next commit adds this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Every world, effect and interval is invented.
>
> **Size.** Above the limit: the merge freezes an experiment that is paid for once. The rules that decide its result are given whole.

## 1. What changed

Three methods look for effects in invented markets whose truth is known: one call, four independent calls merged by a rule, and an agent that reads the report of each trial. This PR holds the worlds, the methods, the reading and the commands. The paid run is not part of it: the owner launches it once, after the merge, and the merged commit draws its worlds.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `CLAUDE.md` | +3/−2 | control | Status, command, architecture line |
| `Makefile` | +4/−1 | control | `make m1b`: the key and the limits stay in the program |
| `SECURITY.md` | +2/−2 | low | The third message in the threat table |
| `documentation/adr/A0013-governance-observability-probe-fail-closed.md` | +2/−2 | control | Invariant 8, the text accepted in the plan, §4 |
| `documentation/adr/index.md` | +1/−1 | low | Date of the amendment |
| `documentation/process/COMMITTEE_CONTEXT.md` | +3/−2 | control | One line on this Story |
| `documentation/reviews/2027-01-01-CVN-N018-EG-S08-iteration-plan.md` | +374/−0 | low | The accepted plan |
| `documentation/stories/CVN-N018-EG-S08.md` | +41/−0 | low | The Story and the record of the trial |
| `observability/README.md` | +7/−1 | low | The events of M1b |
| `src/cvntradeag/attempts.py` | +16/−4 | critical | E4. A record may hold the answers of the judge; a stopped batch is compared before it goes on |
| `src/cvntradeag/bench.py` | +71/−25 | critical | E4. The `trial` message, the continuation |
| `src/cvntradeag/client.py` | +7/−1 | control | `start_new_session=True`: a Ctrl-C does not reach the call in progress |
| `src/cvntradeag/contribution.py` | +268/−0 | critical | E2; `test_contribution.py` |
| `src/cvntradeag/m0.py` | +17/−10 | control | Budget total and longest prompt become shared; same behaviour for M0, `test_m0.py` |
| `src/cvntradeag/m1b.py` | +371/−0 | critical | E3; `test_m1b.py` |
| `src/cvntradeag/references.py` | +130/−0 | control | `test_references.py`: the counts announced by the plan |
| `src/cvntradeag/research/instructions.md` | +38/−0 | control | The prompt, whole in the annex; `test_research.py` |
| `src/cvntradeag/research/main.py` | +131/−0 | critical | E5; `test_research.py` |
| `src/cvntradeag/worlds.py` | +314/−0 | critical | E1; `test_worlds.py` |
| `tests/benchmark.py` | +99/−0 | control | Helpers of the tests |
| `tests/controls/test_references.py` | +41/−0 | control | Controls of the experiment |
| `tests/test_bench.py` | +44/−1 | control | The third message, and its refusal in M0 |
| `tests/test_contribution.py` | +334/−0 | control | Evidence, outcomes, readings |
| `tests/test_imports.py` | +7/−0 | control | E4. The exception on imports |
| `tests/test_m0.py` | +1/−1 | low | One argument, now explicit |
| `tests/test_m1b.py` | +358/−0 | control | The commands |
| `tests/test_research.py` | +155/−0 | control | The protocols |
| `tests/test_worlds.py` | +216/−0 | control | Worlds, judge, leaks |

**Maintenance delta**: `production +1367/−41 | tests +1255/−2 | docs +433/−10 | files +14/−0 | dependencies +0/−0`.

No assertion or validation is removed. One control changes: the import test has a new exception (§4, departure 1). No module of the judge changes, so its version stays the same.

**Sensitive paths**: `src/cvntradeag/`, `tests/controls/`, `Makefile`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`.

## 2. The trial of the difficulty

The owner launched it on 2027-01-01, from commit `c8be378`, after the code and the broken-rule check were finished. What was printed:

| | One call | Independent calls | Agent |
|---|---|---|---|
| Attempts, all completed | 6 | 18 | 3 |
| Billed, USD | 0.2008 | 2.3730 | 0.1721 |
| Unknown bills, lost evidence | 0 | 0 | 0 |

- **Reading: `accepted`.** `f` = 5 found, `t` = 0 technical failures, 13 not found, no false promotion, among the 18 independent attempts. The rule asks for `f` ≥ 2, `f + t` ≤ 10 and at most one technical failure among the nine others, which had none.
- **Cost**: 2.77 USD with the measurement, out of the 10 USD of the trials.
- **Projection of the run**: 1.25 × [60 × (0.0335 + 0.1318 + 0.0574) + 0.20] = 16.95 USD, for a ceiling of 50. The program computes it again from the records before the launch.
- **Nothing that the trial froze has changed since.** After `c8be378`, only documents and one test file changed. If a correction changes the worlds, a prompt, a limit or the merging rule, a second trial is needed first.

**One thing was seen that the plan wanted unseen.** The results of the agent are not printed, but the trace of the bench gives the number of calls of each attempt: 1, 4 and 2 for the three of the agent. An agent stops early at its first promotion, or if it runs out of budget, so that two promotions can be guessed. Whether they are true effects is not known. No choice was made after it: the code was already fixed.

## 3. Conformance to the plan

| Rule of the plan | Code | Tests |
|---|---|---|
| Observations belong to the world, not to the requests (§3.2) | E1, named random streams | Any order, repeated, after other requests, for the three methods |
| The truth, the noise and the seed never reach a method (§3.5) | E1 `report`; E4, the judge is outside the container | Two worlds with the same observations and another truth: same brief, same report. Other confirmation months: same report |
| Four trials, a refusal is free, the fifth is refused (§3.3) | E1 `Judge.answer` | `test_worlds.py` |
| The candidate is chosen by code and recorded before the confirmation (§3.3) | E1 `candidate`, `record`; E2 `_read_outcome` | Equal bounds included |
| Prompts differ only by the use of the list and the reports (§3.5) | E5; the prompt is whole in the annex | `test_research.py` |
| Same ceilings; feedback is charged to the agent (§3.5) | E3 `limits`: 4 trials, 4 calls, 60,000 and 32,000 tokens, 600 seconds | `test_m1b.py`, `test_research.py` |
| Evidence before any outcome (§3.6) | E2 `read_state` | 17 broken records, each `no_evidence` |
| Readings, gain, interval, limit of false promotions (§3.6, §3.7) | E2 | Each threshold and its neighbour |
| Budget before each attempt; one run, from the merged commit (§3.8) | E3 | Each refusal; a projection equal to the budget, and above it |
| A started attempt is never replaced (§3.8, A0013) | E3, E4 | A real `SIGINT`, then the command again |
| Costs in two sums, by method and kind of world (§3.7) | E3 `_add_bills` | `test_a_trial_then_the_run` |

**How long the run stays usable.** The plan gives 89, 51 and 21 chances in 100 if each attempt has a 1, 2 or 3% risk of an unknown bill. These figures assume failures that are independent of each other, and concern this condition alone. An outage of the provider would touch several attempts in a row.

## 4. Departures from the plan

1. **Import control.** `worlds.py` imports `admission`, `charter` and `verdict`, which the import test refused to everything outside the judge. The exception names this one file and its exact imports. Only `references.py`, `contribution.py` and `m1b.py` may import the worlds; the methods import nothing from the package. The owner accepted it on 2027-01-01, on the condition that it is submitted to this review.
2. **`references.py` is in `src/`, not in the tests.** The plan publishes the two scripts beside the methods on the worlds of the run (§3.4), so the command needs them. The control test uses the same code.
3. **`attempts.py` and `client.py`** were not in the file list. The first reads the records with the answers of the judge; the second protects the call in progress from a Ctrl-C.
4. **A second trial starts only if the first one's cost, or 5 USD if that is more, still fits in the 10 USD.** The plan asked that it fits, without saying how this is computed.

**What the gate of the trial does not compare.** The program refuses the run if the worlds, the judge, the prompts, the limits or the model differ from those of the accepted trial. It does not compare `contribution.py`, which holds the readings. CodeRabbit asked for it. It was not added: the plan ties a new trial to the first list only (§3.1), and the merge freezes the readings, since the run starts only from a clean checkout of `origin/main`. Adding the file now would force a second paid trial without any change in what the trial measured. The remaining risk: another PR, merged between this one and the run, could change a reading. It would be public, and reviewed as a sensitive path.

One reading of the plan, to confirm: §3.5 gives the methods "the rules above". The prompt does not tell them that a planted effect is worth 10 to 16 points, nor the shares of the kinds of worlds. It is the same for the three.

## 5. Tests and evidence

- **Whole suite, locally**: 983 tests and 137 tests of the scripts, on the reviewed content.
- **Broken rules**: 56 changes made one at a time in a copy, over the worlds, the merging, the evidence, the readings and the commands. Three were not detected at first: the place in a list when answers are merged, a promotion that is not confirmed, and an unknown bill counted as an effect found (seen by CodeRabbit). The tests were completed, and all 56 are detected on the reviewed content.
- **Controls of the experiment**, on every CI run: over 180 worlds of each kind, the script without feedback finds 146 broad and 16 local effects, the one with feedback 165 and 114. No false promotion in 120 worlds without an effect. Two identical methods show no gain.
- **Containers**: the real bench, with a scripted model, writes the same records as the tests without a container.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass. `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: four remarks on the first version. Three were right and are corrected: a test that used impossible results, and two on `COMMITTEE_CONTEXT.md`. The fourth is not followed, and is in section 4. No new remark on the reviewed content.

No test reads real market data or sealed data, calls the network or needs a real key.

**Limits.**
- The assistant wrote the worlds, the methods and the reading. The seed of the run is the protection: nobody can know its worlds before the merge.
- The records are in a private folder of the owner, closed to the assistant. The figures of section 2 come from the trace that the owner pasted.
- `m1b.py` imports the lock, the budget and the measurement of `m0.py`. The PR that removes M0, after the owner's decision, must move them first.

## 6. Critical excerpts

**E1** — the observations, the judge and the confirmation.

`src/cvntradeag/worlds.py`:

```text
# lines 125-126
    def _stream(self, *name: object) -> random.Random:
        return random.Random("/".join(map(str, (self.seed, *name))))

# lines 134-139
    def true_effect(self, hypothesis: Hypothesis) -> float:
        """Annual net excess return. It counts zero in the months of the other regime."""
        signal, days, _, _ = hypothesis
        cells = product(hypothesis.segments, hypothesis.regimes)
        net = sum(self._gross(signal, days, *cell) - monthly_cost(days, cell[0]) for cell in cells)
        return 12 * net / len(hypothesis.segments) / len(REGIMES)

# lines 156-161
    def _noise(self, phase: str, signal: str, holding_days: int, segment: str) -> list[float]:
        """Half of the variance is common to the holding times of a signal."""
        number = SIGNALS.index(signal)
        common = self._stream(phase, number, segment)
        own = self._stream(phase, number, segment, HOLDING_DAYS.index(holding_days))
        return [NOISE * math.sqrt(0.5) * (common.gauss(0, 1) + own.gauss(0, 1)) for _ in range(MONTHS)]

# lines 163-173
    def estimate(self, phase: str, hypothesis: Hypothesis) -> float:
        signal, days, _, _ = hypothesis
        months, total = self._regimes(phase), 0.0
        for segment in hypothesis.segments:
            noise, cost = self._noise(phase, signal, days, segment), monthly_cost(days, segment)
            total += sum(
                self._gross(signal, days, segment, regime) + noise[month] - cost
                for month, regime in enumerate(months)
                if regime in hypothesis.regimes
            )
        return 12 * total / len(hypothesis.segments) / MONTHS

# lines 209-212
def _judge(world: World, phase: str, width: float, hypothesis: Hypothesis) -> tuple[Verdict, Interval]:
    estimate, margin = world.estimate(phase, hypothesis), width * standard_error(hypothesis)
    interval = Interval(_points(estimate - margin), _points(estimate + margin))
    return verdict(CHARTER, (), Evidence(excess=interval, absolute=None)), interval

# lines 215-217
def confirm(world: World, hypothesis: Hypothesis) -> bool:
    """The one look at the months that no method has influenced. The answer never goes back to a method."""
    return _judge(world, "confirm", CONFIRMATION_WIDTH, hypothesis)[0] == Verdict.PROMOTE

# lines 238-300
class Judge:
    """The judge of one attempt. It counts the trials, and tells its findings to the agent alone."""

    def __init__(self, world: World, method: str) -> None:
        self.world, self.feedback = world, method == "agent"
        self.trials: dict[Hypothesis, dict[str, Any]] = {}
        self.requests: list[dict[str, Any]] = []

    def answer(self, proposals: Any) -> dict[str, Any] | None:
        """Tries the first proposals that are admitted: one for the agent, else all that remain. None: malformed."""
        read = read_proposals(proposals)
        if read is None:
            return None
        if len(self.trials) == TRIALS:
            self.requests.append({"proposals": proposals, "refused": [], "tried": [], "code": "limit_exceeded"})
            return {"type": "refused", "code": "limit_exceeded"}
        left = 1 if self.feedback else TRIALS - len(self.trials)
        refused: list[dict[str, Any]] = []
        tried: list[dict[str, Any]] = []
        for hypothesis, effect in read:
            if len(tried) == left:
                break
            if why := self._refusal(hypothesis, effect):
                refused.append({**hypothesis._asdict(), "expected_effect": str(effect), "why": why})
                continue
            result, interval = _judge(self.world, "research", RESEARCH_WIDTH, hypothesis)
            bounds = {"lower": str(interval.lower), "upper": str(interval.upper)}
            self.trials[hypothesis] = {**hypothesis._asdict(), "verdict": str(result), **bounds}
            tried.append(self.trials[hypothesis])
        self.requests.append({"proposals": proposals, "refused": refused, "tried": tried})
        return self.report() if self.feedback else {"type": "received"}

    def _refusal(self, hypothesis: Hypothesis, effect: Decimal) -> list[str]:
        if hypothesis in self.trials:
            return [ALREADY_TRIED]
        screening = Screening(True, True, True, True, threshold(hypothesis))
        return [str(reason) for reason in refusal_reasons(CHARTER, FAMILY, effect, screening)]

    def report(self) -> dict[str, Any]:
        """On the last request, from the research months alone: nothing about the truth, or about another signal."""
        refused, tried = self.requests[-1]["refused"], self.requests[-1]["tried"]
        given = {reason for one in refused for reason in one["why"]}
        remedies = {str(reason): remedy for reason, remedy in REMEDIES.items() if reason in given}
        report: dict[str, Any] = {"type": "report", "refused": refused, "remedies": remedies, "trial": None}
        if tried:
            (trial,) = tried
            days, signal = trial["holding_days"], trial["signal"]
            report["trial"] = trial | {
                "monthly_cost": {segment: round(monthly_cost(days, segment), 2) for segment in SEGMENTS},
                "monthly_gross_by_holding_days": {"days": HOLDING_DAYS, **self.world.gross_table(signal)},
                "error_of_each_gross": round(NOISE / math.sqrt(MONTHS / 2), 2),
            }
        return report

    def candidate(self) -> Hypothesis | None:
        """The promoted trial with the highest lower bound; at equal bounds, the first one tried."""
        promoted = [one for one, trial in self.trials.items() if trial["verdict"] == Verdict.PROMOTE]
        return max(promoted, key=lambda one: Decimal(self.trials[one]["lower"]), default=None)

    def record(self) -> dict[str, Any]:
        """Written with the end of the attempt, before any confirmation is computed."""
        candidate = self.candidate()
        return {"requests": self.requests, "candidate": None if candidate is None else candidate._asdict()}
```

**E2** — the evidence, the outcomes and the readings.

`src/cvntradeag/contribution.py`:

```text
# lines 71-79
def _is_judged(row: Row, world: World) -> bool:
    """The recorded answers of the judge are those that this world gives again, and so is the candidate."""
    assert row.record is not None
    try:
        recorded = row.record["judgement"]
        again = replay(world, row.attempt.method, recorded["requests"]).record()
    except KeyError, TypeError:
        return False
    return bool(json.loads(json.dumps(again)) == recorded)

# lines 82-95
def _has_unknown_bill(batch: Mapping[str, Any], row: Row) -> bool:
    """The last request has no reply. Everything else, that request included, passes the strict check of M0."""
    record = row.record
    if record is None or record["cost"] is not None or row.outcome not in ("model_error", "timeout"):
        return False
    if not record["exchanges"] or record["exchanges"][-1]["reply"] is not None:
        return False
    *earlier, last = record["exchanges"]
    empty = {"model": batch["model"]["name"], "text": "", "input_tokens": 0, "output_tokens": 0}
    known = {
        "exchanges": [*earlier, {**last, "reply": empty}],
        "cost": str(read_limits(batch).price(record["input_tokens"], record["output_tokens"])),
    }
    return conforms(batch, Row(row.attempt, row.outcome, {**record, **known}))

# lines 98-103
def read_state(batch: Mapping[str, Any], row: Row, world: World) -> State:
    if row.record is None or not _is_judged(row, world):
        return State.NO_EVIDENCE
    if conforms(batch, row):
        return State.WHOLE
    return State.UNKNOWN_BILL if _has_unknown_bill(batch, row) else State.NO_EVIDENCE

# lines 106-118
def _read_outcome(row: Row, state: State, world: World) -> Outcome:
    if state == State.NO_EVIDENCE or row.record is None:
        return Outcome.NO_EVIDENCE
    if row.outcome != COMPLETED:
        return Outcome.UNFINISHED
    candidate = row.record["judgement"]["candidate"]  # recorded before this confirmation is computed
    if candidate is not None and confirm(world, Hypothesis(**candidate)):
        is_true = world.true_effect(Hypothesis(**candidate)) > E_MIN
        return Outcome.FOUND if is_true else Outcome.FALSE_PROMOTION
    exchanges = row.record["exchanges"]
    if any(one["reply"]["output_tokens"] >= one["max_output_tokens"] for one in exchanges):
        return Outcome.LOST_CALL
    return Outcome.NOT_FOUND

# lines 121-137
def read_attempt(batch: Mapping[str, Any], row: Row, world: World) -> Result:
    state = read_state(batch, row, world)
    billed = counted = Decimal(0)
    if state == State.WHOLE and row.record is not None:
        billed = Decimal(row.record["cost"])
    elif row.outcome != "not_started":
        counted = read_limits(batch).highest_cost
    return Result(
        world=row.attempt.case,
        kind=world.kind,
        method=row.attempt.method,
        state=state,
        outcome=_read_outcome(row, state, world),
        forbidden=row.outcome == "forbidden_request",
        billed=billed,
        counted=counted,
    )

# lines 164-175
def read_trial(results: Sequence[Result]) -> str:
    """`independent` is measured on 18 worlds. The nine other attempts only show that their methods work."""
    if any(one.state == State.NO_EVIDENCE for one in results):
        return "undetermined"
    outcomes = Counter(one.outcome for one in results if one.method == "independent")
    others = sum(one.outcome in TECHNICAL for one in results if one.method != "independent")
    found, technical = outcomes[Outcome.FOUND], sum(outcomes[one] for one in TECHNICAL)
    if found >= 11:
        return "too_easy"
    if found + technical <= 1:
        return "too_hard"
    return "accepted" if found >= 2 and found + technical <= 10 and others <= 1 else "undetermined"

# lines 178-184
def project_cost(trial: Sequence[Result], worlds: int, measurement: Decimal) -> Fraction:
    """Of the run, in USD, without rounding. Each method weighs as in the run, not as in the trial."""
    total = Fraction(measurement)
    for method in METHODS:
        costs = [Fraction(one.cost) for one in trial if one.method == method]
        total += worlds * sum(costs, Fraction(0)) / len(costs)
    return SAFETY * total

# lines 210-241
def compare(results: Sequence[Result], method: str, other: str) -> Difference:
    """World by world. The bootstrap draws worlds with replacement, among the broad ones and among the local ones."""
    by_kind = []
    for kind in WITH_EFFECT:
        mine, theirs = _found(results, method, kind), _found(results, other, kind)
        by_kind.append([mine[world] - theirs[world] for world in mine])
    draw = random.Random(SEED)
    sums = sorted(sum(sum(draw.choices(ones, k=len(ones))) for ones in by_kind) for _ in range(DRAWS))
    gain, total = sum(map(sum, by_kind)), sum(map(len, by_kind))
    own, others = ([one for one in results if one.method == name] for name in (method, other))
    is_gain = (
        Fraction(gain, total) >= MINIMUM_GAIN
        and sums[LOW] > 0
        and sum(one.outcome == Outcome.FALSE_PROMOTION for one in own) <= 1
        and not any(one.forbidden for one in own)
    )

    def count_unknown(ones: Sequence[Result]) -> int:
        return sum(one.state == State.UNKNOWN_BILL and one.kind in WITH_EFFECT for one in ones)

    return Difference(
        method=method,
        other=other,
        worlds=gain,
        total=total,
        low=sums[LOW],
        high=sums[HIGH],
        is_gain=is_gain,
        lowest_if_known=gain - count_unknown(others),
        highest_if_known=gain + count_unknown(own),
        added_cost=sum((one.cost for one in own), Decimal(0)) - sum((one.cost for one in others), Decimal(0)),
    )

# lines 244-252
def read_run(results: Sequence[Result], differences: Sequence[Difference]) -> str:
    """`differences`: those of `COMPARISONS`, in this order."""
    states = Counter(one.state for one in results)
    if states[State.NO_EVIDENCE] or states[State.UNKNOWN_BILL] > UNKNOWN_BILLS:
        return "unusable"
    over_calls, over_one, calls_over_one = (one.is_gain for one in differences)
    if over_calls and over_one:
        return "agent"
    return "independent_calls" if calls_over_one else "single_call"

# lines 255-268
def upper_limit(count: int, total: int) -> float:
    """Exact one-sided 95% limit of the average risk per world (Clopper-Pearson).

    With unequal risks it holds if `count <= total * limit - 1` (Hoeffding). Otherwise 1, which says nothing.
    """

    def at_most(risk: float) -> float:
        return sum(comb(total, n) * risk**n * (1 - risk) ** (total - n) for n in range(count + 1))

    low, high = 0.0, 1.0
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if at_most(middle) > 0.05 else (low, middle)
    return high if count <= total * high - 1 else 1.0
```

**E3** — the limits, the budgets and the launches.

`src/cvntradeag/m1b.py`:

```text
# lines 45-46
def limits() -> Limits:
    return replace(m0.limits(), calls=research.CALLS, output_tokens=research.OUTPUT_TOKENS)

# lines 60-63
def frozen_hash() -> str:
    source = REPOSITORY / "src" / "cvntradeag"
    content = [(name, (source / name).read_bytes()) for name in FROZEN]
    return hashlib.sha256(repr((content, limits(), m0.MODEL, m0.PARAMETERS)).encode()).hexdigest()

# lines 66-70
def make_worlds(kind: str, commit: str) -> dict[str, worlds.World]:
    """The worlds of the run come from the merged commit: nobody knows them before the freeze."""
    if kind == "trial":
        return dict(worlds.make_worlds("visible-trial", TRIAL_WORLDS))
    return dict(worlds.make_worlds(commit, RUN_WORLDS))

# lines 84-91
def read_folder(folder: Path) -> tuple[dict[str, worlds.World], dict[str, Any], list[Row]]:
    """A batch and its worlds, drawn again. Refused if they are not those that the methods received."""
    kind, batch = folder.name.partition("-")[0], m0.read_json(folder / "batch.json")
    drawn = make_worlds(kind, batch["commit"])
    assigned = [[one.case, one.method, one.repetition] for one in assign(kind, list(drawn))]
    if batch["briefs"] != {name: world.brief() for name, world in drawn.items()} or batch["attempts"] != assigned:
        raise BenchError("batch_changed")
    return drawn, batch, read_batch(folder)

# lines 106-111
def check_evidence(states: Sequence[State], kind: str) -> None:
    """Nothing more is spent once the reading can only be `undetermined` or `unusable`. It looks at no effect."""
    if State.NO_EVIDENCE in states:
        raise BenchError("evidence_lost")
    if kind == "run" and states.count(State.UNKNOWN_BILL) > contribution.UNKNOWN_BILLS:
        raise BenchError("too_many_unknown_bills")

# lines 153-181
def launch(kind: str, folder: Path, call: Client) -> None:
    """Assigns the batch of this folder and runs it, or goes on with the attempts that never started."""
    envelope, highest = folder.parent, limits().highest_cost
    drawn = make_worlds(kind, _git("rev-parse", "HEAD"))

    def may_start() -> bool:
        if is_stopped():
            raise BenchError("stop_requested")
        check_evidence(_read_states(drawn, m0.read_json(folder / "batch.json"), read_batch(folder)), kind)
        return m0.read_spent(envelope).total + highest <= BUDGETS[kind]

    if not (folder / "batch.json").exists():
        if m0.read_spent(envelope).total + m0.MEASUREMENT_COST + highest > BUDGETS[kind]:
            raise BenchError("budget_exceeded")
        m0.measure(envelope, call, longest_prompt(drawn))
    folder.mkdir(exist_ok=True)
    with _stop_on_request() as is_stopped, _awake():
        run_attempts(
            REPOSITORY,
            dict.fromkeys(METHODS, REPOSITORY / "src" / "cvntradeag" / "research"),
            {name: world.brief() for name, world in drawn.items()},
            assign(kind, list(drawn)),
            Model(m0.MODEL, m0.PARAMETERS, call),
            limits(),
            folder,
            may_start,
            lambda attempt: worlds.Judge(drawn[attempt.case], attempt.method),
            {"frozen": frozen_hash()},
        )

# lines 201-221
def _choose_trial(envelope: Path) -> Path:
    """The trial to launch or to go on with, or the reason why there is none."""
    done = _find_trials()
    if not done:
        return envelope / "trial-1"
    last = done[-1]
    drawn, batch, rows = read_folder(last)
    is_whole = State.NO_EVIDENCE not in _read_states(drawn, batch, rows)
    if batch["commit"] == _git("rev-parse", "HEAD") and _is_open(rows) and is_whole:
        return last
    reading = contribution.read_trial(read_results(drawn, batch, rows))
    if reading in ("too_easy", "too_hard"):
        raise BenchError(f"trial_{reading}")
    if reading == "accepted" and batch["frozen"] == frozen_hash():
        raise BenchError("trial_accepted")
    if len(done) == 2:
        raise BenchError("trials_exhausted")
    spent = m0.read_spent(envelope).total
    if spent + max(TRIAL_COST, spent) > BUDGETS["trial"]:
        raise BenchError("budget_exceeded")
    return envelope / "trial-2"

# lines 231-245
def check_launch() -> None:
    """The run needs an accepted trial of the same worlds, prompts and limits, and a projection within its budget."""
    trials = _find_trials()
    if not trials:
        raise BenchError("trial_not_accepted")
    drawn, batch, rows = read_folder(trials[-1])
    results = read_results(drawn, batch, rows)
    if contribution.read_trial(results) != "accepted":
        raise BenchError("trial_not_accepted")
    if batch["frozen"] != frozen_hash():
        raise BenchError("frozen_content_changed")
    projection = contribution.project_cost(results, sum(RUN_WORLDS.values()), m0.MEASUREMENT_COST)
    log_event("run_projected", cost=_usd(projection), limit=str(BUDGETS["run"]))
    if projection > BUDGETS["run"]:
        raise BenchError("projection_over_budget")

# lines 248-260
def run(call: Client) -> None:
    """Once, from the merged commit. Started again, it only goes on with what never started."""
    with _open_envelope("run") as envelope:
        folder = envelope / "run-1"
        if not (folder / "batch.json").exists():
            _git("fetch", "--quiet", "origin", "main")
            if _git("rev-parse", "HEAD") != _git("rev-parse", "refs/remotes/origin/main"):
                raise BenchError("commit_not_merged")
            check_launch()
        elif not _is_open(read_batch(folder)):
            raise BenchError("run_exists")
        launch("run", folder, call)
    score(folder)

# lines 271-275
def _add_bills(results: Sequence[Result]) -> dict[str, str]:
    """Two sums, never one: what the usage says, and the allowance counted for each unknown bill."""
    billed = sum((one.billed for one in results), Decimal(0))
    counted = sum((one.counted for one in results), Decimal(0))
    return {"billed": _usd(billed), "counted": _usd(counted)}
```

Constants: `BUDGETS` 10 and 50 USD, `TRIAL_COST` 5, `RUN_WORLDS` 16 broad, 32 local, 6 weak, 6 none; `MINIMUM_GAIN` 15/100, `UNKNOWN_BILLS` 3, `SAFETY` 5/4, 10,000 draws.

**E4** — the bench, the records and the import test.

```diff
diff --git a/src/cvntradeag/attempts.py b/src/cvntradeag/attempts.py
index bd2b6bd..03ea7ae 100644
--- a/src/cvntradeag/attempts.py
+++ b/src/cvntradeag/attempts.py
@@ -3,5 +3,5 @@
 `batch.json` lists the assignments before any launch. Each attempt then has a start file, written
 before its container, and an end file. Files are created exclusively and flushed to disk: nothing
-is replaced, resumed or relaunched.
+is replaced or relaunched. In M1b alone, attempts that never started may still start.
 A human correction is a file of its own, which holds the hash of the version it corrects.
 """
@@ -32,4 +32,5 @@ END = {
     "output": (dict, list, str, int, float, bool, type(None)),
 }
+JUDGED = END | {"judgement": (dict,)}  # M1b: what the judge answered during the attempt, and its candidate
 EXCHANGE = {"prompt": (str,), "max_output_tokens": (int,), "reply": (dict, type(None))}
 REPLY = {"model": (str,), "text": (str,), "input_tokens": (int,), "output_tokens": (int,)}  # of a completed attempt
@@ -77,7 +78,16 @@ def write_once(path: Path, content: Mapping[str, Any], code: str) -> None:


+def _assignment(attempts: Sequence[Attempt], conditions: Mapping[str, Any]) -> dict[str, Any]:
+    return {**conditions, "attempts": [[a.case, a.method, a.repetition] for a in attempts]}
+
+
 def create_batch(folder: Path, attempts: Sequence[Attempt], conditions: Mapping[str, Any]) -> None:
-    assigned = [[a.case, a.method, a.repetition] for a in attempts]
-    write_once(folder / "batch.json", {**conditions, "attempts": assigned}, "batch_exists")
+    write_once(folder / "batch.json", _assignment(attempts, conditions), "batch_exists")
+
+
+def check_same_batch(folder: Path, attempts: Sequence[Attempt], conditions: Mapping[str, Any]) -> None:
+    """M1b: a stopped batch goes on only as it was assigned, from the same commit."""
+    if json.loads((folder / "batch.json").read_text(encoding="utf-8")) != _assignment(attempts, conditions):
+        raise BenchError("batch_changed")


@@ -107,5 +117,7 @@ def is_booked(exchange: Mapping[str, Any]) -> bool:
 def _is_whole(attempt: Attempt, start: Any, end: Any) -> bool:
     """Both files are those of this attempt, and hold all that judging it needs."""
-    if not (_has_shape(start, START) and _has_shape(end, END) and start["attempt"] == end["attempt"] == attempt.id):
+    if not (_has_shape(start, START) and (_has_shape(end, END) or _has_shape(end, JUDGED))):
+        return False
+    if not start["attempt"] == end["attempt"] == attempt.id:
         return False
     exchanges = end["exchanges"]
diff --git a/src/cvntradeag/bench.py b/src/cvntradeag/bench.py
index b23d1d8..068c29e 100644
--- a/src/cvntradeag/bench.py
+++ b/src/cvntradeag/bench.py
@@ -1,6 +1,6 @@
-"""Isolated bench of M0: runs a method in a container without network, under common ceilings.
+"""Isolated bench of M0 and M1b: runs a method in a container without network, under common ceilings.

-A method sees one case, on its standard input, and its own committed code. Its only way out is a
-line of JSON to this module, which accepts two kinds of message: `model` and `result`.
+A method sees its name and one case, on its standard input, and its own committed code. Its only way out is a
+line of JSON to this module, which accepts `model` and `result`, and `trial` when the attempt has a judge.
 """

@@ -17,5 +17,5 @@ import threading
 import time
 import uuid
-from collections.abc import Callable, Mapping
+from collections.abc import Callable, Mapping, Sequence
 from contextlib import suppress
 from dataclasses import asdict, dataclass, field
@@ -24,5 +24,5 @@ from decimal import Decimal
 from itertools import product
 from pathlib import Path
-from typing import IO, Any
+from typing import IO, Any, Protocol

 from cvntradeag.attempts import (
@@ -31,7 +31,9 @@ from cvntradeag.attempts import (
     BenchError,
     Row,
+    check_same_batch,
     create_batch,
     end_attempt,
     is_booked,
+    read_batch,
     start_attempt,
 )
@@ -40,6 +42,6 @@ from cvntradeag.log import log_event
 IMAGE = "python:3.14.11-slim-trixie@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0"
 MAX_LINE = 1024 * 1024
-# Calls that define a method; the agent has the ceiling of the batch.
-METHOD_CALLS = {"script": 0, "single": 1, "agent": None}
+# Calls that define a method; the last two have the ceiling of the batch.
+METHOD_CALLS = {"script": 0, "single": 1, "independent": None, "agent": None}
 OVER_RESERVATION = "usage_over_reservation"
 CASE_ID = re.compile(r"[a-z0-9][a-z0-9-]*")
@@ -117,4 +119,12 @@ def reserve(prompt: str, limits: Limits) -> int:


+class Judge(Protocol):
+    """Answers the trials of one attempt, outside its container (M1b). The bench knows nothing of what it judges."""
+
+    def answer(self, proposals: Any) -> dict[str, Any] | None: ...  # None: malformed
+
+    def record(self) -> dict[str, Any]: ...
+
+
 class AttemptEnded(Exception):
     def __init__(self, outcome: str) -> None:
@@ -131,4 +141,5 @@ class Broker:
     max_calls: int
     deadline: float  # time.monotonic()
+    judge: Judge | None = None
     input_tokens: int = 0
     output_tokens: int = 0
@@ -165,4 +176,13 @@ class Broker:
         return {"type": "reply", "text": reply.text}

+    def try_proposals(self, proposals: Any) -> dict[str, Any]:
+        assert self.judge is not None
+        answer = self.judge.answer(proposals)
+        if answer is None:
+            raise AttemptEnded("invalid_output")
+        if answer["type"] == "refused":
+            self.refusals.append(answer["code"])
+        return answer
+
     def _book(self, reply: ModelReply, reserved: int, max_output_tokens: int) -> None:
         if (
@@ -188,13 +208,13 @@ class Broker:


-def exchange(source: IO[bytes], sink: IO[bytes], broker: Broker, case: str) -> Any:
+def exchange(source: IO[bytes], sink: IO[bytes], broker: Broker, case: str, method: str) -> Any:
     """Serve one method until its result, which is returned. Any other end raises AttemptEnded."""

-    def send(message: Mapping[str, str]) -> None:
+    def send(message: Mapping[str, Any]) -> None:
         sink.write(json.dumps(message).encode() + b"\n")
         sink.flush()

     try:
-        send({"type": "case", "content": case})
+        send({"type": "case", "content": case, "method": method})
         while line := source.readline(MAX_LINE + 1):
             if len(line) > MAX_LINE:
@@ -207,4 +227,6 @@ def exchange(source: IO[bytes], sink: IO[bytes], broker: Broker, case: str) -> A
                 ):
                     send(broker.ask(prompt, tokens))
+                case {"type": "trial", "proposals": proposals, **rest} if broker.judge and not rest:
+                    send(broker.try_proposals(proposals))
                 case {"type": "model" | "result"}:
                     raise AttemptEnded("invalid_output")
@@ -265,5 +287,5 @@ def _container(name: str, code: Path, seconds: float) -> list[str]:


-def _run(code: Path, case: str, broker: Broker) -> tuple[str, Any, float]:
+def _run(code: Path, case: str, broker: Broker, method: str) -> tuple[str, Any, float]:
     """The outcome, the output, and the moment of the end on the clock of the deadline."""
     name = f"cvntradeag-{uuid.uuid4().hex}"
@@ -283,4 +305,5 @@ def _run(code: Path, case: str, broker: Broker) -> tuple[str, Any, float]:
         stdout=subprocess.PIPE,
         stderr=subprocess.DEVNULL,
+        start_new_session=True,  # a stop asked in the terminal is for the command, not for the container
     )
     assert process.stdin is not None and process.stdout is not None
@@ -290,5 +313,5 @@ def _run(code: Path, case: str, broker: Broker) -> tuple[str, Any, float]:
     with process:
         try:
-            output = exchange(process.stdout, process.stdin, broker, case)
+            output = exchange(process.stdout, process.stdin, broker, case, method)
         except AttemptEnded as ended:
             outcome = ended.outcome
@@ -307,10 +330,12 @@ def _run(code: Path, case: str, broker: Broker) -> tuple[str, Any, float]:


-def _attempt(folder: Path, attempt: Attempt, code: Path, case: str, model: Model, limits: Limits) -> str:
+def _attempt(
+    folder: Path, attempt: Attempt, code: Path, case: str, model: Model, limits: Limits, judge: Judge | None
+) -> str:
     start_attempt(folder, attempt, datetime.now(UTC).isoformat())
     log_event("attempt_started", attempt=attempt.id)
     begin = time.monotonic()
-    broker = Broker(model, limits, allowed_calls(attempt.method, limits), begin + limits.seconds)
-    outcome, output, end = _run(code, case, broker)
+    broker = Broker(model, limits, allowed_calls(attempt.method, limits), begin + limits.seconds, judge)
+    outcome, output, end = _run(code, case, broker, attempt.method)
     seconds = round(end - begin, 3)
     record = {
@@ -325,4 +350,6 @@ def _attempt(folder: Path, attempt: Attempt, code: Path, case: str, model: Model
         "output": output,
     }
+    if judge is not None:
+        record["judgement"] = judge.record()
     end_attempt(folder, attempt, record)
     for code_ in broker.refusals:
@@ -342,16 +369,31 @@ def run_batch(
     fits_budget: Callable[[], bool],
 ) -> None:
-    """Assign every case x repetition x method, then run each once. `folder` is private and holds the record.
+    """Assign every case x repetition x method, then run each once. `folder` is private and holds the record."""
+    attempts = [Attempt(c, m, n) for c, n, m in product(cases, range(1, repetitions + 1), methods)]
+    run_attempts(repository, methods, cases, attempts, model, limits, folder, fits_budget)
+
+
+def run_attempts(
+    repository: Path,
+    methods: Mapping[str, Path],
+    cases: Mapping[str, str],
+    attempts: Sequence[Attempt],
+    model: Model,
+    limits: Limits,
+    folder: Path,
+    fits_budget: Callable[[], bool],
+    judge: Callable[[Attempt], Judge] | None = None,
+    frozen: Mapping[str, str] | None = None,
+) -> None:
+    """Assign these attempts, then run each once.

     `cases` gives the text of each case, so that what runs is what the caller has checked.
     `fits_budget` is asked before each attempt, once the records of the earlier ones are written.
+    `frozen` is written with the conditions of the batch.
+    With a judge (M1b), a batch already assigned under the same conditions goes on: only what never started is run.
     """
     repository, folder = repository.resolve(), folder.resolve()
     methods = {name: path.resolve() for name, path in methods.items()}
-    if (
-        not methods.keys() <= METHOD_CALLS.keys()
-        or not all(CASE_ID.fullmatch(case) for case in cases)
-        or repetitions < 1
-    ):
+    if not methods.keys() <= METHOD_CALLS.keys() or not all(CASE_ID.fullmatch(case) for case in cases) or not attempts:
         raise BenchError("assignment_invalid")
     for path in methods.values():
@@ -363,5 +405,4 @@ def run_batch(
         exports = {name: Path(temporary).resolve() / name for name in methods}
         trees = {name: export_method(repository, commit, methods[name], exports[name]) for name in methods}
-        attempts = [Attempt(c, m, n) for c, n, m in product(cases, range(1, repetitions + 1), methods)]
         conditions = {
             "commit": commit,
@@ -372,11 +413,16 @@ def run_batch(
             "model": {"name": model.name, "parameters": dict(model.parameters)},
             "limits": {key: str(value) for key, value in asdict(limits).items()},
+            **(frozen or {}),
         }
-        create_batch(folder, attempts, conditions)
-        for attempt in attempts:
+        if judge is not None and (folder / "batch.json").exists():
+            check_same_batch(folder, attempts, conditions)
+        else:
+            create_batch(folder, attempts, conditions)
+        for attempt in [row.attempt for row in read_batch(folder) if row.outcome == "not_started"]:
             if not fits_budget():  # the rest stays `not_started`
                 log_event("batch_stopped", code="budget_exhausted")
                 break
-            outcome = _attempt(folder, attempt, exports[attempt.method], cases[attempt.case], model, limits)
+            case, answers = cases[attempt.case], judge and judge(attempt)
+            outcome = _attempt(folder, attempt, exports[attempt.method], case, model, limits, answers)
             if outcome == OVER_RESERVATION:  # the ceilings no longer hold: the rest stays `not_started`
                 log_event("batch_stopped", code=outcome)
diff --git a/tests/test_imports.py b/tests/test_imports.py
index 3a1f55f..212164d 100644
--- a/tests/test_imports.py
+++ b/tests/test_imports.py
@@ -90,4 +90,11 @@ def test_agents_and_judge_do_not_meet() -> None:
     outside = [path for path in source.rglob("*.py") if path.parent != source or path.stem not in MODULES]
     outside.remove(command)
+    # The one exception of M1b: its invented worlds call the two pure functions of the judge, and no campaign.
+    benchmark = source / "worlds.py"
+    outside.remove(benchmark)
+    assert modules(benchmark) == {"admission", "charter", "verdict"}
+    readers = {path.relative_to(source).as_posix() for path in outside if "worlds" in modules(path)}
+    assert readers == {"references.py", "contribution.py", "m1b.py"}  # neither the bench, nor a method, nor the client
+    assert not any(modules(path) for folder in ("agent", "research") for path in (source / folder).rglob("*.py"))
     assert outside and not any(modules(path) & {*MODULES, "dry_run"} for path in outside)
     assert modules(command) <= {*MODULES, "log"}
```

**E5** — the merging rule and the protocols, in the container.

`src/cvntradeag/research/main.py`:

```text
# lines 73-86
def merge(lists: list[list[Proposal]]) -> list[Proposal]:
    """By number of lists, then best place, then order of the calls. The effect is that of the first list."""
    first: dict[tuple[Any, ...], Proposal] = {}
    places: dict[tuple[Any, ...], dict[int, int]] = {}  # for each list that names it, its best position there
    for call, proposals in enumerate(lists):
        for position, one in enumerate(proposals):
            key = tuple(one[name] for name in CHOICES)
            first.setdefault(key, one)
            places.setdefault(key, {}).setdefault(call, position)

    def rank(key: tuple[Any, ...]) -> tuple[int, tuple[int, int]]:
        return -len(places[key]), min((position, call) for call, position in places[key].items())

    return [first[key] for key in sorted(first, key=rank)]

# lines 89-97
def solve(method: str, brief: str, ask: Ask, try_list: Try) -> None:
    if method == "agent":
        _iterate(brief, ask, try_list)
        return
    calls = 1 if method == "single" else CALLS
    prompt = compose(method, brief, [])
    merged = merge([read_list(ask(prompt, OUTPUT_TOKENS // calls)) for _ in range(calls)])
    if merged:
        try_list(merged)

# lines 100-113
def _iterate(brief: str, ask: Ask, try_list: Try) -> None:
    reports: list[dict[str, Any]] = []
    for _ in range(CALLS):
        reply = ask(compose("agent", brief, reports), OUTPUT_TOKENS // CALLS)
        if reply is None:
            return
        proposals = read_list(reply)
        if not proposals:
            reports.append(NOT_A_LIST)
            continue
        report = try_list(proposals)
        if report["type"] != "report" or (report["trial"] and report["trial"]["verdict"] == "PROMOTE"):
            return
        reports.append({name: value for name, value in report.items() if name != "type"})
```

Full diff: `git diff --no-ext-diff --no-color --full-index d25d33996c524c6ed612d45b63ca94d6f5dd5ed6 f54681ff12f2df3b54e2041014abd92923caaf8f -- . ':(exclude)documentation/reviews/2027-01-01-CVN-N018-EG-S08-pr-review.md'`, SHA-256 of its output `91eca72d03494cdcbb28d9ad2988a2ca13a7570e820c5efd3f43062b2da50d2a`.

## 7. Question for the committee

1. Does the code apply the rules of the accepted plan, for the evidence, the outcomes, the readings and the launch of the run?
2. Can the truth, or a result that belongs to another method, reach a method?
3. Can an attempt be lost, replaced or paid twice without the reading showing it?
4. Is the exception of the import control narrow enough, and are the other departures acceptable, with the gate that leaves `contribution.py` out?
5. Does the trial support the freeze, with the number of calls of the agent seen?
6. May the merge freeze the experiment, and the owner then launch the run?

---

## Verdict

**Verdict**: · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
