# PR review — `CVN-N018-EA-S02` — PR #16 — Isolated bench of the three methods, first code checks

**Story**: `CVN-N018-EA-S02` · **PR**: #16 · **Plan**: `documentation/reviews/2026-12-29-CVN-N018-EA-S02-isolated-bench-plan.md` · **Date**: 2026-12-29 · **Revision**: 2 (differential) · **Size**: 305 lines, ~4,400 tokens
**Reviewed base**: `a81f7a60026517d1b3718a9173d53985971c03d6` · **Reviewed content**: commit `b877cad1956fcd1647b62481802b2f24c6becd28`. The next commit replaces this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change, a new commit, a merge from the base branch or a rebase invalidates the evidence and needs a new review. Contents and sizes follow "Size and evidence" in `documentation/process/STORY_WORKFLOW.md`; the token budget is slightly exceeded because `20207292` asked for an excerpt of unchanged code (E3).

**Previous reviews**

- **Plan**: `5fcbfc97` (`meeting#287`, revision 1, `REJECTED`), then `6a16ff18` (`meeting#288`, revision 2, `PASSED`).
- **PR, revision 1**: `20207292` (`meeting#289`, 2026-12-29), `REJECTED`, one blocker. Reviewed head `89ef3ae9ed30c3fd59907fe5039db5c566ab73f4`, reviewed content `e0ce658dc28e4bb243744a32d491b3f6c34d4ac4`, dossier digest `08d4b14c3049b54d8098d34202525c3bd0e9656549267a2e4b5974abece2d6c2`. Revision 1 is this file at the reviewed head; it holds the inventory of the 38 files and the excerpts E1 to E11, called `r1-E1` to `r1-E11` here.

| Finding of `20207292` | Treatment |
|---|---|
| **B1** — incomplete or mismatched traces are read as `completed` | **Corrected** (E1, E4). The four closing criteria are answered in §3 |
| **O10** — evidence of equal conditions missing from the dossier | **Added**: E3, the construction of the batch, and E5, the comparative test, with one new assertion |
| Recommendations on the first real client: size of the whole request, respect of the time left | For `CVN-N018-EF-S01`, which brings the client. No change here |
| Recommendation: keep the conclusions within M0 | Kept: this PR claims no gain of the agent |

## 1. What changed since revision 1

Four files, without this dossier. No file is added or deleted. All other content, and every assumption, is the content reviewed by `20207292`: `bench.py`, the container, the broker, the policy, CI and the dependencies are unchanged.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `src/cvntradeag/attempts.py` | +47/−6 | critical | E1; closes `20207292`-B1. The end file also names its attempt |
| `tests/test_attempts.py` | +58/−6 | critical | E4; one test added, 28 cases. Two earlier tests now write complete records; no assertion is removed |
| `tests/controls/test_bench_isolation.py` | +2/−0 | control | E5; one assertion added: same model and parameters for the four calls |
| `documentation/stories/CVN-N018-EA-S02.md` | +1/−1 | low | Record of session `20207292` |

**Maintenance delta**: `production +47/−6 | tests +60/−6 | docs +1/−1 | files +0/−0 | dependencies +0/−0`

**Whole PR**, without this dossier: 38 files, +2093/−93.

## 2. Sensitive paths touched

- **`src/cvntradeag/attempts.py`**: the reading becomes stricter. No outcome that was a failure becomes a success. The writing changes in one point: the end file carries the id of its attempt, so that a file under the wrong name is seen.
- **`tests/controls/test_bench_isolation.py`**: one assertion added, none removed.

## 3. Conformance to the plan

Revision 1, §3 stays valid. The rows below change:

| Obligation | Where | Proof |
|---|---|---|
| O11, closing criteria of B1 | | |
| — identity, indispensable fields, minimal structure | E1 | Both files name the attempt; exact keys and types; as many exchanges as calls; numbers finite and not negative; a `completed` attempt holds every reply, and its token totals are their sums |
| — a missing `cost` is not an unknown cost | E1, E4 | Key missing: `trace_lost`. Key present and `null`: the row keeps its outcome and its unknown cost, which later scoring must take into account (A0013) |
| — `trace_lost`, with the row kept | E1, E4 | Each case also asserts the two rows of the batch |
| — tests of decodable but incomplete JSON | E4 | 28 cases |
| O10 same case, model, parameters and ceilings | E3, E5 | One `model`, one `limits` and one `texts[case]` serve every attempt of the batch; only `METHOD_CALLS` differs (0, 1, the ceiling of the batch) |

**Limit.** An attempt with a start file and no end file stays `interrupted`, whatever the start file holds: it is already a failure and stays in the denominator. The reader checks shape and consistency; it does not recompute the cost from the prices of the batch, nor detect a deliberate forgery of a private file.

## 4. Tests and evidence

**Local run on the reviewed content** (2026-12-29, macOS, Docker Desktop, Python 3.14.11): 92 code tests pass, none skipped (64 before, 28 added), of which the seven container tests; 121 script tests, lint, `mypy --strict`, the hygiene checks, the pin check, the audit and all pre-commit hooks pass.

**The new test proves the defect.** Run against the `attempts.py` of revision 1, 27 of its 28 cases fail; the other one, a missing `outcome`, was already refused. The other tests are the positive controls: complete records keep their outcome, and the seven container tests read back what the bench really writes, for the ends `completed`, `timeout`, `forbidden_request`, `method_error` and `model_mismatch`.

**CI on the reviewed content** (`b877cad`, run 52624725673, `ubuntu-24.04`): `qa` and `repo-hygiene` pass, with the same 92 tests, 7 of them in real containers, and the same 121 tests. `guardrails` (run 52624725696) fails on G3 and G5 only, on both sides, for lack of an evidence block. The CI of the next commit runs when it is pushed; the owner checks it before the merge.

**Review by CodeRabbit.** Third round, on the first correction of B1 (`35b06c3`): one comment, valid and corrected in `b877cad`. A `completed` record with an empty reply, or with token totals other than the sums of its replies, was still accepted; four cases were added, which fail on `35b06c3`. Fourth round, on `b877cad`: no actionable comment.

**Rehearsal of the end state**, in a temporary clone, with a draft of this dossier and a made-up session id. Applicable and candidate evaluations agree in each case:

| Case | Both evaluations | Failing rules |
|---|---|---|
| Verdict filled, evidence block present | `PASS` | none |
| No evidence block | `FAIL` | G3, G5 |
| `bench.py` changed after the review | `FAIL` | G5 |

## 5. Departures from the plan

None new. The plan (§3.3) lists the contents of the end file; the attempt id is added to them to close B1. The three differences of revision 1, §5 were accepted by `20207292`.

## 6. Critical excerpts

**E1** — the shape of a trace — `src/cvntradeag/attempts.py`, lines 17–33:

```text
COMPLETED = "completed"  # any other outcome is a failure
# The exact shape of the two files of an attempt. The cost is null when unknown: a missing key is another matter.
START = {"attempt": (str,), "started_at": (str,)}
END = {
    "attempt": (str,),
    "outcome": (str,),
    "seconds": (float,),
    "calls": (int,),
    "input_tokens": (int,),
    "output_tokens": (int,),
    "cost": (str, type(None)),
    "refusals": (list,),
    "exchanges": (list,),
    "output": (dict, list, str, int, float, bool, type(None)),
}
EXCHANGE = {"prompt": (str,), "max_output_tokens": (int,), "reply": (dict, type(None))}
REPLY = {"model": (str,), "text": (str,), "input_tokens": (int,), "output_tokens": (int,)}  # of a completed attempt
```

The reading — `src/cvntradeag/attempts.py`, lines 88–126:

```text
def end_attempt(folder: Path, attempt: Attempt, record: Mapping[str, Any]) -> None:
    _write_once(folder / f"{attempt.id}.end.json", {"attempt": attempt.id, **record}, "attempt_exists")


def _has_shape(data: Any, shape: Mapping[str, tuple[type, ...]]) -> bool:
    return type(data) is dict and data.keys() == shape.keys() and all(type(data[k]) in shape[k] for k in shape)


def _is_whole(attempt: Attempt, start: Any, end: Any) -> bool:
    """Both files are those of this attempt, and hold all that judging it needs."""
    if not (_has_shape(start, START) and _has_shape(end, END) and start["attempt"] == end["attempt"] == attempt.id):
        return False
    exchanges = end["exchanges"]
    if len(exchanges) != end["calls"] or not all(_has_shape(exchange, EXCHANGE) for exchange in exchanges):
        return False
    if end["outcome"] == COMPLETED:
        replies = [exchange["reply"] for exchange in exchanges]
        if not all(_has_shape(reply, REPLY) for reply in replies):
            return False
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

**E2** — what the bench writes, unchanged since revision 1 — `src/cvntradeag/bench.py`, lines 265–287:

```text
def _attempt(folder: Path, attempt: Attempt, code: Path, case: str, model: Model, limits: Limits) -> None:
    start_attempt(folder, attempt, datetime.now(UTC).isoformat())
    log_event("attempt_started", attempt=attempt.id)
    begin = time.monotonic()
    calls = METHOD_CALLS[attempt.method]
    broker = Broker(model, limits, limits.calls if calls is None else calls, begin + limits.seconds)
    outcome, output = _run(code, case, broker)
    seconds = round(time.monotonic() - begin, 3)
    record = {
        "outcome": outcome,
        "seconds": seconds,
        "calls": broker.calls,
        "input_tokens": broker.input_tokens,
        "output_tokens": broker.output_tokens,
        "cost": broker.cost(),
        "refusals": broker.refusals,
        "exchanges": broker.exchanges,
        "output": output,
    }
    end_attempt(folder, attempt, record)
    for code_ in broker.refusals:
        log_event("attempt_refused", attempt=attempt.id, code=code_)
    log_event("attempt_ended", attempt=attempt.id, outcome=outcome, seconds=seconds, calls=broker.calls)
```

**E3** — the batch, unchanged since revision 1 and missing from its dossier — `src/cvntradeag/bench.py`, lines 290–328:

```text
def run_batch(
    repository: Path,
    methods: Mapping[str, Path],
    cases: Mapping[str, Path],
    repetitions: int,
    model: Model,
    limits: Limits,
    folder: Path,
) -> None:
    """Assign every case x repetition x method, then run each once. `folder` is private and holds the record."""
    repository, folder = repository.resolve(), folder.resolve()
    methods = {name: path.resolve() for name, path in methods.items()}
    if (
        not methods.keys() <= METHOD_CALLS.keys()
        or not all(CASE_ID.fullmatch(case) for case in cases)
        or repetitions < 1
    ):
        raise BenchError("assignment_invalid")
    for path in methods.values():
        check_folders(repository, path, folder)
    texts = {name: path.read_bytes().decode() for name, path in cases.items()}
    if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode != 0:
        raise BenchError("image_unavailable")
    commit = _git(repository, "rev-parse", "HEAD").decode().strip()
    with tempfile.TemporaryDirectory() as temporary:
        exports = {name: Path(temporary).resolve() / name for name in methods}
        trees = {name: export_method(repository, commit, methods[name], exports[name]) for name in methods}
        attempts = [Attempt(c, m, n) for c, n, m in product(texts, range(1, repetitions + 1), methods)]
        conditions = {
            "commit": commit,
            "image": IMAGE,
            "methods": trees,
            "cases": {name: hashlib.sha256(text.encode()).hexdigest() for name, text in texts.items()},
            "model": {"name": model.name, "parameters": dict(model.parameters)},
            "limits": {key: str(value) for key, value in asdict(limits).items()},
        }
        create_batch(folder, attempts, conditions)
        for attempt in attempts:
            _attempt(folder, attempt, exports[attempt.method], texts[attempt.case], model, limits)
