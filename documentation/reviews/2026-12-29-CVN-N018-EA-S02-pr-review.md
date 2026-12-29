# PR review — `CVN-N018-EA-S02` — PR #16 — Isolated bench of the three methods, first code checks

**Story**: `CVN-N018-EA-S02` · **PR**: #16 · **Plan**: `documentation/reviews/2026-12-29-CVN-N018-EA-S02-isolated-bench-plan.md` · **Date**: 2026-12-29 · **Revision**: 3 (differential) · **Size**: 254 lines, ~3,700 tokens
**Reviewed base**: `a81f7a60026517d1b3718a9173d53985971c03d6` · **Reviewed content**: commit `e860ba4928172233d4f58a9e287e0827868d5288`. The two commits after it change this dossier only (the first one held an unfinished draft); the second is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change, a new commit, a merge from the base branch or a rebase invalidates the evidence and needs a new review. Contents and sizes follow "Size and evidence" in `documentation/process/STORY_WORKFLOW.md`.

**Previous reviews**

- **Plan**: `5fcbfc97` (`meeting#287`, revision 1, `REJECTED`), then `6a16ff18` (`meeting#288`, revision 2, `PASSED`).
- **PR, revision 1**: `20207292` (`meeting#289`), `REJECTED`. Reviewed head `89ef3ae9ed30c3fd59907fe5039db5c566ab73f4`, content `e0ce658dc28e4bb243744a32d491b3f6c34d4ac4`, dossier digest `08d4b14c3049b54d8098d34202525c3bd0e9656549267a2e4b5974abece2d6c2`. Excerpts called `r1-E1` to `r1-E11` here.
- **PR, revision 2**: `70919d26` (`meeting#290`), `REJECTED`, one remaining blocker. Reviewed head `4fc1c3f2e7a96ec10f537e50ad2447c316a3dbd7`, content `b877cad1956fcd1647b62481802b2f24c6becd28`, dossier digest `9c7b44df267dbbe837fc8d8f6b41ff8de7fb6e89d8091bb067d7158fc528979b`. Excerpts called `r2-E1` to `r2-E5` here.

Revisions 1 and 2 are this file at their reviewed heads.

| Finding of `70919d26` | Treatment |
|---|---|
| **B1**, remaining part — an exchange that the bench would have refused is read as part of a `completed` attempt | **Corrected** (E1, E3, E4). The three closing criteria are answered in §3 |
| O10 | Settled by `70919d26`; code and test unchanged |
| Recommendation: cite the positive test of an unknown cost | **Done**: E4 |
| Recommendation: size of the whole request and time left, with the first real client | Carried to `CVN-N018-EF-S01`. No change here |

## 1. What changed since revision 2

Four files, without this dossier. No file is added or deleted. All other content, and every assumption, is the content reviewed by `70919d26`: `bench.py`, the container, the broker, the policy, CI and the dependencies are unchanged.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `src/cvntradeag/attempts.py` | +13/−2 | critical | E1; closes the rest of B1 (`70919d26`) |
| `tests/test_attempts.py` | +30/−0 | critical | E3, E4; five cases and one positive test added, none removed |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +1/−0 | low | One obligation for the scoring of M0 (§3, limit) |
| `documentation/stories/CVN-N018-EA-S02.md` | +1/−1 | low | Record of session `70919d26` |

**Maintenance delta**: `production +13/−2 | tests +30/−0 | docs +2/−1 | files +0/−0 | dependencies +0/−0`

**Whole PR**, without this dossier: 38 files, +2135/−93.

## 2. Sensitive paths touched

- **`src/cvntradeag/attempts.py`**: the reading of a `completed` attempt becomes stricter. Nothing else changes: the writing, the other outcomes and the denominator are those of revision 2.

`tests/test_attempts.py` is not a sensitive path; it carries the proof of the change.

## 3. Conformance to the plan

Revisions 1 and 2, §3 stay valid. Closing criteria of `70919d26`:

| Criterion | Where | Proof |
|---|---|---|
| 1. Each exchange of a `completed` attempt: reservation above zero; no negative consumption; output within the reservation | E1, `_is_booked` | The same rules as the bench applies to the output (E2). Five cases in E3, one per counter-example plus a zero reservation with a zero output |
| 2. Otherwise `trace_lost`, row kept; identity, structure and sums still checked | E1 | E3 asserts the two rows of the batch in every case; the 28 cases of revision 2 are unchanged and pass |
| 3. Overrun and compensating consumptions tested; positive control at the exact limit; a recorded failure stays readable with its reason | E3, E4 | `test_a_whole_trace_keeps_its_outcome`: 2 tokens for 2 reserved stays `completed`; 2 tokens for 1 reserved, recorded as `usage_over_reservation`, keeps that outcome |

