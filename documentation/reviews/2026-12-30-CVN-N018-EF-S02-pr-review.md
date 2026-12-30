# PR review — `CVN-N018-EF-S02` — PR #18 — One frozen run on the hidden batch

**Story**: `CVN-N018-EF-S02` · **PR**: #18 · **Plan**: `documentation/reviews/2026-12-30-CVN-N018-EF-S02-hidden-files-plan.md`, revision 4 · **Date**: 2026-12-30 · **Revision**: 2 (differential) · **Size**: 351 lines, ~4,900 tokens
**Reviewed base**: `372455dc2ab0187b212ff2c03e3808cb3024c92f` · **Reviewed content**: commit `df3a2e9d896b6734b99e0b13a56cd01d58924f03`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change invalidates the evidence and needs a new review.
>
> **Size.** Just above the budget of a differential revision: P1 asked for the existing code that writes and reads the traces (E3, E4, E6).

**Previous reviews**

- **Plan**: `00b976f2` (`meeting#297`, revision 2, `REJECTED`), `1112dff6` (`meeting#298`, revision 3, `REJECTED`), `2dbb9c51` (`meeting#299`, revision 4, `PASSED`).
- **PR, revision 1**: `2b512e25` (`meeting#300`), `INCONCLUSIVE`, one missing proof, P1. Reviewed head `ee8e60e49527bcf148fea747762294491ad49b94`, content `5f5eeb1b56173a7daa80bebbd31d27b0d9b9d96b`, dossier digest `5d97f82e3660066735bcc294b1ece554d46124ec5b904e365557c39b35ea6111`. Its answers to questions 1 and 2 were yes; to question 3, yes subject to P1. Its excerpts are called `r1-E1` to `r1-E7` here.

| Finding of `2b512e25` | Treatment |
|---|---|
| **P1** — nothing shows that the trace of a failed attempt with a known cost is checked | **It was not checked: a defect, now corrected** (§3, E1, E2). The annex of the report had reproduced it |
| Recommendation — §2 did not name all sensitive paths | **Corrected** (§2) |
| Recommendation — keep the computed reading apart from an invalidation for a leak | Kept for the second PR, as the plan says (§3.3, §3.5) |