```

**E4** — the tests of the reading — `tests/test_attempts.py`, lines 59–93:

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
    ],
)
def test_a_decodable_trace_without_its_evidence_is_lost(tmp_path: Path, start: object, end: object) -> None:
    create_batch(tmp_path, ATTEMPTS[:2], {})
    for part, content in (("start", start), ("end", end)):
        (tmp_path / f"{ATTEMPTS[0].id}.{part}.json").write_text(json.dumps(content), encoding="utf-8")
    rows = read_batch(tmp_path)
    assert [(row.attempt, row.outcome) for row in rows] == [(ATTEMPTS[0], "trace_lost"), (ATTEMPTS[1], "not_started")]
```

Here `RECORD` is a complete record, and `END` is `RECORD` with the attempt id.

**E5** — the comparative test — `tests/controls/test_bench_isolation.py`, lines 40–60:

```text
def test_the_three_methods_get_the_same_case_and_their_own_calls(
    laboratory: Laboratory, launches: dict[str, set[str]], caplog: pytest.LogCaptureFixture
) -> None:
    """Positive control, equality, record before launch, and no content in the logs."""
    methods = {name: laboratory.method(name, "honest") for name in ("script", "single", "agent")}

    with caplog.at_level(logging.INFO):
        rows = laboratory.run(methods)
    assert [row.outcome for row in rows] == ["completed"] * 3
    for row, files in zip(rows, launches.values(), strict=True):
        assert {"batch.json", f"{row.attempt.id}.start.json"} <= files and f"{row.attempt.id}.end.json" not in files
    records = {row.attempt.method: row.record for row in rows if row.record}
    sha256 = hashlib.sha256(laboratory.case.read_bytes()).hexdigest()
    assert {record["output"]["sha256"] for record in records.values()} == {sha256}
    assert {name: record["calls"] for name, record in records.items()} == {"script": 0, "single": 1, "agent": 3}
    requests = laboratory.requests
    assert [(r.model, r.parameters) for r in requests] == [("stub-model", {"temperature": 0})] * 4
    assert records["agent"]["cost"] == "0.072" and records["script"]["seconds"] > 0
    assert "event=attempt_ended" in caplog.text and "SENTINEL" not in caplog.text
    batch = json.loads((laboratory.private / "batch.json").read_text(encoding="utf-8"))
    assert batch["cases"] == {"case-1": sha256} and set(batch["methods"]) == set(methods)
```

Diff since revision 1: `git diff --no-ext-diff --no-color --full-index e0ce658dc28e4bb243744a32d491b3f6c34d4ac4 b877cad1956fcd1647b62481802b2f24c6becd28 -- . ':(exclude)documentation/reviews/2026-12-29-CVN-N018-EA-S02-pr-review.md'`, SHA-256 of its output `31c5be5e657e13ba74e6adf9e210f1318aecc209fe0bcc6edc027d11bdc4bc06`.
Full diff: the same command from `a81f7a60026517d1b3718a9173d53985971c03d6`, SHA-256 `fbc5ed4ffb550ab3528511e1b0488dd171d0f102fae1374763926de45f37ee5c`. This dossier is in neither.

## 7. Question for the committee

1. Do E1 and E4 close B1, by its four closing criteria?
2. Do E3 and E5 establish equal conditions between the three methods (O10)?
3. Does the correction leave the rest of revision 1 valid, in particular the isolation and the denominator?
4. May the PR be merged, once `guardrails` passes on both sides with the evidence block and the owner has checked the list for control files?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-29 · **Committee session**: `70919d26` · **Meeting**: `meeting#290`

**Blockers**: B1 (remaining part), the reader checks the totals and not each exchange: a consumption above its reservation, or negative consumptions that compensate, can still be read as `completed`. O10 is settled.

**Owner decision**:

**Waiver**:
