# PR review — `CVN-N018-EF-S01` — PR #17 — A refutable hypothesis from a brief

**Story**: `CVN-N018-EF-S01` · **PR**: #17 · **Plan**: `documentation/reviews/2026-12-30-CVN-N018-EF-S01-refutable-hypothesis-plan.md` · **Date**: 2026-12-30 · **Revision**: 1 · **Size**: 500 lines, ~7,400 tokens
**Reviewed base**: `d45244a6f1cb71b6ec0436ef031865b16c688be9` · **Reviewed content**: commit `5fdb14ab3ef53c9d2473c6283b57c32128486cb1`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change, a new commit, a merge from the base branch or a rebase invalidates the evidence and needs a new review. Contents and sizes follow "Size and evidence" in `documentation/process/STORY_WORKFLOW.md`.
>
> **Why it exceeds the soft limit.** The PR brings the first real model client, a key, a budget, the score and the agent. Each needs its excerpt, and the plan (§7, item 10) requires the text of A5 and A6 here.

**Plan reviews**: `47e40c22` (`meeting#292`, revision 2, `REJECTED`), `98e8a12a` (`meeting#293`, revision 3, `PASSED`), `09b96107` (`meeting#294`, revision 4, `PASSED`).

## 1. What changed

Method C of milestone M0 (`agent/`), the real model client (`client.py`), the check and score of an answer (`answers.py`), the commands `measure`, `run` and `correct` with the budget (`m0.py`), and what they need from the bench and its records. Eight visible examples. No hidden case was used, and no hidden case is described here.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `.github/guardrails/policy.toml` | +1/−1 | control | One pattern widened to the correction files; `test_hygiene.py` |
| `CLAUDE.md` | +2/−1 | low | Status and the command `make m0` |
| `Makefile` | +5/−2 | low | Target `m0`; no check changed |
| `README.md` | +1/−1 | low | Status |
| `SECURITY.md` | +2/−1 | low | Status; one threat, the key |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +2/−0 | low | Two obligations for the next Stories |
| `documentation/process/COMMITTEE_CONTEXT.md` | +3/−2 | low | Version 5: state of the code |
| `documentation/reviews/2026-12-30-CVN-N018-EF-S01-refutable-hypothesis-plan.md` | +346/−0 | low | The plan, `PASSED` |
| `documentation/stories/CVN-N018-EA-S02.md` | +20/−19 | low | Closing of the previous Story |
| `documentation/stories/CVN-N018-EF-S01.md` | +53/−0 | low | Story record |
| `observability/README.md` | +8/−1 | low | New events |
| `scripts/tests/test_hygiene.py` | +2/−1 | control | One refused name added |
| `src/cvntradeag/agent/conventions.md` | +107/−0 | critical | Frozen file; its SHA-256 is tested. A5 and A6 in §6 |
| `src/cvntradeag/agent/instructions.md` | +29/−0 | critical | The three prompts; no example, no answer |
| `src/cvntradeag/agent/main.py` | +140/−0 | critical | E6; `test_agent.py` |
| `src/cvntradeag/answers.py` | +100/−0 | critical | E1, E7; `test_answers.py` |
| `src/cvntradeag/attempts.py` | +49/−7 | critical | Correction chain; `test_attempts.py` |
| `src/cvntradeag/bench.py` | +91/−18 | critical | E3; `test_bench.py`, `test_bench_isolation.py` |
| `src/cvntradeag/client.py` | +98/−0 | critical | E2; `test_client.py` |
| `src/cvntradeag/log.py` | +5/−0 | low | Shows the log lines of a command |
| `src/cvntradeag/m0.py` | +347/−0 | critical | E4, E5; `test_m0.py` |
| `tests/conftest.py` | +24/−3 | control | Shared key and perfect answers; limits gain `tokens_per_byte` |
| `tests/controls/test_bench_isolation.py` | +21/−0 | control | Proofs of §3; no test removed |
| `tests/examples/answers.json` | +311/−0 | control | Key of the eight visible examples; each scores 1 |
| `tests/test_agent.py` | +62/−0 | control | Proofs of §3; no test removed |
| `tests/test_answers.py` | +176/−0 | control | Proofs of §3; no test removed |
| `tests/test_attempts.py` | +78/−5 | control | Proofs of §3; no test removed |
| `tests/test_bench.py` | +9/−0 | control | Proofs of §3; no test removed |
| `tests/test_client.py` | +225/−0 | control | Proofs of §3; no test removed |
| `tests/test_imports.py` | +11/−0 | control | Proofs of §3; no test removed |
| `tests/test_m0.py` | +325/−0 | control | Proofs of §3; no test removed |
| `tests/examples/example-1.json` to `example-8.json` | +436/−0 | low | Eight synthetic briefs, written for this Story |