**The hidden run has not taken place.** The author has read no hidden case and no answer.

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EF-S02.md` | +2/−2 | low | Records |
| `src/cvntradeag/attempts.py` | +2/−2 | control | `is_booked` loses its underscore: the bench uses it too |
| `src/cvntradeag/bench.py` | +23/−5 | critical | E1, E4 |
| `src/cvntradeag/rates.py` | +6/−2 | critical | E2 |
| `tests/conftest.py` | +3/−0 | low | Reads `batch.json` |
| `tests/controls/test_bench_isolation.py` | +14/−1 | control | §3; one test added, one completed |
| `tests/test_m0.py` | +62/−0 | control | §3, E5; one test added |

**Maintenance delta**: `production +31/−9 | tests +79/−1 | docs +2/−2 | files +0/−0 | dependencies +0/−0`

**Whole PR**, without this dossier: 21 files changed, 1358 insertions(+), 333 deletions(-).

**Unchanged**: the agent (same git tree as at the base, `99434df50e75577795b8c0ab69057ab2429200f3`), `m0.py`, `answers.py`, the client, the examples, the budget, the thresholds, the order of the readings, the denominator of 72 attempts.

## 2. Sensitive paths touched

In this revision: `src/cvntradeag/` and `tests/controls/`. In the whole PR, by the policy of G5: also `.claude/settings.json` (two deny rules added, none removed), `CLAUDE.md`, `Makefile`, `scripts/tests/test_settings.py` and `documentation/process/COMMITTEE_CONTEXT.md`. Revision 1 named the first only.

## 3. Treatment of P1

**The defect.** Revision 1 gave a failed attempt its grade before any comparison with `batch.json`. Only the duration of a timeout justified an exception; the code skipped every check. A failure with an incoherent cost could then leave a favourable reading.

**The rule now** (E1, E2). Every attempt with a known cost is compared with its batch, whatever its outcome:

- number of calls, model, reserved and billed tokens of each call, ceilings of the attempt;
- each call has its complete reply;
- the totals of tokens and the cost are those of the calls;
- the duration, except for a timeout, which the bench stops just after its deadline.

One difference gives `trace_not_conforming`, and the result is `unusable`. A failure whose trace conforms scores 0, stays in the denominator and keeps the reading, as §3.5 of the plan says.

**The two failures that are not compared** are unusable already and keep their own name: an unknown cost, and `usage_over_reservation`, whose trace breaks its reservation by definition.

**The producer** (E3). A cost is known only if every call returned a complete reply from the right model. An excess of usage raises before the deadline is looked at, and its name wins over `timeout`.

**The cases of the annex**, now in one test that goes from the record files to the reading (`test_a_failure_keeps_the_reading_only_if_its_trace_conforms`, E5):

| Failure | Before | Now |
|---|---|---|
| Method error, no call, cost 0 | reading kept | reading kept |
| Method error, no call, cost 0.01 USD | **reading kept** | `unusable` |
| Timeout past the limit, no call, cost 0 | reading kept | reading kept |
| Timeout past the limit, no call, cost 0.01 USD | **reading kept** | `unusable` |
| Timeout past the limit, unknown cost | `unusable` | `unusable` |
| Excess of usage, alone or at a timeout | `unusable` | `unusable` |

The same test tries eleven contradictions, each on a method error and on a timeout, and a method error past the limit: 23 traces, all `unusable`.

**Real traces, from real containers**: a forbidden request without any call and a timeout after a paid call both conform (`test_an_order_is_refused_before_any_call`, `test_a_real_timeout_after_a_paid_call_conforms`). An excess of usage that comes back after the deadline keeps its name (`test_a_late_excess_of_usage_keeps_its_name`, which existed).

## 4. Tests and evidence

**Local run on the reviewed content** (macOS, Docker Desktop, Python 3.14.11): 330 code tests, container tests included; 122 script tests (one skipped locally), lint, `mypy --strict` and the pre-commit hooks pass.

**CI on the reviewed content** (`ubuntu-24.04`): `qa` passes with 330 code tests, container tests included; `repo-hygiene` passes with 122 script tests, none skipped (run 52804962900). `guardrails` fails on G3 and G5 only: they wait for the evidence block of this review.

**Broken rules are detected.** 11 changes that each break one rule of this revision were tried in temporary clones with the whole suite, on the reviewed source: failures not compared, duration accepted for any failure, duration refused for a timeout, shape of the replies, totals, cost, model, the two names lost, the excess renamed `timeout`, the crash of §5. All are detected, and the intact clone passes. The 35 of revision 1 were not tried again.

**Review by CodeRabbit**: no defect found in this correction. Its only remark recalls that this `pr_review` is needed. The seven earlier findings are closed.

No test reads real market data, sealed data or the hidden batch, calls the network or needs a real key.

## 5. Points to judge

| # | Point | Reason and effect |
|---|---|---|
| 1 | **A second defect, found by the new container test and corrected here** (E4). If a reply came back after the method had been stopped, closing its input raised `BrokenPipeError`: the command ended, and the attempts left were never started | It is older than this PR and outside P1, but it could waste a batch that serves once. The real client ends a late call itself, so only a reply on the edge of the deadline was concerned. The attempt is now recorded and the batch goes on; the test runs two such attempts in a row |
| 2 | The duration of a timeout has no upper limit | A limit would need a margin that nothing measures, and a wrong one would make the result unusable. The duration changes neither the score, 0, nor the cost |
| 3 | The name of a failure is not checked against its trace: a file saying `method_error` instead of `invalid_output` is accepted | Both score 0 with the same consequence. The program alone writes these files, once |
| 4 | `bench.py` has 426 lines, for a review threshold of 400 | The comparison with the batch stays beside the limits that it checks |

The other departures of revision 1 are unchanged; its point 2 is replaced by §3.

## 6. Critical excerpts

**E1** — the comparison of a trace with its batch; `is_booked` checks the shape of a reply and its output reservation — `src/cvntradeag/bench.py`, lines 400–426:

```text
def conforms(batch: Mapping[str, Any], row: Row) -> bool:
    """A trace, whatever its outcome, respects the conditions of its batch, and its totals are those of its calls.

    The duration of a timeout may pass the limit: the bench stops an attempt just after its deadline.
    """
    record, attempt = row.record, row.attempt
    if record is None or record["cost"] is None:
        return False
    limits = read_limits(batch)
    late = record["seconds"] > limits.seconds and row.outcome != "timeout"
    if late or record["calls"] > allowed_calls(attempt.method, limits):
        return False
    sent = received = 0
    for exchange in record["exchanges"]:
        reply, reserved = exchange["reply"], reserve(exchange["prompt"], limits)
        if (
            not is_booked(exchange)
            or reply["model"] != batch["model"]["name"]
            or reply["input_tokens"] > reserved
            or sent + reserved > limits.input_tokens
            or received + exchange["max_output_tokens"] > limits.output_tokens
        ):
            return False
        sent += reply["input_tokens"]
        received += reply["output_tokens"]
    totals = (record["input_tokens"], record["output_tokens"], Decimal(record["cost"]))
    return totals == (sent, received, limits.price(sent, received))
