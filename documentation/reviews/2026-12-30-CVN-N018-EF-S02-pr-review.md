# PR review — `CVN-N018-EF-S02` — PR #18 — One frozen run on the hidden batch

**Story**: `CVN-N018-EF-S02` · **PR**: #18 · **Plan**: `documentation/reviews/2026-12-30-CVN-N018-EF-S02-hidden-files-plan.md`, revision 4 · **Date**: 2026-12-30 · **Revision**: 1 · **Size**: 430 lines, ~6,400 tokens
**Reviewed base**: `372455dc2ab0187b212ff2c03e3808cb3024c92f` · **Reviewed content**: commit `5f5eeb1b56173a7daa80bebbd31d27b0d9b9d96b`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change invalidates the evidence and needs a new review.
>
> **Size.** The code spends a batch that serves once and computes the reading of its result. The limit for a critical control applies: every rule that decides has its excerpt.

**Plan reviews**: `00b976f2` (`meeting#297`, revision 2, `REJECTED`), `1112dff6` (`meeting#298`, revision 3, `REJECTED`), `2dbb9c51` (`meeting#299`, revision 4, `PASSED`).

**The hidden run has not taken place.** This PR brings its code only. The author has read no hidden case and no answer. After the merge, the owner launches the run from the merged commit; a second PR, documents only, publishes the aggregates.

## 1. What changed

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `.claude/settings.json` | +2/−0 | control | Two deny rules added; `test_settings.py` |
| `CLAUDE.md` | +2/−2 | low | Commands and modules |
| `Makefile` | +1/−1 | low | Help text of the target `m0` |
| `documentation/process/COMMITTEE_CONTEXT.md` | +3/−2 | low | Version 7: state of the code |
| `documentation/reviews/2026-12-30-CVN-N018-EF-S02-hidden-files-plan.md` | +306/−0 | low | The plan, `PASSED` |
| `documentation/stories/CVN-N018-EF-S01.md` | +16/−15 | low | Closing of the previous Story |
| `documentation/stories/CVN-N018-EF-S02.md` | +49/−0 | low | Story record |
| `observability/README.md` | +4/−4 | low | Events |
| `scripts/tests/test_settings.py` | +12/−0 | control | The two rules |
| `src/cvntradeag/answers.py` | +67/−5 | critical | E5; the score is unchanged, its comparison of issues is now shared |
| `src/cvntradeag/bench.py` | +15/−8 | critical | E3; one check before each attempt; the text of a case instead of its path |
| `src/cvntradeag/m0.py` | +128/−132 | critical | E1 to E4 |
| `src/cvntradeag/rates.py` | +151/−0 | critical | E6 |
| `tests/conftest.py` | +4/−18 | control | `perfect_answer` moves to `answers.py` |
| `tests/test_agent.py` | +2/−1 | low | One import |
| `tests/test_answers.py` | +38/−10 | control | Key of a batch; the test of the systematic answers becomes E5 and `test_the_rules_that_do_not_read` |
| `tests/test_bench.py` | +10/−0 | control | One test added |
| `tests/test_m0.py` | +291/−127 | control | §3; tests of the removed commands removed (below) |
| `tests/test_rates.py` | +149/−0 | control | §3 |

**Maintenance delta**: `production +364/−146 | tests +506/−156 | docs +380/−23 | files +4/−0 | dependencies +0/−0`

**Removed, to judge**: the development run, `--final` and its reserve, and the command `measure`, as the plan says (§3.6). With them go their tests: the exact budget with a reserve, the series of launches, the refusal of a launch after an excess of usage (one run only is possible now, and an excess makes it unusable), and the case of an overhead not yet measured (it is a constant now). The line that said whether each attempt was right is removed too.

**Unchanged**: `src/cvntradeag/agent/` has the same git tree as at `372455d` (`99434df50e75577795b8c0ab69057ab2429200f3`); `attempts.py`, `client.py` and the examples have no diff.

## 2. Sensitive paths touched

`src/cvntradeag/` only. `.claude/settings.json` gains two deny rules and loses none.

## 3. Conformance to the plan

| Plan | Proof |
|---|---|
| §3.2, step 1. Frozen batch, exact set of files | E1; `test_a_file_changed_or_missing_is_refused`, `test_a_file_added_is_refused`, `test_the_frozen_hash_is_that_of_the_plan` |
| §3.2, step 2. The key can be used | E1, E5; `test_the_shape_of_a_key_is_checked` (19 broken entries), `test_a_frozen_batch_may_still_be_unusable` (the log stays empty) |
| §3.2, step 3. 24 cases, 7 per class (blocker B1) | E1; the same test: 23 and 25 cases, 9/9/6, 12/12/0 refused; 10/7/7 accepted |
| §3.2, steps 4, 5, 7. One run; an attempt can start (B2) | E2; `test_the_batch_serves_once`, `test_a_free_refusal_calls_no_model_and_writes_nothing`, `test_no_batch_is_assigned_if_no_attempt_could_start` |
| §3.2, step 6. Measurement, then assignment | E2, E4; `test_a_measurement_that_fails_counts_and_assigns_nothing` (a later launch is possible), `test_the_measurement_sends_visible_texts_within_its_cost` |
| §3.2. `score` on the right batch, without a call | E2; `test_the_score_refuses_the_cases_of_another_batch`, `test_the_agent_runs_on_a_frozen_batch` (same lines as the run) |
| §3.2. What runs is what was checked | E1, E2: each file is read once, and its checked text goes to the bench; `test_what_runs_is_what_was_checked` (Windows line endings; a file changed during the measurement) |
| §3.3. Records away from the assistant; results by class only | `HiddenRecordsRulesTest`; `root_not_protected` in `test_a_free_refusal_calls_no_model_and_writes_nothing`; `test_the_agent_runs_on_a_frozen_batch`: no text of a brief, answer or key in the log |
| §3.4. Rates of A7, unit, denominator, loop described apart | E6; `test_the_rates_of_a_table_computed_by_hand`, `test_the_unit_is_the_case`, `test_what_a_grade_holds`, `test_the_lines_that_are_shown` |
| §3.4. Two rules that do not read | `test_the_rules_that_do_not_read`; on the real key, E5 refuses the run if refusing everything scores |
| §3.5. One reading, not rounded (B4) | E6, E7; `test_one_reading_for_any_result`, `test_the_thresholds_are_compared_without_rounding` |
| §3.7. 20 USD, before each attempt | E3; `test_the_budget_is_exact`, `test_no_attempt_starts_beyond_the_budget`, `test_unknown_costs_count_for_their_maximum` |

Comparison with A7 of the frozen conventions, asked by the plan review: the seven rows of A7 are those of E6. `justified_abstention` equals the success of the unusable class, as A7 defines it ("Score 1"). An attempt never started counts in "Invalid or failed" and has its own line of outcome.

## 4. Tests and evidence

**Local run on the reviewed content** (macOS, Docker Desktop, Python 3.14.11): 299 code tests, container tests included; 122 script tests (one skipped locally, none in CI), lint, `mypy --strict` and all pre-commit hooks pass.

**CI on the reviewed content** (`ubuntu-24.04`): `qa` passes with 299 code tests, container tests included; `repo-hygiene` passes with 122 script tests, none skipped (run 52796931934). `guardrails` fails on G3 and G5 only: they wait for the evidence block of this review.

**Broken rules are detected.** 35 changes that each break one rule were tried in temporary clones, and the whole suite was run each time. The intact clone passes. The three on the name of the private folder, the line endings and the hashes of the files were tried on the reviewed content. The others were tried on `d2d6833` or just before: their rules have not changed since, but the code that reads the batch has. 34 were detected at once. One was not: a correctable case labelled `unusable`. A test was added, and it is now detected.

