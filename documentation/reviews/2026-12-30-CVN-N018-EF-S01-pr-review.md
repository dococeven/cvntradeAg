# PR review — `CVN-N018-EF-S01` — PR #17 — A refutable hypothesis from a brief

**Story**: `CVN-N018-EF-S01` · **PR**: #17 · **Plan**: `documentation/reviews/2026-12-30-CVN-N018-EF-S01-refutable-hypothesis-plan.md` · **Date**: 2026-12-30 · **Revision**: 2 (differential) · **Size**: 360 lines, ~5,100 tokens
**Reviewed base**: `d45244a6f1cb71b6ec0436ef031865b16c688be9` · **Reviewed content**: commit `4def0bf3699e29919611c352b8ca392acef66d0d`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change, a new commit, a merge from the base branch or a rebase invalidates the evidence and needs a new review. Contents and sizes follow "Size and evidence" in `documentation/process/STORY_WORKFLOW.md`.
>
> **Size.** Above the token budget of a differential revision: the review asked for existing code that revision 1 had not shown (E3, E4, E5).

**Previous reviews**

- **Plan**: `47e40c22` (`meeting#292`, `REJECTED`), `98e8a12a` (`meeting#293`, `PASSED`), `09b96107` (`meeting#294`, revision 4, `PASSED`).
- **PR, revision 1**: `2b5ebf42` (`meeting#295`), `REJECTED`, three blockers. Reviewed head `8a674fb38bf4888d965208db337f616eee141a1a`, content `5fdb14ab3ef53c9d2473c6283b57c32128486cb1`, dossier digest `519fe10ed0cd5e5dbf18548d35be56bc38bf9cfa54d1ebdd99d41a603ecdba92` by `scripts/guardrails.py`. The report quotes another digest for the text above the verdict, computed differently; its hashes of the whole dossier, of the review file and of the context are exact. Excerpts called `r1-E1` to `r1-E8` here.

| Finding of `2b5ebf42` | Treatment |
|---|---|
| **B1** — the stop rule does not use the form NFC of A6 | **Corrected** (E1) |
| **B2** — a successful reply could pass the key on | **Corrected** (E2): refused as `key_in_reply` |
| **B3** — a child process that cannot start is not a `ModelError` | **Corrected** (E2): `not_started` |
| Reserve 3 — numbers rounded before the comparison, confirmed as a defect | **Corrected** (E1, E3) |
| Reserve 1 — output tokens of each exchange | Already controlled: E4 |
| Reserve 2 — complete control of A5 | Already there: E3 |
| Reserve 4 — parameters sent to the provider | Already fixed by the host: E5 |
| Reserve 5 — host, correction files, cost | Owner's decision and A0009 amended (§5); pattern in §5; cost in §4 |

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `.coderabbit.yaml` | +2/−0 | control | Two lines: the exception of A0009 (§5) |
| `documentation/adr/A0009-public-repository-hygiene.md` | +4/−2 | control | §5 |
| `documentation/adr/index.md` | +1/−1 | low | Records the amendment |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | +1/−0 | low | Obligation: every method returns its answer as text |
| `documentation/process/COMMITTEE_CONTEXT.md` | +3/−3 | low | Version 6: the exception of A0009 |
| `documentation/stories/CVN-N018-EF-S01.md` | +4/−3 | low | Records |
| `observability/README.md` | +1/−1 | low | Two codes of `model_call_failed` |
| `src/cvntradeag/agent/main.py` | +31/−18 | critical | E1: B1, decimals |
| `src/cvntradeag/answers.py` | +14/−10 | critical | E3: decimals, A5 |
| `src/cvntradeag/client.py` | +6/−1 | critical | E2: B2, B3 |
| `src/cvntradeag/m0.py` | +10/−9 | critical | Reads an answer with `answers.parse`; E5 |
| `tests/conftest.py` | +7/−1 | control | Reads the key without rounding; `as_text` |
| `tests/test_agent.py` | +36/−5 | control | §3, B1 and decimals; two tests added |
| `tests/test_answers.py` | +9/−8 | control | Numbers written as decimals; a float is now invalid |
| `tests/test_client.py` | +19/−1 | control | §3, B2 and B3; one test and three cases added |
| `tests/test_m0.py` | +34/−9 | control | §3, decimals; one test added |

**Maintenance delta**: `production +63/−38 | tests +105/−24 | docs +14/−10 | files +0/−0 | dependencies +0/−0`

**Whole PR**, without this dossier: 42 files changed, 3204 insertions(+), 67 deletions(-).

**Unchanged**: the prompts (`instructions.md`, `conventions.md`), the bench, the records, the budget, the examples and their key, the hidden batch and its grid.

## 2. Sensitive paths touched