```

`src/cvntradeag/attempts.py`, lines 96–104:

```text
def is_booked(exchange: Mapping[str, Any]) -> bool:
    """The bench accepts this reply for this reservation; otherwise it would have ended the attempt."""
    reply, reserved = exchange["reply"], exchange["max_output_tokens"]
    return (
        _has_shape(reply, REPLY)
        and reserved > 0
        and reply["input_tokens"] >= 0
        and 0 <= reply["output_tokens"] <= reserved
    )
```

**E2** — the grade of an attempt, and the condition that comes first in the reading — `src/cvntradeag/rates.py`, lines 22–22, 39–49, 99–100, 108–109:

```text
BREAKS_ITS_BATCH = {NOT_CONFORMING, OVER_RESERVATION}

[…]

def _grade_row(batch: Mapping[str, Any], row: Row, entry: Mapping[str, Any]) -> Grade:
    """Conformity, then status, then answer: a failed attempt has none, whatever it wrote before."""
    failed = row.outcome != COMPLETED
    # Such a failure makes the result unusable under its own name.
    if row.record is None or (failed and (row.record["cost"] is None or row.outcome == OVER_RESERVATION)):
        return Grade(row, entry["class"], row.outcome)
    if not conforms(batch, row):
        return Grade(row, entry["class"], NOT_CONFORMING)
    if failed:
        return Grade(row, entry["class"], row.outcome)
    ids = statement_ids(batch["briefs"][row.attempt.case])

[…]

def _has_known_cost(one: Grade) -> bool:
    return one.row.record is not None and one.row.record["cost"] is not None

[…]

    if any(one.status in BREAKS_ITS_BATCH or not _has_known_cost(one) for one in grades):
        return "unusable"
```

**E3** — the producer: the cost of an attempt, the excess of usage — `src/cvntradeag/bench.py`, lines 158–162, 167–187:

```text
        try:
            reply = self.model.client(request)
        except ModelError:
            self.cost_known = False
            raise AttemptEnded("model_error") from None