| Area | Rules broken, all detected |
|---|---|
| Batch and key | manifest hash, file hashes, extra file, shape of the key, class of the key, count of classes, count of cases, line endings changed after the check |
| Order and budget | any name for the private folder, only the given name checked, only the name of the folder it leads to checked, second run, attempt not reserved before paying, no check after the measurement, no measurement, bound not checked, limit of the budget excluded, unknown cost at zero, no check before an attempt, empty folder kept, score on another batch |
| Grade and reading | status or conformity ignored, mean over attempts, abstention not a false alarm, unknown cost or excess of usage readable, each of the three thresholds, draft not compared, extra issue or detection lost, draft taken from the last call or read otherwise than by the agent |

**Old records, new code.** The 24 recorded attempts of `CVN-N018-EF-S01`, on the visible examples, were scored again without any call: 24 right, 15 defects found out of 15, no extra issue, first draft right 24 times. Their answers were recorded as objects, before the rule that an answer is a text: as recorded, the new code finds them invalid, as it must; the figures above come from the text of the last reply.

**Review by CodeRabbit**: seven findings. Four are fixed: the name of the private folder (and, after a second remark, a link under another name), the case files read twice, a criterion of the Story, a docstring. Three are kept with their reason: the deny rules are not a technical barrier (departure D1 of the plan; a live check on a synthetic path shows that the Read tool of the assistant is refused), the size of the plan (point 6 below), and an invented name in a visible example. All threads are resolved.

No test reads real market data, sealed data or the hidden batch, calls the network or needs a real key.

## 5. Departures and points to judge

| # | Point | Reason and effect |
|---|---|---|
| 1 | The rates, the grade and the reading are in a new module, `rates.py`, with `tests/test_rates.py` | The plan allows it if `m0.py` would pass 400 lines. `m0.py` has 344 lines and `rates.py` 151 |
| 2 | A failed attempt is not compared with `batch.json`, only a completed one | A timeout ends a little after its limit and would always fail the comparison, while the plan keeps the reading for a failure with a complete trace and a known cost. The one failure that breaks a reservation, `usage_over_reservation`, makes the result unusable |
| 3 | A folder without `MANIFEST.sha256` ends with the code of a file error, not `batch_changed` | The path given is wrong; nothing is paid or used |
| 4 | `run` refuses, before anything else, a private folder that does not have the name protected by the deny rules (`root_not_protected`) | Not in the plan's table; found by CodeRabbit. The protection of §3.3 depended on the owner typing the right name. The name given and the name of the folder it leads to must both be the protected one, so a link is refused in both directions. D1 is unchanged: it stays a rule of access, not a technical barrier |
| 5 | The bench receives the text of each case instead of its path | A file read twice could differ, or lose its line endings, and the score would have refused the batch after the paid run |
| 6 | The plan is about 7,000 tokens for a budget of 5,000 | §12 and §13 trace the seven findings of two reviews; the text that the committee passed does not change |
| 7 | `bench.py` has 408 lines, for a review threshold of 400 | The check before each attempt |

The recommendation of `2dbb9c51` on the wording of §8 is not written in the plan, whose reviewed text does not change. The second PR applies §3.3: only a leak that may have affected the run makes the result `Unusable`.

## 6. Critical excerpts

**E1** — the frozen batch, its key and its classes; `CASES, CASES_PER_CLASS, REPETITIONS = 24, 7, 3`; `MANIFEST` is the hash of the plan — `src/cvntradeag/m0.py`, lines 216–248:

```text
def _read_files(cases: Path) -> dict[str, bytes]:
    """The frozen files, all of them and nothing else. Each is read once: what is checked is what runs."""
    manifest = (cases / "MANIFEST.sha256").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST:
        raise BenchError("batch_changed")
    listed = {name: digest for digest, name in (line.split() for line in manifest.decode().splitlines())}
    if {path.name for path in cases.iterdir()} != {*listed, "MANIFEST.sha256"}:
        raise BenchError("batch_changed")
    files = {name: (cases / name).read_bytes() for name in sorted(listed)}
    if any(hashlib.sha256(content).hexdigest() != listed[name] for name, content in files.items()):
        raise BenchError("batch_changed")
    return files


def read_frozen(cases: Path) -> tuple[dict[str, str], dict[str, Any]]:
    """The briefs and the key, once checked. No refusal says which case or class is at fault."""
    files = _read_files(cases)
    try:
        briefs = {name[:-5]: content.decode() for name, content in files.items() if name.startswith("case-")}
        ids = {case: statement_ids(brief) for case, brief in briefs.items()}
        key = parse(files["answers.json"].decode())["cases"]
    except ValueError, KeyError, TypeError:
        raise BenchError("key_unusable") from None
    if (
        type(key) is not dict
        or key.keys() != briefs.keys()
        or not all(is_usable(key[case], ids[case]) for case in briefs)
    ):
        raise BenchError("key_unusable")
    classes = Counter(entry["class"] for entry in key.values())
    if len(key) != CASES or len(classes) != len(rates.CLASSES) or min(classes.values()) < CASES_PER_CLASS:
        raise BenchError("batch_unbalanced")
    return briefs, key
```