**Limit, stated so that it can be judged.** The reader checks a trace against itself and against its assignment. It does not compare it with the conditions of `batch.json`: name of the model, call right of the method, input reservation and ceilings, prices. The bench enforces these when it runs (`r1-E4`, `r2-E3`). No code scores a batch yet: the scoring comes with the methods, reads `batch.json` and must make this comparison before an attempt counts. The obligation is added to milestone M0 in `CLAUDE_CODE_SESSIONS.md`. As in revision 2, an attempt without an end file stays `interrupted`, a failure, whatever its start file holds.

## 4. Tests and evidence

**Local run on the reviewed content** (2026-12-29, macOS, Docker Desktop, Python 3.14.11): 99 code tests pass, none skipped (92 before, 7 added), of which the seven container tests; 121 script tests, lint, `mypy --strict`, the hygiene checks, the pin check, the audit and all pre-commit hooks pass.

**The new cases prove the defect.** Run against the `attempts.py` of revision 2, the five new cases fail and the 33 other tests of the file pass, the two positive controls included. Run against that of revision 1, 32 of the 33 defective traces fail; the other one, a missing `outcome`, was already refused.

**CI on the reviewed content** (`e860ba4`, run 52626700471, `ubuntu-24.04`): `qa` and `repo-hygiene` pass, with the same 99 tests, 7 of them in real containers, and the same 121 tests. `guardrails` (run 52626700482) fails on G3 and G5 only, on both sides, for lack of an evidence block. The CI of the next commit runs when it is pushed; the owner checks it before the merge.

**Review by CodeRabbit.** Fifth round, on `e860ba4`: no actionable comment.

**Rehearsal of the end state**, in a temporary clone, with a draft of this dossier and a made-up session id. Applicable and candidate evaluations agree in each case:

| Case | Both evaluations | Failing rules |
|---|---|---|
| Verdict filled, evidence block present | `PASS` | none |
| No evidence block | `FAIL` | G3, G5 |
| `bench.py` changed after the review | `FAIL` | G5 |

## 5. Departures from the plan

None new.

## 6. Critical excerpts

**E1** — the reading; the shapes `START`, `END`, `EXCHANGE` and `REPLY` are those of `r2-E1` — `src/cvntradeag/attempts.py`, lines 92–137:

```text
def _has_shape(data: Any, shape: Mapping[str, tuple[type, ...]]) -> bool:
    return type(data) is dict and data.keys() == shape.keys() and all(type(data[k]) in shape[k] for k in shape)


def _is_booked(exchange: Mapping[str, Any]) -> bool:
    """The bench accepts this reply for this reservation; otherwise it would have ended the attempt."""
    reply, reserved = exchange["reply"], exchange["max_output_tokens"]
    return (
        _has_shape(reply, REPLY)
        and reserved > 0
        and reply["input_tokens"] >= 0
        and 0 <= reply["output_tokens"] <= reserved
    )


def _is_whole(attempt: Attempt, start: Any, end: Any) -> bool:
    """Both files are those of this attempt, and hold all that judging it needs."""
    if not (_has_shape(start, START) and _has_shape(end, END) and start["attempt"] == end["attempt"] == attempt.id):
        return False
    exchanges = end["exchanges"]
    if len(exchanges) != end["calls"] or not all(_has_shape(exchange, EXCHANGE) for exchange in exchanges):
        return False
    if end["outcome"] == COMPLETED:
        if not all(_is_booked(exchange) for exchange in exchanges):
            return False
        replies = [exchange["reply"] for exchange in exchanges]
        if any(end[total] != sum(reply[total] for reply in replies) for total in ("input_tokens", "output_tokens")):
            return False
    numbers = [end["seconds"], end["input_tokens"], end["output_tokens"]]
    if end["cost"] is not None:
        numbers.append(Decimal(end["cost"]))
    return all(0 <= number < math.inf for number in numbers)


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

**E2** — what the bench accepts when it runs, unchanged since revision 1 — `src/cvntradeag/bench.py`, lines 135–149:

```text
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
            raise AttemptEnded("usage_over_reservation")