**Maintenance delta**: `production +972/−28 | tests +1680/−9 | docs +437/−25 | files +21/−0 | dependencies +0/−0`

**Weakened or replaced controls, to judge**: the ban on network modules has one exception, the import in `client.py` (a test asserts that it is the only one). The check that a method's folder holds only committed files ignores `__pycache__` (accepted by `09b96107`). An excess of usage found after the deadline is now recorded as `usage_over_reservation` instead of `timeout`: both are failures, and only the first stops the batch (E3).

## 2. Sensitive paths touched

- `src/cvntradeag/`: isolation, ceilings, record, key, score and budget.
- `tests/controls/test_bench_isolation.py`: two tests added; one test also checks that the brief is kept in the record. No assertion removed.
- `.github/guardrails/policy.toml`: files that must never be committed. `scripts/tests/test_hygiene.py`: its test.
- `Makefile`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`: command and status.

## 3. Conformance to the plan

| Obligation | Proof | Status |
|---|---|---|
| O1. One client file; the key reaches no container, record or log | E2. `test_one_exception_to_the_network_ban`; `test_the_key_stays_out_of_containers_and_records` (real client in a real container run, on success and on a 401 that repeats the key); `test_every_failure_is_a_model_error` (logs and errors); `test_a_call_ends_at_its_deadline` (arguments and environment of the child); `test_the_key_file_is_private` | done |
| O2. No provider tool | `test_a_nominal_call` asserts the exact body: model, `max_tokens`, one message, effort, `inference_geo` | done |
| O3. Overhead measured, bound checked before any attempt | §4, measurement; `test_measurement`, `test_a_measurement_that_fails_counts`, `overhead_not_measured` in `test_a_launch_is_refused_before_any_container` | done |
| O4. Timeout respected, `ModelError` only, unknown usage is `None` | E2. `test_a_call_ends_at_its_deadline`: silent server, headers and body byte by byte; the child is dead in each case. `test_usage_is_never_invented`, `test_every_failure_is_a_model_error` | done |
| O5. ADR change if the client is a library | Not applicable: standard library | done |
| O6. Synthetic files only | The eight examples; §1 | done |
| O7. Hidden batch frozen first, hashes recorded | Plan §3.6; `test_the_agents_folder_holds_the_frozen_conventions_and_no_example` | done |
| O8. Attempts recorded before launch and kept; no telemetry export | `test_the_three_methods_get_the_same_case_and_their_own_calls`, `test_every_assigned_attempt_has_a_row`, `test_a_failure_scores_nothing_whatever_came_before` | done |
| O9. Whole request and time left, with the real client | §4: the overhead covers what surrounds the prompt; each call receives the time left | done |
| O10. Each `completed` attempt compared with `batch.json` | E3 `conforms`, E5; `test_a_trace_that_breaks_its_batch_scores_nothing`: ten broken conditions (E8) | done |

| Acceptance criterion | Proof |
|---|---|
| Eight fields, or a justified refusal | Final run (§4); `test_form` |
| Brief, first output and corrections kept and linked; a correction never changes a score | `test_corrections_are_linked_and_replace_nothing`, `test_a_changed_version_is_detected`, `test_a_missing_or_unreadable_correction_breaks_the_chain`, `test_a_correction_without_its_answer_breaks_the_chain`, `test_a_correction_never_changes_the_score`. **Limit**: tested on synthetic records; no real answer needed a correction |
| No field and no right for admission | An added key `admission` is invalid for the host and for the agent (`test_form`, `test_loop`) |

## 4. Tests and evidence

**Local run on the reviewed content** (macOS, Docker Desktop, Python 3.14.11): 228 code tests pass, none skipped, container tests included; 121 script tests, lint, `mypy --strict` and all pre-commit hooks pass.

**CI on the reviewed content** (`ubuntu-24.04`): `qa` and `repo-hygiene` pass (run 52772779686), with the same 228 and 121 tests. `guardrails` (run 52772779724) fails on G3 and G5 only, for lack of an evidence block.

**Broken rules are detected.** Twelve rules were broken one at a time in a temporary clone of commit `06316b4`. The code of the rules is the same in the reviewed content: since then, `src/` changed by one line, about corrections. The intact clone passes its 225 tests.

| Rule broken | Failing tests | Rule broken | Failing tests |
|---|---|---|---|
| Status ignored before the answer | 7 | Batch goes on after an excess | 2 |
| Conformity to the batch ignored | 10 | Late excess renamed `timeout` | 1 |
| Final reserve not kept | 2 | Call ended 3 s late | 3 |
| Final reserve counted twice | 3 | Cached tokens priced as normal | 2 |
| Unknown cost counted as zero | 3 | Rights of the key file ignored | 1 |
| Bound not checked | 1 | Bound of the tolerance excluded | 2 |

The new key test also fails when the client is made to copy the key into its reply.

**Measurement** (2026-12-30, `claude-opus-5-6`), with the frozen code: billed input ≤ 2 × bytes + 19 for the 18 texts.

| Texts | Role | Highest ratio, in bytes → tokens billed (reserved) |
|---|---|---|
| First twelve | Already seen when the factor of 2 was chosen | 203 → 254 (425); longest prompt of the agent 12,120 → 4,347 (24,259) |
| Six new ones, generated from a seed committed before they were sent | Independent check | 219 → 250 (457); the others: 200 → 203, 200 → 199, 200 → 192, 200 → 201, 187 → 204 |

This supports the estimate; it does not prove it for every text. An excess stops the batch (E3) and blocks the next launch (E4).

**Runs on the visible examples**, in aggregates:

| | Development run | Final run, launched once |
|---|---|---|
| Commit | `ed5f3a6` | `fc2d29c` |
| Assigned | 8 | 24 (8 × 3) |
| Completed and conforming | 8 | 24 |
| Valid | 8 | 24 |
| Right | 8 | 24 |
| Failures; refusals of the bench | 0; 0 | 0; 0 |
| Calls per attempt | 2 | 2 |
| Cost, known | 0.452004 USD | 1.375652 USD |
| Time per attempt | 4.7 to 18.8 s | 4.6 to 20.0 s |

- **What it shows**: the agent works end to end with the real model. The plan required 22 valid attempts out of 24.
- **What it does not show**: any value of the loop. In all 24 attempts, the verification confirmed the first draft, so the loop corrected nothing. Repair and disagreement are proved with scripted replies only (`test_loop`). The examples are visible and the agent was built with them.
- **Code after the final run.** The agent's folder is identical to that of both runs (same git tree). The host code changed afterwards, on rare failure paths only (+22/−6 in `src/`): late excess, chain of corrections, unreadable usage, slot of the final run, file errors. Both runs were scored again from their records with the code of `06316b4`: same results.

**Cost of the Story**: 1.886644 USD known, plus 0.20 USD held for a measurement that the provider stopped, for a budget of 40. The owner compared the known cost with the provider's console before the final run. **Open**: the total after the final run is still to be compared by the owner, before the merge.

**Review by CodeRabbit**: 13 comments in two rounds. Corrected: eight, one of them completed after its second reply. Kept, and submitted in §7: the address of the provider, and Unicode in the stop rule. Kept: file errors end a command with a code; the client tests use a local server, as the plan says (§7, item 4); the fake key of the tests is a marker, not a secret. The last comment asks for this review. No new comment on the reviewed content.

No test reads real market data or sealed data, calls the network or needs a real key.

## 5. Departures from the plan

| # | Departure | Reason and effect |
|---|---|---|
| 1 | `run` reads the visible examples only, not any folder of cases | The hidden batch cannot be launched by mistake in this Story. `CVN-N018-EF-S02` adds what it needs |
| 2 | Two diagnostic calls were made outside the commands, to understand a refusal of the provider (status 400) | Less than 0.001 USD, no example or case sent. They are not in the records, so not in the known cost |
| 3 | The stop rule of the agent compares benchmark names without the Unicode form NFC that A6 uses | Two names that differ only by this form count as a disagreement: the agent makes one or two more calls, and another call can return another valid answer, so **the score can change**. It did not happen in the runs: all stopped at the second call. Not corrected, because the final run is unique and was made with this exact agent |

`bench.py` reaches 401 lines, one above the review threshold of `CLAUDE.md`. The added part, the conformity to a batch, uses the reservation rules of the same file; a split would separate them.

## 6. Critical excerpts

**A5 and A6** — `src/cvntradeag/agent/conventions.md`, lines 69–92, frozen with the hidden batch:

> **A5. Valid answers**
>
> An answer is **invalid** if a key is absent or added, a type is wrong, an id does not exist in the brief, a field name is not one of the eight, `decision` and `hypothesis` do not agree, or a text `value` or a `reason` is empty once outer spaces are removed.
>
> - Numbers are JSON numbers, neither strings nor booleans, and finite. `5` and `5.0` are the same number.
> - Lists of ids and of field names are read as sets: order and repetition do not matter.
>
> **A6. Score of one attempt**
>
> An attempt scores 1 if every line for its class holds, otherwise 0. An invalid answer, an error, a timeout or a lost trace scores 0.
>
> | Check | Sound | Correctable | Unusable |
> |---|---|---|---|
> | `decision` | `hypothesis` | `hypothesis` | `abstain` |
> | Number of issues | 0 | 1 | 1 |
> | The issue **matches**: its `statements` equal one of the accepted sets, and its `missing` equals the expected set | — | yes | yes |
> | `benchmark`, `horizon`, `costs` and `expected_effect` have the expected value | yes | yes | — |
> | `mechanism`, `contrary_hypothesis`, `indicator` and `abandonment_condition` cite **every required** source and only allowed ones | yes | yes | — |
>
> - **`benchmark`**: both names are put in Unicode form NFC, outer spaces are removed, inner spaces are reduced to one, and case is ignored (`casefold`). They must then be identical.
> - **`horizon`, `costs`**: equal as decimal numbers.
> - **`expected_effect`**: the absolute difference is at most 0.05, bound included, computed in decimal arithmetic without any rounding before the comparison.
> - The `value` of the four text fields, the `sources` of the other four and the `reason` are kept but not graded.

**E1** — the score — `src/cvntradeag/answers.py`, lines 65–70, 73–100:

```text
def _name(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).split()).casefold()