[…]

    def _book(self, reply: ModelReply, reserved: int, max_output_tokens: int) -> None:
        if (
            reply.input_tokens is None
            or reply.output_tokens is None
            or min(reply.input_tokens, reply.output_tokens) < 0
        ):
            self.cost_known = False
            raise AttemptEnded("model_error")
        self.input_tokens += reply.input_tokens
        self.output_tokens += reply.output_tokens
        if reply.model != self.model.name:
            self.cost_known = False  # the prices of the batch are not those of another model
            raise AttemptEnded("model_mismatch")
        if reply.input_tokens > reserved or reply.output_tokens > max_output_tokens:
            raise AttemptEnded(OVER_RESERVATION)

    def cost(self) -> str | None:
        """None when a usage or its price is unknown: an unknown cost is never zero."""
        if not self.cost_known:
            return None
        return str(self.limits.price(self.input_tokens, self.output_tokens))
```

**E4** — the end of an attempt: closing the input, then the priority of an excess of usage over a timeout — `src/cvntradeag/bench.py`, lines 289–306:

```text
    outcome, output = COMPLETED, None
    with process:
        try:
            output = exchange(process.stdout, process.stdin, broker, case)
        except AttemptEnded as ended:
            outcome = ended.outcome
            if outcome == "method_error" and process.wait() == 125:  # docker's own failure, not the method's
                outcome = "container_error"
        finally:
            end = time.monotonic()
            timer.cancel()
            kill()
            with suppress(BrokenPipeError):  # a reply that the method did not live to read is still in the buffer
                process.stdin.close()
    # An excess of usage keeps its name, even late: it must stop the batch.
    if outcome != OVER_RESERVATION and (expired.is_set() or end >= broker.deadline):
        return "timeout", None, end
    return outcome, output, end
```

**E5** — the traces tried; `record` computes the totals and the cost of the calls, unless a value replaces them; `sent=22` passes its reservation by one token; the limit is 600 seconds — `tests/test_m0.py`, lines 120–138, 144–164, 170–178:

```text
FREE: dict[str, Any] = {"input_tokens": 0, "output_tokens": 0, "cost": "0"}
NO_REPLY = exchange() | {"reply": None}
NO_USAGE = exchange() | {"reply": exchange()["reply"] | {"input_tokens": None}}
FAILED: dict[str, Any] = {"outcome": "method_error"}
LATE: dict[str, Any] = {"outcome": "timeout", "seconds": 600.01}
# The calls of an attempt, and what its record says against them or against its batch.
CONTRADICTIONS: list[tuple[Any, dict[str, Any]]] = [
    ((), {"cost": "0.01"}),
    (TWO, {"cost": "0"}),
    (TWO, {"input_tokens": 19}),
    (TWO, {"output_tokens": 0}),
    ((), FREE | {"calls": 1, "exchanges": [NO_REPLY]}),
    ((), FREE | {"calls": 1, "exchanges": [NO_USAGE]}),
    ((exchange(model="another"),), {}),
    ((exchange(sent=22),), {}),
    ((exchange(reserved=99),), {}),
    ((exchange(), exchange(reserved=31_901)), {}),
    ([exchange()] * 5, {}),
]

[…]

        # A whole trace at a known cost: it scores 0 and the reading is given.
        (record(outcome="method_error"), "method_error", "sufficient"),
        (record(*TWO, outcome="invalid_output"), "invalid_output", "sufficient"),
        (record(**LATE), "timeout", "sufficient"),
        (record(*TWO, **LATE), "timeout", "sufficient"),
        # The same failures, when the trace contradicts itself or its batch.
        *(
            (record(*exchanges, **(kind | changes)), "trace_not_conforming", "unusable")
            for kind in (FAILED, LATE)
            for exchanges, changes in CONTRADICTIONS
        ),
        (record(outcome="method_error", seconds=600.01), "trace_not_conforming", "unusable"),
        # Unusable under their own name.
        (record(*TWO, **LATE, cost=None), "timeout", "unusable"),
        (record(exchange(sent=22), outcome="usage_over_reservation"), "usage_over_reservation", "unusable"),
        (
            record(exchange(sent=22), **LATE | {"outcome": "usage_over_reservation"}),
            "usage_over_reservation",
            "unusable",
        ),
    ],

[…]

    graded: list[rates.Grade] = []
    for case in ("example-7", "example-4", CASE):
        right = record(*TWO, output=as_text(perfect_answer(KEY[case])))
        write_batch(tmp_path / case, *[right] * 9, failure if case == CASE else right, case=case)
        batch = json.loads((tmp_path / case / "batch.json").read_text(encoding="utf-8"))
        graded += rates.grade(batch, read_batch(tmp_path / case), KEY)
    assert (graded[-1].status, graded[-1].valid, graded[-1].right) == (status, False, False)
    assert rates.rate(graded[-10:], lambda one: one.right) == Fraction(9, 10)
    assert rates.read_result(graded) == reading
```

**E6** — the reader of the files, unchanged: without its shape, a trace is lost, its cost unknown and the result `unusable` — `src/cvntradeag/attempts.py`, lines 107–123, 126–137:

```text
def _is_whole(attempt: Attempt, start: Any, end: Any) -> bool:
    """Both files are those of this attempt, and hold all that judging it needs."""
    if not (_has_shape(start, START) and _has_shape(end, END) and start["attempt"] == end["attempt"] == attempt.id):
        return False
    exchanges = end["exchanges"]
    if len(exchanges) != end["calls"] or not all(_has_shape(exchange, EXCHANGE) for exchange in exchanges):
        return False
    if end["outcome"] == COMPLETED:
        if not all(is_booked(exchange) for exchange in exchanges):
            return False
        replies = [exchange["reply"] for exchange in exchanges]
        if any(end[total] != sum(reply[total] for reply in replies) for total in ("input_tokens", "output_tokens")):
            return False
    numbers = [end["seconds"], end["input_tokens"], end["output_tokens"]]
    if end["cost"] is not None:
        numbers.append(Decimal(end["cost"]))
    return all(0 <= number < math.inf for number in numbers)

[…]

def _read(folder: Path, attempt: Attempt) -> Row:
    start, end = (folder / f"{attempt.id}.{part}.json" for part in ("start", "end"))
    if not start.exists():
        return Row(attempt, "trace_lost" if end.exists() else "not_started", None)
    if not end.exists():
        return Row(attempt, "interrupted", None)
    try:
        started, record = (json.loads(path.read_text(encoding="utf-8")) for path in (start, end))
        whole = _is_whole(attempt, started, record)
    except OSError, ValueError, ArithmeticError:  # the last one: a cost that is not a number
        whole = False
    return Row(attempt, record["outcome"], record) if whole else Row(attempt, "trace_lost", None)
```

Diff since revision 1: `git diff --no-ext-diff --no-color --full-index 5f5eeb1b56173a7daa80bebbd31d27b0d9b9d96b df3a2e9d896b6734b99e0b13a56cd01d58924f03 -- . ":(exclude)documentation/reviews/2026-12-30-CVN-N018-EF-S02-pr-review.md"`, SHA-256 of its output `4eeeb4a907a131d303506bbe8cc1709ee33d3a7d3ba709ecb8a18938c07a8d5a`. Whole PR: the same command from `372455dc2ab0187b212ff2c03e3808cb3024c92f`, `616f783768e8b20b4c7024607767f86c84fb98a09d7e71a635ff4dd80ea5e532`.

## 7. Question for the committee

1. Do E1, E2 and E6 close P1: can a failure with a known cost keep a reading if its trace is incomplete or contradicts its batch?
2. Do E3 to E5 treat an excess of usage at the same time as a timeout as an excess, and accept a real timeout?
3. Is the correction of point 1 of §5 sound, and does it leave the rest of the bench as reviewed?
4. May the PR be merged once `guardrails` passes with the evidence block, and the owner launch the run from the merged commit?

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