```

A request whose `max_output_tokens` is not above zero never reaches it (`r1-E3`).

**E3** — the defective traces — `tests/test_attempts.py`, lines 83–123:

```text
OTHER = ATTEMPTS[1].id
START = {"attempt": ATTEMPTS[0].id, "started_at": "t"}
END = {"attempt": ATTEMPTS[0].id, **RECORD}


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ({}, END),
        ([], END),
        (START | {"attempt": OTHER}, END),
        (START, END | {"attempt": OTHER}),
        (START, {"outcome": "completed"}),
        *((START, {k: v for k, v in END.items() if k != missing}) for missing in END),
        (START, END | {"calls": "1"}),
        (START, END | {"seconds": float("nan")}),
        (START, END | {"input_tokens": -1}),
        (START, END | {"cost": 0}),
        (START, END | {"cost": "unknown"}),
        (START, END | {"cost": "NaN"}),
        (START, END | {"exchanges": []}),
        (START, END | {"exchanges": [{}]}),
        *(
            (START, END | {"exchanges": [EXCHANGE | {"reply": lost}]})
            for lost in (None, {}, REPLY | {"input_tokens": None})
        ),
        *((START, END | {total: 1}) for total in ("input_tokens", "output_tokens")),  # not the sum of the replies
        # Sums that agree, over an exchange that the bench would have refused.
        (START, END | exchanged((1, 4, 2))),
        (START, END | exchanged((0, 4, 1))),
        (START, END | exchanged((0, 4, 0))),
        (START, END | exchanged((2, -1, 1), (2, 3, 1))),
        (START, END | exchanged((2, 4, -1), (2, 4, 2))),
    ],
)
def test_a_decodable_trace_without_its_evidence_is_lost(tmp_path: Path, start: object, end: object) -> None:
    create_batch(tmp_path, ATTEMPTS[:2], {})
    for part, content in (("start", start), ("end", end)):
        (tmp_path / f"{ATTEMPTS[0].id}.{part}.json").write_text(json.dumps(content), encoding="utf-8")
    rows = read_batch(tmp_path)
    assert [(row.attempt, row.outcome) for row in rows] == [(ATTEMPTS[0], "trace_lost"), (ATTEMPTS[1], "not_started")]
```

**E4** — the positive controls — `tests/test_attempts.py`, lines 59–80:

```text
def exchanged(*exchanges: tuple[int, int, int]) -> dict[str, Any]:
    """The fields of a record for these reservations, input tokens and output tokens. Its totals are right."""
    return {
        "calls": len(exchanges),
        "input_tokens": sum(tokens for _, tokens, _ in exchanges),
        "output_tokens": sum(tokens for _, _, tokens in exchanges),
        "exchanges": [
            {"prompt": "p", "max_output_tokens": reserved, "reply": REPLY | {"input_tokens": i, "output_tokens": o}}
            for reserved, i, o in exchanges
        ],
    }


@pytest.mark.parametrize(
    ("outcome", "exchanges"),
    [("completed", [(2, 4, 2), (1, 0, 0)]), ("usage_over_reservation", [(1, 4, 2)])],
)
def test_a_whole_trace_keeps_its_outcome(tmp_path: Path, outcome: str, exchanges: list[tuple[int, int, int]]) -> None:
    create_batch(tmp_path, ATTEMPTS[:1], {})
    start_attempt(tmp_path, ATTEMPTS[0], "t")
    end_attempt(tmp_path, ATTEMPTS[0], RECORD | {"outcome": outcome} | exchanged(*exchanges))
    assert outcomes(tmp_path) == [outcome]
```

The unknown cost, in `test_every_assigned_attempt_has_a_row`, whose first attempt is written with `RECORD | {"cost": None}` — `tests/test_attempts.py`, lines 43–45:

```text
    assert outcomes(tmp_path) == ["completed", "trace_lost", "interrupted", "not_started", "trace_lost"]
    record = read_batch(tmp_path)[0].record
    assert record is not None and record["cost"] is None  # unknown, and said to be
```

Diff since revision 2: `git diff --no-ext-diff --no-color --full-index b877cad1956fcd1647b62481802b2f24c6becd28 e860ba4928172233d4f58a9e287e0827868d5288 -- . ':(exclude)documentation/reviews/2026-12-29-CVN-N018-EA-S02-pr-review.md'`, SHA-256 of its output `a9159667f33c400a64ac68543f5845f00790dbd984e3fe37b03ffe31b5a07672`.
Full diff: the same command from `a81f7a60026517d1b3718a9173d53985971c03d6`, SHA-256 `9125dcfcf6bf8d944453fd9419500d7c5421a474835483ff38caa7232cee56cb`. This dossier is in neither.

## 7. Question for the committee

1. Do E1, E3 and E4 close the rest of B1, by the three closing criteria?
2. Is the limit of §3 acceptable for this PR, with the obligation carried to the scoring?
3. Does the correction leave the rest of revisions 1 and 2 valid?
4. May the PR be merged, once `guardrails` passes on both sides with the evidence block and the owner has checked the list for control files?

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