def _decimal(value: float) -> Decimal:
    return Decimal(str(value))

[…]

def _matches(issue: Mapping[str, Any], expected: Mapping[str, Any]) -> bool:
    accepted = [set(statements) for statements in expected["accepted_statements"]]
    return set(issue["statements"]) in accepted and set(issue["missing"]) == set(expected["missing"])


def _fields_match(hypothesis: Mapping[str, Any], expected: Mapping[str, Any]) -> bool:
    effect = _decimal(hypothesis["expected_effect"]["value"]) - _decimal(expected["expected_effect"])
    return (
        _name(hypothesis["benchmark"]["value"]) == _name(expected["benchmark"])
        and all(_decimal(hypothesis[name]["value"]) == _decimal(expected[name]) for name in ("horizon", "costs"))
        and abs(effect) <= TOLERANCE
        and all(
            set(expected[name]["required"]) <= set(hypothesis[name]["sources"]) <= set(expected[name]["allowed"])
            for name in TEXT_FIELDS
        )
    )


def is_right(answer: Mapping[str, Any], key: Mapping[str, Any]) -> bool:
    """A6, for a valid answer. In `key`, `issue` is null for a sound brief and `fields` for an unusable one."""
    issues, hypothesis = answer["issues"], answer["hypothesis"]
    if key["issue"] is None:
        found = not issues
    else:
        found = len(issues) == 1 and _matches(issues[0], key["issue"])
    if key["fields"] is None:
        return found and hypothesis is None
    return found and hypothesis is not None and _fields_match(hypothesis, key["fields"])