`src/cvntradeag/` (agent, score, client, commands), `.coderabbit.yaml` and `COMMITTEE_CONTEXT.md`. No control is removed. Two become stricter: a reply that holds the key is a failure, and a number that was read as a float is invalid for the score.

## 3. Treatment of the findings

**B1.** The agent compares benchmark names as A6 does: NFC, spaces, `casefold`. `test_agreement_is_that_of_the_conventions`: `Café` written in its two Unicode forms stops the loop at two calls; `Cafe` leads to a third.

**B2.** The host looks for the key in the decoded text and in the model name, the only two texts that leave the client. It ends the call before either is recorded or sent; the attempt fails, and its unknown cost counts for its maximum. The local server answers 200 with the key in each of them (`test_every_failure_is_a_model_error`); in a real container run, the key is in no record and no container command (`test_the_key_stays_out_of_containers_and_records`). **Limit**: a key that the provider would return encoded or cut into pieces is not recognised.

**B3.** `OSError` at the start of the child gives `ModelError`, without the path (`test_a_child_that_cannot_start_is_a_model_error`).

**Decimals.** The path of a number is now: text of the model → text returned by the agent → same text in the record → `Decimal` → comparison with exact bounds. No float is left on it, and a float is refused. The agent compares its two answers with the same precision. The result of a method is therefore the **text** of its answer. For the next methods, this is an obligation in `CLAUDE_CODE_SESSIONS.md`.

- E6 passes eight numbers through the files of a record; 5.4 is expected.
- The verification prompt shows the exact number too. An ordinary answer is laid out as before, so that no recorded prompt changes; when a float would round one of its numbers, the prompt holds the text of the answer itself (`test_the_verification_shows_the_exact_number`).
- A number as large as `1e999` is finite, as A5 requires: it is now valid, and wrong.

## 4. Tests and evidence

**Local run on the reviewed content** (macOS, Docker Desktop, Python 3.14.11): 247 code tests pass (228 before), none skipped, container tests included; 121 script tests, lint, `mypy --strict` and all pre-commit hooks pass.

**CI on the reviewed content**: `qa` and `repo-hygiene` pass (run 52779746822), with the same 247 and 121 tests. `guardrails` (run 52779746760) fails on G3 and G5 only, for lack of an evidence block.

**Broken rules are detected.** Nineteen rules were broken one at a time on the reviewed content. The twelve of revision 1 are all detected again. The seven others:

| Rule broken | Failing tests | Rule broken | Failing tests |
|---|---|---|---|
| No NFC in the agent (B1) | 1 | Host reads numbers as floats | 3 |
| Key accepted in a reply (B2) | 3 | Agent reads numbers as floats | 3 |
| Failed start not caught (B3) | 1 | Output above its reservation accepted | 1 |
| Rounded number shown to the verification | 2 | | |

**Qualification of the corrected agent, without a new paid run.** The owner accepted on 2026-12-30 a replay in place of a new run. The replies recorded in the 32 attempts were given again, offline, to the corrected agent:

| | Development run | Final run |
|---|---|---|
| Attempts replayed | 8 | 24 |
| Every prompt identical to the recorded one | 8 | 24 |
| Same number of calls | 8 | 24 |
| Same answer as the recorded one | 8 | 24 |
| Valid; right, with the corrected score | 8; 8 | 24; 24 |

- **What it shows**: on the recorded replies, the corrected agent asks the same questions and gives the same answers. The corrections change nothing in the observed runs.
- **What it does not show**: the behaviour on other replies, which rests on the tests, and any gain of the loop, as in revision 1. No new call was made to the model.
- The final run and its records are untouched; it remains the run of commit `fc2d29c`, launched once.

**Cost.** The provider's console, consulted on 2026-12-30 after the final run and reported by the owner, shows 1.88 USD spent in the dedicated workspace, with a monthly limit of 40 USD. The records hold 1.886644 USD. The console covers every call made with the key, the stopped measurement and the two diagnostic calls included. The difference is below one cent; the detailed report of the provider was not up to date, so the match to the cent is not confirmed. The 0.20 USD held for the stopped measurement stay counted in the budget.

**Review by CodeRabbit**: two rounds since revision 1. The first found that the verification prompt could show a rounded number: corrected (§3, decimals). Its other comment was withdrawn. The second, on the reviewed content, found nothing new.

## 5. Departures and decisions

- Departure 3 of revision 1 (Unicode) is removed by B1. Departures 1 and 2 stand.
- **New departure from the plan (§3.3)**: the agent changed after the final run, and it returns the text of its answer instead of a JSON object. Reason: B1 and the decimals. Evidence: the replay.
- **Host of the provider.** Decision of the owner, 2026-12-30: approved, strictly limited to this address as the constant destination of `client.py`. A0009, a draft ADR, is amended with its history, the index and the context:

  > One exception: the public address of the model provider, `api.anthropic.com`, as the constant destination in `client.py`. No other host is allowed by it.

  Its invariant 3 gains a check: a test asserts that `client.py` is the only file of `src/` that names it. `.coderabbit.yaml` states the same exception.
- **Pattern of the correction files**, in `policy.toml` since revision 1: `'\.(start|end)\.json$'` became `'\.(start|end|correction-[0-9]+)\.json$'`. The hygiene test refuses `x/case-1.agent.1.correction-2.json`.

## 6. Critical excerpts

**E1** — the agent: reading, agreement, loop — `src/cvntradeag/agent/main.py`, lines 86–92, 95–104, 107–136:

```text
def parse(text: str) -> tuple[Any, str]:
    """The JSON object of a reply, without a fence or a sentence around it, and its text. No number is rounded."""
    try:
        part = text[text.index("{") : text.rindex("}") + 1]
        return json.loads(part, parse_float=Decimal), part
    except ValueError, RecursionError, ArithmeticError:  # the last one: an exponent out of range
        return None, text

[…]

def graded(answer: dict[str, Any]) -> Any:
    """The parts that the conventions grade, in a form that can be compared."""
    issues = sorted((sorted(set(i["statements"])), sorted(set(i["missing"]))) for i in answer["issues"])
    hypothesis = answer["hypothesis"]
    if hypothesis is None:
        return issues, None
    values = [hypothesis[name]["value"] for name in NUMBERS]
    sources = [sorted(set(hypothesis[name]["sources"])) for name in TEXTS]
    benchmark = " ".join(unicodedata.normalize("NFC", hypothesis["benchmark"]["value"]).split()).casefold()
    return issues, (benchmark, values, sources)

[…]

def solve(brief: str, ask: Callable[[str], str | None]) -> str | None:
    """Draft, then verify until two successive valid answers agree. `ask` returns None when the bench refuses.

    The result is the text of the answer, as the model wrote it.
    """
    ids = {statement["id"] for statement in json.loads(brief)["brief"]}
    prompt = compose("Draft", brief)
    valid: dict[str, Any] | None = None
    result: str | None = None
    for _ in range(CALLS):
        reply = ask(prompt)
        if reply is None:
            break
        answer, text = parse(reply)
        errors = list_errors(answer, ids)
        if errors:
            result = reply if valid is None else result
            prompt = compose(
                "Repair", brief, ("Answer", reply), ("Errors", "\n".join(f"- {error}" for error in errors))
            )
            continue
        agreed = valid is not None and graded(valid) == graded(answer)
        valid, result = answer, text
        if agreed:
            break
        shown = json.dumps(answer, ensure_ascii=False, indent=1, default=float)
        if parse(shown)[0] != answer:  # a float has rounded a number
            shown = text
        prompt = compose("Verification", brief, ("Answer", shown))
    return result
```

**E2** — a call — `src/cvntradeag/client.py`, lines 42–69:

```text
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
    except OSError:
        raise _failure("not_started") from None
    if done.returncode != 0:
        raise _failure("connection")
    status, _, content = done.stdout.partition(b"\n")
    if status != b"200":
        raise _failure(f"http_{int(status)}")
    try:
        reply = _read(json.loads(content))
    except ValueError, KeyError, TypeError, AttributeError, RecursionError:
        raise _failure("unreadable") from None
    if key in reply.text or key in reply.model:  # both are recorded, and the text goes to the container
        raise _failure("key_in_reply")
    return reply
```

**E3** — the score: reading, the whole control of A5, the comparison — `src/cvntradeag/answers.py`, lines 18–23, 26–70, 82–92:

```text
def parse(text: Any) -> Any:
    """The answer that a method gave as a text. A number read as a float would be rounded before its comparison."""
    try:
        return json.loads(text, parse_float=Decimal) if type(text) is str else None
    except ValueError, RecursionError, ArithmeticError:  # the last one: an exponent out of range
        return None

[…]

def _has_keys(data: Any, *keys: str) -> bool:
    return type(data) is dict and data.keys() == set(keys)


def _is_text(value: Any) -> bool:
    return type(value) is str and bool(value.strip())


def _is_number(value: Any) -> bool:
    return type(value) in (int, Decimal)


def _are_names(values: Any, known: Collection[str]) -> bool:
    return type(values) is list and all(type(value) is str and value in known for value in values)


def _is_issue(issue: Any, ids: Collection[str]) -> bool:
    return (
        _has_keys(issue, "statements", "missing", "reason")
        and _are_names(issue["statements"], ids)
        and _are_names(issue["missing"], FIELDS)
        and _is_text(issue["reason"])
    )


def _is_field(name: str, field: Any, ids: Collection[str]) -> bool:
    if not (_has_keys(field, "value", "sources") and _are_names(field["sources"], ids)):
        return False
    return _is_number(field["value"]) if name in NUMBER_FIELDS else _is_text(field["value"])


def is_valid(answer: Any, ids: Collection[str]) -> bool:
    """A5, for an answer read by `parse`. `ids` are those of the statements of the brief."""
    if not _has_keys(answer, "decision", "issues", "hypothesis"):
        return False
    issues, hypothesis = answer["issues"], answer["hypothesis"]
    if type(issues) is not list or not all(_is_issue(issue, ids) for issue in issues):
        return False
    if answer["decision"] == "abstain":
        return hypothesis is None
    return (
        answer["decision"] == "hypothesis"
        and _has_keys(hypothesis, *FIELDS)
        and all(_is_field(name, field, ids) for name, field in hypothesis.items())
    )

[…]

def _fields_match(hypothesis: Mapping[str, Any], expected: Mapping[str, Any]) -> bool:
    lowest, highest = (expected["expected_effect"] + bound for bound in (-TOLERANCE, TOLERANCE))
    return (
        _name(hypothesis["benchmark"]["value"]) == _name(expected["benchmark"])
        and all(hypothesis[name]["value"] == expected[name] for name in ("horizon", "costs"))
        and lowest <= hypothesis["expected_effect"]["value"] <= highest  # exact; a difference would be rounded
        and all(
            set(expected[name]["required"]) <= set(hypothesis[name]["sources"]) <= set(expected[name]["allowed"])
            for name in TEXT_FIELDS
        )
    )
```

`test_form` gives 33 invalid answers, at least one per rule of A5, and 7 valid ones to the host and to the agent: absent or added key, wrong type, unknown identifier or field name, decision that does not agree with the hypothesis, empty text, number that is a text, a boolean, null or not finite.

**E4** — output tokens of each exchange, unchanged — `src/cvntradeag/attempts.py`, lines 96–104, 114–116:

```text
def _is_booked(exchange: Mapping[str, Any]) -> bool:
    """The bench accepts this reply for this reservation; otherwise it would have ended the attempt."""
    reply, reserved = exchange["reply"], exchange["max_output_tokens"]
    return (
        _has_shape(reply, REPLY)
        and reserved > 0
        and reply["input_tokens"] >= 0
        and 0 <= reply["output_tokens"] <= reserved
    )

[…]

    if end["outcome"] == COMPLETED:
        if not all(_is_booked(exchange) for exchange in exchanges):
            return False
```

A trace that fails is `trace_lost` and scores nothing. `test_a_decodable_trace_without_its_evidence_is_lost` holds the case of the report: 1 token reserved, 2 received.

**E5** — parameters, unchanged — `src/cvntradeag/m0.py`, lines 45:

```text
PARAMETERS = {"output_config": {"effort": "medium"}, "inference_geo": "global"}
```

`src/cvntradeag/bench.py`, lines 147, 195–198:

```text
        request = ModelRequest(self.model.name, self.model.parameters, prompt, max_output_tokens, left)

[…]

                case {"type": "model", "prompt": str(prompt), "max_output_tokens": int(tokens), **rest} if (
                    not rest and tokens > 0 and tokens is not True
                ):
                    send(broker.ask(prompt, tokens))
```

The container chooses the prompt and the output ceiling only; any other key ends the attempt as `invalid_output`. The parameters come from the constant.

**E6** — the exact comparison; `True` means that the answer scores — `tests/test_m0.py`, lines 130–137:

```text
        ("5.4500", True),
        ("5.4499999999999999", True),
        ("5.4500000000000001", False),
        ("5.45000000000000000000000000000000000000001", False),
        ("5.3500000000000001", True),
        ("5.3499999999999999", False),
        ("1e999", False),
        ("1e-9999999999999999999999", False),
```

Diff since revision 1: `git diff --no-ext-diff --no-color --full-index 5fdb14ab3ef53c9d2473c6283b57c32128486cb1 4def0bf3699e29919611c352b8ca392acef66d0d -- . ':(exclude)documentation/reviews/2026-12-30-CVN-N018-EF-S01-pr-review.md'`, SHA-256 of its output `be782f245d785580698365c09e7d5985eb845c99756e42a5868ce3238c7247bd`.
Full diff: the same command from `d45244a6f1cb71b6ec0436ef031865b16c688be9`, SHA-256 `a0d9bec752ec71156665a07e2b509f680cdfd1bea24a35993a8455803847111f`. This dossier is in neither.

## 7. Question for the committee

1. Do E1 and E2, with their tests, close B1, B2 and B3?
2. Do E1, E3 and E6 correct the comparison of numbers, without a change of A5 or A6?
3. Do E3, E4, E5 and §5 answer the reserves of evidence?
4. Is the replay a sufficient proof of non-regression for the corrected agent, as the owner accepted, before `CVN-N018-EF-S02`?
5. Do the corrections leave the rest of revision 1 valid, and may the PR be merged once `guardrails` passes with the evidence block?

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