**E2** — the order of the run, and the score — `src/cvntradeag/m0.py`, lines 251–287:

```text
def run(root: Path, cases: Path, call: Client) -> None:
    """The one run. Whatever stops it before `batch.json` is written leaves the batch unused."""
    if not root.name == root.resolve().name == ROOT:  # a link under another name would not be protected
        raise BenchError("root_not_protected")
    briefs, _ = read_frozen(cases)
    ceilings, folder = limits(), root / "hidden-1"
    with locked(root):
        if folder.exists():
            raise BenchError("hidden_run_exists")
        check_budget(root, MEASUREMENT_COST + ceilings.highest_cost)
        measure(root, call)
        check_budget(root, ceilings.highest_cost)
        folder.mkdir()
        try:
            run_batch(
                REPOSITORY,
                {"agent": AGENT},
                briefs,
                REPETITIONS,
                Model(MODEL, PARAMETERS, call),
                ceilings,
                folder,
                lambda: read_spent(root).fits(ceilings.highest_cost),
            )
        finally:
            if not any(folder.iterdir()):
                folder.rmdir()
    score(folder, cases)


def score(folder: Path, cases: Path) -> None:
    """From the records alone, without any call."""
    briefs, key = read_frozen(cases)
    batch = _read(folder / "batch.json")
    if batch["briefs"] != briefs:
        raise BenchError("batch_changed")
    rates.log_result(rates.grade(batch, read_batch(folder), key))
```

**E3** — the budget; `BUDGET` is 20, `MEASUREMENT_COST` 0.20 and the highest cost of an attempt 0.88 — `src/cvntradeag/m0.py`, lines 127–132, 135–174:

```text
class Spent:
    known: Decimal = Decimal(0)
    imputed: Decimal = Decimal(0)  # started, cost unknown: counted at its maximum

    def fits(self, highest: Decimal) -> bool:
        return self.known + self.imputed + highest <= BUDGET

[…]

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


def check_budget(root: Path, highest: Decimal) -> None:
    spent = read_spent(root)
    log_event("budget_read", known=str(spent.known), imputed=str(spent.imputed), next=str(highest))
    if not spent.fits(highest):
        raise BenchError("budget_exceeded")
```

In `run_batch`: `src/cvntradeag/bench.py`, lines 364–368:

```text
        for attempt in attempts:
            if not fits_budget():  # the rest stays `not_started`
                log_event("batch_stopped", code="budget_exhausted")
                break
            outcome = _attempt(folder, attempt, exports[attempt.method], cases[attempt.case], model, limits)
```

**E4** — the end of the measurement — `src/cvntradeag/m0.py`, lines 192–206:

```text
    for position, text in enumerate((*TEXTS, longest, *new_texts()), 1):
        try:
            reply = call(ModelRequest(MODEL, PARAMETERS, text, max_output_tokens=16, timeout=60))
        except ModelError:
            raise BenchError("measurement_failed") from None
        if reply.input_tokens is None or reply.output_tokens is None or reply.model != MODEL:
            raise BenchError("measurement_failed")
        counts.append((reserve(text, ceilings), reply.input_tokens))
        log_event("text_measured", text=position, reserved=counts[-1][0], input_tokens=reply.input_tokens)
        cost += ceilings.price(reply.input_tokens, reply.output_tokens)
    record = {"model": MODEL, "counts": counts, "cost": str(cost), "ended_at": _now()}
    write_once(folder / "measurement.end.json", record, "measurement_exists")
    if any(billed > reserved for reserved, billed in counts):
        raise BenchError("bound_broken")
    log_event("measurement_ended", cost=str(cost))
```