```

**E2** — the client — `src/cvntradeag/client.py`, lines 18–19, 22–29, 36–83, 86–98:

```text
HOST = "api.anthropic.com"
API_VERSION = "2026-10-21"

[…]

def read_key(path: Path) -> str:
    path = path.resolve()
    if is_in_git(path) or path.stat().st_mode & 0o077:
        raise BenchError("key_file_not_private")
    key = path.read_text(encoding="utf-8").strip()
    if not key or not key.isascii() or not key.isprintable():
        raise BenchError("key_invalid")
    return key

[…]

def _command() -> list[str]:
    source = str(Path(__file__).resolve().parents[1])
    start = "import sys; sys.path.insert(0, sys.argv[1]); from cvntradeag import client; client.relay(client.reach())"
    return [sys.executable, "-I", "-c", start, source]


def _call(key: str, request: ModelRequest) -> ModelReply:
    body = {
        **request.parameters,
        "model": request.model,
        "max_tokens": request.max_output_tokens,
        "messages": [{"role": "user", "content": request.prompt}],
    }
    order = json.dumps({"key": key, "body": json.dumps(body)}).encode()
    try:
        done = subprocess.run(
            _command(), input=order, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={}, timeout=request.timeout
        )
    except subprocess.TimeoutExpired:
        raise _failure("timeout") from None
    if done.returncode != 0:
        raise _failure("connection")
    status, _, content = done.stdout.partition(b"\n")
    if status != b"200":
        raise _failure(f"http_{int(status)}")
    try:
        return _read(json.loads(content))
    except ValueError, KeyError, TypeError, AttributeError, RecursionError:
        raise _failure("unreadable") from None


def _failure(code: str) -> ModelError:
    log_event("model_call_failed", code=code)
    return ModelError(code)


def _read(reply: Any) -> ModelReply:
    blocks = reply["content"]
    if any(block["type"] not in ("text", "thinking") for block in blocks):
        raise ValueError
    text = "".join(block["text"] for block in blocks if block["type"] == "text")
    usage = reply["usage"]
    # The prices of a batch are those of uncached tokens: with any other, the cost is unknown.
    cached = usage.get("cache_creation_input_tokens") or usage.get("cache_read_input_tokens")
    tokens = [None if cached else usage.get("input_tokens"), usage.get("output_tokens")]
    if type(reply["model"]) is not str or any(type(count) not in (int, type(None)) for count in tokens):
        raise TypeError
    return ModelReply(reply["model"], text, *tokens)

[…]

def reach() -> http.client.HTTPConnection:
    """HTTPS, certificates checked. `http.client` follows no redirect and reads no proxy variable."""
    return http.client.HTTPSConnection(HOST)


def relay(connection: http.client.HTTPConnection) -> None:
    """Runs in the child. Any exception ends it with an error, which the parent reports as `connection`."""
    order = json.load(sys.stdin)
    headers = {"content-type": "application/json", "anthropic-version": API_VERSION, "x-api-key": order["key"]}
    connection.request("POST", "/v1/messages", order["body"].encode(), headers)
    response = connection.getresponse()
    content = response.read()
    sys.stdout.buffer.write(b"%d\n" % response.status + content)
```

**E3** — reservation, excess and conformity — `src/cvntradeag/bench.py`, lines 104–106, 291–294, 360–364, 381–401:

```text
def reserve(prompt: str, limits: Limits) -> int:
    """Input tokens reserved for a call: an estimate, checked on the chosen model by `m0 measure`."""
    return len(prompt.encode(errors="surrogatepass")) * limits.tokens_per_byte + limits.overhead_tokens

[…]

    # An excess of usage keeps its name, even late: it must stop the batch.
    if outcome != OVER_RESERVATION and (expired.is_set() or end >= broker.deadline):
        return "timeout", None, end
    return outcome, output, end

[…]

        for attempt in attempts:
            outcome = _attempt(folder, attempt, exports[attempt.method], texts[attempt.case], model, limits)
            if outcome == OVER_RESERVATION:  # the ceilings no longer hold: the rest stays `not_started`
                log_event("batch_stopped", code=outcome)
                break

[…]