**E5** — the use of the key; `_has_key_shape` checks what the perfect answer does not show — `src/cvntradeag/answers.py`, lines 129–165:

```text
def _are_sources(sources: Any, ids: Collection[str]) -> bool:
    return (
        _has_keys(sources, "required", "allowed") and _are_names(sources["allowed"], ids) and bool(sources["required"])
    )


def _has_key_shape(entry: Any, ids: Collection[str]) -> bool:
    """What the check of the perfect answer does not see. The rest is the form of an answer."""
    if type(entry) is not dict or not {"class", "issue", "fields"} <= entry.keys():
        return False
    issue, fields = entry["issue"], entry["fields"]
    if issue is not None and not (
        _has_keys(issue, "accepted_statements", "missing")
        and type(issue["accepted_statements"]) is list
        and bool(issue["accepted_statements"])
        and all(_are_names(statements, ids) for statements in issue["accepted_statements"])
    ):
        return False
    return fields is None or (
        _has_keys(fields, *FIELDS) and all(_are_sources(fields[name], ids) for name in TEXT_FIELDS)
    )


def is_usable(entry: Any, ids: Collection[str]) -> bool:
    """The answer that the key describes scores; refusing, or proposing without an issue, scores as it should."""
    if not _has_key_shape(entry, ids):
        return False
    classes = {(True, False): "sound", (False, False): "correctable", (False, True): "unusable"}
    if entry["class"] != classes.get((entry["issue"] is None, entry["fields"] is None)):
        return False
    perfect = perfect_answer(entry)
    refusal: dict[str, Any] = {"decision": "abstain", "issues": [], "hypothesis": None}
    return (
        is_valid(perfect, ids)
        and is_right(perfect, entry)
        and not is_right(refusal, entry)
        and is_right(perfect | {"issues": []}, entry) == (entry["class"] == "sound")
```

**E6** — grade, rates and reading — `src/cvntradeag/rates.py`, lines 19–23, 39–67, 72–77, 84–109:

```text
SUFFICIENT, TOO_EASY, FALSE_ALARMS = Fraction(80, 100), Fraction(95, 100), Fraction(10, 100)
NOT_CONFORMING = "trace_not_conforming"
# Traced at a known cost, and still no conclusion. An attempt without a record has no known cost.
BREAKS_ITS_BATCH = {NOT_CONFORMING, OVER_RESERVATION}
CLASSES = ("sound", "correctable", "unusable")

[…]

def _grade_row(batch: Mapping[str, Any], row: Row, entry: Mapping[str, Any]) -> Grade:
    """Status, then conformity, then answer: a failed attempt has none, whatever it wrote before."""
    if row.outcome != COMPLETED or row.record is None:
        return Grade(row, entry["class"], row.outcome)
    if not conforms(batch, row):
        return Grade(row, entry["class"], NOT_CONFORMING)
    ids = statement_ids(batch["briefs"][row.attempt.case])

    def scores(answer: Any) -> bool:
        return is_valid(answer, ids) and is_right(answer, entry)

    answer, exchanges = parse(row.record["output"]), row.record["exchanges"]
    draft = scores(parse(agent.parse(exchanges[0]["reply"]["text"])[1])) if exchanges else None
    valid = is_valid(answer, ids)
    matches = match_issues(answer, entry) if valid else []
    return Grade(
        row,
        entry["class"],
        COMPLETED,
        valid,
        right=scores(answer),
        detected=any(matches),
        extra=not all(matches),
        abstained=valid and answer["hypothesis"] is None,
        draft_right=draft,
    )


def grade(batch: Mapping[str, Any], rows: Iterable[Row], key: Mapping[str, Any]) -> list[Grade]:

[…]

def rate(grades: Iterable[Grade], counted: Callable[[Grade], bool]) -> Fraction:
    """The share over the attempts assigned to a case, then the plain average over the cases."""
    cases: dict[str, list[bool]] = {}
    for one in grades:
        cases.setdefault(one.row.attempt.case, []).append(counted(one))
    return sum((Fraction(sum(shares), len(shares)) for shares in cases.values()), Fraction(0)) / len(cases)

[…]

def compute_rates(grades: Sequence[Grade]) -> dict[str, Fraction]:
    sound, correctable, unusable = by_class(grades).values()
    return {
        "detection": rate([*correctable, *unusable], lambda one: one.detected),
        "false_alarm": rate(sound, lambda one: one.extra or one.abstained),
        "extra_issue": rate([*correctable, *unusable], lambda one: one.extra),
        "justified_abstention": rate(unusable, lambda one: one.right),
        "unjustified_abstention": rate([*sound, *correctable], lambda one: one.abstained),
    }


def _has_known_cost(one: Grade) -> bool:
    return one.row.record is not None and one.row.record["cost"] is not None


def read_result(grades: Sequence[Grade]) -> str:
    """The first condition that holds gives the only reading.

    A suspected leak is unknown here: the owner declares it, and `Unusable` then replaces this reading.
    """
    if any(one.status in BREAKS_ITS_BATCH or not _has_known_cost(one) for one in grades):
        return "unusable"
    lowest = min(rate(some, lambda one: one.right) for some in by_class(grades).values())
    if compute_rates(grades)["false_alarm"] > FALSE_ALARMS or lowest < SUFFICIENT:
        return "insufficient"
    return "too_easy_to_separate" if lowest >= TOO_EASY else "sufficient"
```

**E7** — results tried for the reading: failures per class among 60 attempts, kind of failure, reading — `tests/test_rates.py`, lines 110–125:

```text
        ({}, WRONG, "too_easy_to_separate"),
        (dict.fromkeys(CLASSES, 3), WRONG, "too_easy_to_separate"),  # 95% exactly
        ({"unusable": 4}, WRONG, "sufficient"),
        (dict.fromkeys(CLASSES, 12), WRONG, "sufficient"),  # 80% exactly
        *(({kind: 13}, WRONG, "insufficient") for kind in CLASSES),
        ({"sound": 6}, ALARM, "sufficient"),  # 10% of false alarms exactly
        ({"sound": 7}, ALARM, "insufficient"),
        ({"sound": 7}, GAVE_UP, "insufficient"),
        ({"sound": 1}, TIMEOUT, "too_easy_to_separate"),  # traced, at a known cost: it scores 0 and no more
        ({"correctable": 12}, TIMEOUT, "sufficient"),
        *(({"sound": 1}, failure, "unusable") for failure in (ERROR, LOST, LEFT, TIMEOUT | {"cost": None})),
        *(
            ({"sound": 1}, {"status": status}, "unusable")
            for status in ("interrupted", "trace_not_conforming", "usage_over_reservation")
        ),
        (dict.fromkeys(CLASSES, 60), ERROR, "unusable"),  # before "insufficient"
```

Full diff: `git diff --no-ext-diff --no-color --full-index 372455dc2ab0187b212ff2c03e3808cb3024c92f 5f5eeb1b56173a7daa80bebbd31d27b0d9b9d96b`, SHA-256 of its output `2fc9a51efa5be9743a88ce200d9ba121f980e50767f6be21d177bc50e7cc6ee6`. This dossier is not in it: the next commit adds it.

## 7. Question for the committee

1. Do E1, E2 and E5 protect a batch that serves once, in the order of the plan (§3.2)?
2. Do E3 and E4 hold the budget of 20 USD before each attempt, and refuse a batch that could not start?
3. Does E6 compute the rates of A7 and give exactly one reading, as §3.4 and §3.5 say?
4. Is point 2 of §5, on failed attempts, faithful to §3.5 of the plan?
5. May the PR be merged once `guardrails` passes with the evidence block, and the owner launch the run from the merged commit?

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