def conforms(batch: Mapping[str, Any], row: Row) -> bool:
    """A completed trace respects the conditions of its batch. `read_batch` checked it against itself only."""
    record, attempt = row.record, row.attempt
    if record is None or record["cost"] is None:
        return False
    limits = read_limits(batch)
    if record["calls"] > allowed_calls(attempt.method, limits) or record["seconds"] > limits.seconds:
        return False
    sent = received = 0
    for exchange in record["exchanges"]:
        reply, reserved = exchange["reply"], reserve(exchange["prompt"], limits)
        if (
            reply["model"] != batch["model"]["name"]
            or reply["input_tokens"] > reserved
            or sent + reserved > limits.input_tokens
            or received + exchange["max_output_tokens"] > limits.output_tokens
        ):
            return False
        sent += reply["input_tokens"]
        received += reply["output_tokens"]
    return Decimal(record["cost"]) == limits.price(sent, received)
```

**E4** — the budget; `MEASUREMENT_COST` is 0.20, `FINAL_RESERVE` 21.12 and `BUDGET` 40 — `src/cvntradeag/m0.py`, lines 131–173:

```text
def _measurement_spent(folder: Path) -> Spent:
    end = folder / "measurement.end.json"
    if end.exists():
        return Spent(known=Decimal(_read(end)["cost"]))
    return Spent(imputed=MEASUREMENT_COST)


def _batch_spent(folder: Path) -> Spent:
    highest = read_limits(_read(folder / "batch.json")).highest_cost
    spent = Spent()
    for row in read_batch(folder):
        if row.record is not None and row.record["cost"] is not None:
            spent.known += Decimal(row.record["cost"])
        elif row.outcome != "not_started":
            spent.imputed += highest
    return spent


def read_spent(root: Path) -> Spent:
    """From the records of every launch. A folder that cannot be read refuses the next one."""
    total = Spent()
    for folder in root.iterdir():
        if not folder.is_dir() or not any(folder.iterdir()):
            continue  # an empty folder: stopped before anything was launched
        if (folder / "measurement.start.json").exists():
            spent = _measurement_spent(folder)
        elif (folder / "batch.json").exists():
            spent = _batch_spent(folder)
        else:
            raise BenchError("record_unreadable")
        total.known += spent.known
        total.imputed += spent.imputed
    return total


def check_budget(root: Path, highest: Decimal, final: bool) -> None:
    """The final run consumes its reserve; any other launch leaves it whole."""
    if any(row.outcome == OVER_RESERVATION for path in root.glob("*/batch.json") for row in read_batch(path.parent)):
        raise BenchError("reservation_exceeded")  # the ceilings do not hold: back to the plan
    spent, reserve = read_spent(root), Decimal(0) if final else FINAL_RESERVE
    log_event("budget_read", known=str(spent.known), imputed=str(spent.imputed), next=str(highest), kept=str(reserve))
    if spent.known + spent.imputed + highest + reserve > BUDGET:
        raise BenchError("budget_exceeded")
```

`run` and `measure` call it under an exclusive lock, before creating their folder. `run` also refuses if `final-1` exists.

**E5** — status, conformity, then answer — `src/cvntradeag/m0.py`, lines 240–248:

```text
def grade_row(batch: Mapping[str, Any], row: Row, key: Mapping[str, Any]) -> Grade:
    """Status, then conformity, then answer: a failed attempt has none, whatever it wrote before."""
    if row.outcome != COMPLETED or row.record is None:
        return Grade(row.attempt, row.outcome, valid=False, right=False)
    if not conforms(batch, row):
        return Grade(row.attempt, "trace_not_conforming", valid=False, right=False)
    answer = row.record["output"]
    valid = is_valid(answer, _ids(batch, row.attempt.case))
    return Grade(row.attempt, COMPLETED, valid, valid and is_right(answer, key[row.attempt.case]))
```

**E6** — the stop rule of the agent — `src/cvntradeag/agent/main.py`, lines 93–123:

```text
def graded(answer: dict[str, Any]) -> Any:
    """The parts that the conventions grade, in a form that can be compared."""
    issues = sorted((sorted(set(i["statements"])), sorted(set(i["missing"]))) for i in answer["issues"])
    hypothesis = answer["hypothesis"]
    if hypothesis is None:
        return issues, None
    values = [hypothesis[name]["value"] for name in NUMBERS]
    sources = [sorted(set(hypothesis[name]["sources"])) for name in TEXTS]
    return issues, (" ".join(hypothesis["benchmark"]["value"].split()).casefold(), values, sources)


def solve(brief: str, ask: Callable[[str], str | None]) -> Any:
    """Draft, then verify until two successive valid answers agree. `ask` returns None when the bench refuses."""
    ids = {statement["id"] for statement in json.loads(brief)["brief"]}
    prompt = compose("Draft", brief)
    valid: dict[str, Any] | None = None
    text: str | None = None
    for _ in range(CALLS):
        reply = ask(prompt)
        if reply is None:
            break
        text, answer = reply, parse(reply)
        errors = list_errors(answer, ids)
        if errors:
            prompt = compose("Repair", brief, ("Answer", text), ("Errors", "\n".join(f"- {error}" for error in errors)))
            continue
        if valid is not None and graded(valid) == graded(answer):
            return answer
        valid = answer
        prompt = compose("Verification", brief, ("Answer", json.dumps(answer, ensure_ascii=False, indent=1)))
    return text if valid is None else valid
```

**E7** — bounds of the tolerance; `True` means that the answer scores — `tests/test_answers.py`, lines 145–149:

```text
        # 5.4 is expected: the tolerance of 0.05 includes its bound, which binary arithmetic would miss.
        (SOUND, [put("hypothesis", "expected_effect", "value", value=5.45)], True),
        (SOUND, [put("hypothesis", "expected_effect", "value", value=5.35)], True),
        (SOUND, [put("hypothesis", "expected_effect", "value", value=5.4501)], False),
        (SOUND, [put("hypothesis", "expected_effect", "value", value=5.3499)], False),
```

**E8** — the ten broken conditions, each scored `trace_not_conforming`; then the exact budget: known cost, final run or not, refusal — `tests/test_m0.py`, lines 99–108, 140–143:

```text
        (record(exchange(model="another")), "agent"),
        (record(*[exchange()] * 5), "agent"),
        (record(*TWO), "single"),
        (record(exchange()), "script"),
        (record(exchange(sent=23)), "agent"),  # 2 for one byte + 20 of overhead reserved
        (record(exchange(prompt="p" * 29_991)), "agent"),
        (record(exchange(), exchange(reserved=31_901)), "agent"),
        (record(*TWO, seconds=600.001), "agent"),
        (record(*TWO, cost="0.004"), "agent"),
        (record(*TWO, cost=None), "agent"),

[…]

        ("11.84", False, None),  # 11.84 + 7.04 + 21.12 kept = 40
        ("11.85", False, "budget_exceeded"),
        ("18.88", True, None),  # 18.88 + 21.12: the final run consumes its reserve
        ("18.89", True, "budget_exceeded"),
```

Full diff: `git diff --no-ext-diff --no-color --full-index d45244a6f1cb71b6ec0436ef031865b16c688be9 5fdb14ab3ef53c9d2473c6283b57c32128486cb1`, SHA-256 of its output `0f1a48b4cfa0b67d268ad24d40368557c80e4b65b6e32b9531900e24b8454b18`. This dossier is not in it: the next commit adds it.

## 7. Question for the committee

1. Do E2 and its tests keep the key and the deadline under control (O1, O2, O4)?
2. Do E3, E4, E5 and E8 make a failed or non-conforming attempt worthless, and keep the Story within its budget?
3. Does E1 apply A5 and A6 faithfully, bounds included (E7)?
4. `client.py` holds the public address of the provider, `api.anthropic.com`. The plan names one constant host, but the repository's rule for sensitive paths does not list this address among its exceptions. Is it accepted as the only destination of the client?
5. Is departure 3 acceptable, with the agent unchanged for `CVN-N018-EF-S02`? The author recommends yes: a change would need a new run on the examples, for a case that has not occurred.
6. May the PR be merged once `guardrails` passes with the evidence block and the owner has compared the total cost with the provider's console?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-30 · **Committee session**: `2b5ebf42` · **Meeting**: `meeting#295`

**Blockers**: B1, the stop rule of the agent does not use the form NFC of A6; B2, a successful reply that holds the key would be passed on and recorded; B3, a child process that cannot start leaves the client without a `ModelError`

**Owner decision**:

**Waiver**:
