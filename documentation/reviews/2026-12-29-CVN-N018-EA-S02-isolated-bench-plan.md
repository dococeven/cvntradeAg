# Plan — `CVN-N018-EA-S02` — No real order, no private data, and an isolated bench for the three methods

**Story**: `CVN-N018-EA-S02` (Epic A — Initialisation and governance, Story A2) · **wp**: `wp#308` · **Issue**: #10 · **Date**: 2026-12-29 · **Revision**: 1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Examples use `example.invalid`. Every departure is marked **[DEPARTURE Dn]** and listed in §10.
>
> **History.** Revision 1: first version.
>
> **Size.** About 5,500 estimated tokens for a budget of 5,000: the Story carries twelve obligations and defines the isolation protocol, which the committee must be able to judge without the repository.

## 1. Goal and scope

**Context.** Milestone M0 asks whether an agent adds value when it prepares and checks a hypothesis. It will compare three methods on the same hidden synthetic files: a deterministic script (A), one model call (B) and an agent with a verification loop (C). The repository holds its governance layer and no code yet.

**This Story** brings the first code: the bench that runs a method in isolation, under common ceilings, and records every attempt. It also turns on the code checks of CI and refuses committed data files.

**In scope.**
- `pyproject.toml`, `uv.lock`, the end of the visible skips of `qa`, `lint` and `typecheck`.
- `log_event`, the lint rules, the import check and the vulnerability audit.
- The bench, its attempt record, and stub methods in the tests.
- The CI refusal of data files, logs and registries.
- The compatibility test of the guardrail gate with the bootstrap commit.

**Exit** (Epic A). On a synthetic case every order is refused before the network. No brokerage key exists. A CI test fails on a committed data file, log or registry. One synthetic file feeds the three methods with the same information and ceilings; answers, registry and orders are out of their reach. Versions, duration, calls and cost are recorded for every attempt.

**Out of scope.**
- The real methods, the real model client, the case and output formats: `CVN-N018-EF-S01`.
- The hidden files, their answers and the scoring: `CVN-N018-EF-S02`, `CVN-N018-EG-S01`.
- The judge, the registry and the data reader: Epic D. Strategy code: Epic E, `CVN-N018-EF-S03`.
- Known limit of G5 (it accepts a review dossier whose verdict line is unfilled): fixed when G5 next changes. This Story does not change G5.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] O1. A compatibility test runs the gate's evaluation with the evaluator and policy of the bootstrap commit and reads that evaluator's own result (§3.6).
- [ ] O2. `pyproject.toml` and a hash-locked `uv.lock`; `==` pins; public PyPI only; versions re-checked with dates (§2, §5).
- [ ] O3. The allowed runtime list confirmed, or changed with an ADR; no trading client (§5).
- [ ] O4. The visible skips removed; `make lint typecheck test` run (§3.5).
- [ ] O5. Ruff `C901`, `PLR0912`, `PLR0915`, `BLE001`, `S110` from the first commit, thresholds stated (§3.5).
- [ ] O6. `log_event`, and a lint rule against `print` and direct `logging` in `src/` (§3.5).
- [ ] O7. The import check (A0006 invariant 5) and the vulnerability audit (invariant 7) in CI (§3.5).
- [ ] O8. No market data, registry content or candidate result in the repository or a dossier.
- [ ] O9. A committed data file, log or registry fails `repo-hygiene`, even force-added; a synthetic fixture passes; patterns in `policy.toml` only (§3.4).
- [ ] O10. The three methods get the same file, information and ceilings; stubs are refused the answers, the registry, any order and any network destination but the authorised model (§3.2).
- [ ] O11. Every attempt recorded before launch, then completed; an interrupted attempt stays a failure (§3.3).
- [ ] O12. No model client in the runtime dependencies without an ADR change.

## 2. Verified facts

**Confirmed (checked on 2026-12-29):**
1. Current releases on PyPI, none with a known vulnerability in PyPI's own data: [ruff 0.17.8](https://pypi.org/project/ruff/0.17.8/) (2026-12-17), [mypy 2.5.0](https://pypi.org/project/mypy/2.5.0/) (2026-12-16, has a CPython 3.14 wheel), [pytest 9.2.0](https://pypi.org/project/pytest/9.2.0/) (2026-10-27).
2. In a throw-away project with these pins, Python 3.14.11 and uv 0.14.0: `uv lock`, `uv sync --locked`, `mypy --strict`, `pytest` and this repository's `check_pins.py` pass. The lock holds 13 third-party packages, all for development.
3. `uv audit` is part of [uv 0.14.0](https://docs.astral.sh/uv/reference/cli/), already pinned in `.github/uv-requirements.txt`. It queries the public OSV database and is marked experimental. In the same project it exits 0 on the three pins, and 1 once `jinja2==3.1.2`, a version with known vulnerabilities, is added.
4. Ruff's [`banned-api` (TID251)](https://docs.astral.sh/ruff/rules/banned-api/) reports `import logging`, `import socket`, `from urllib.request import …`, `os.environ` and `os.getenv` when they are banned; `T201` reports `print`. Observed in the same project.
5. With the planned Ruff rules and thresholds, `scripts/` has 43 findings, among them three functions above the complexity limit, two of them in the guardrail evaluator; 9 of its 15 Python files would be reformatted.
6. Docker's [`none` network driver](https://docs.docker.com/engine/network/drivers/none/) creates only a loopback device. [`docker run`](https://docs.docker.com/reference/cli/docker/container/run/) offers `--read-only`, `--cap-drop`, `--pids-limit`, `--memory` and `--pull never`.
7. The [`ubuntu-24.04` runner image](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md) used by CI ships Docker 28.0.4.
8. The official image [`python:3.14.11-slim-trixie`](https://hub.docker.com/_/python) has the index digest `sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0`, updated 2026-12-23, for amd64 and arm64.
9. No tracked file matches the patterns of §3.4.

**Assumed (not re-verified):**
- A text of *n* UTF-8 bytes gives at most *n* model tokens, plus a fixed overhead. `CVN-N018-EF-S01` checks it on the chosen model.

**Could not verify:**
- The container's behaviour on the owner's machine and in CI: the local Docker daemon was stopped when this plan was written. **Owner Story**: this one, step 2 of §3.1. **Stop rule**: if one refusal of §3.2 cannot be shown in both places, the work stops and a revised plan goes back to the committee.

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ea-s02-isolated-bench`

1. `pyproject.toml`, `uv.lock`, lint rules, `log_event`, import check, audit; skips removed.
2. The container launch and its refusal tests. Stop rule of §2.
3. Model broker, ceilings and attempt record, with their tests.
4. Data-file patterns; gate compatibility test.
5. Documents. Then `/simplify`, the full local checks, and the `pr_review`.

The branch starts with three documentation commits that record the closing of `CVN-N018-EA-S01`; they are part of this PR.

### 3.2 The isolated bench

**Principle.** A method runs in a container with no network and sees one file. Its only way out is a line of JSON to the bench, which accepts two kinds of message. Everything else is refused because no path exists, not because a filter recognised it.

```text
 host: bench (src/cvntradeag/bench.py)              container: one attempt
 ─ private folder: attempts, later answers    X     no mount, no environment variable
 ─ model client, and its key from EF-S01      X     no network device but loopback
 ─ ceilings, broker  ◄── {"type":"model"|"result"} ──  method code, read-only
                     ──► {"type":"case"|"reply"|"refused"} ─►  the case, on standard input
```

**Launch.** `docker run --rm -i --pull never --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 64 --memory 512m --cpus 1 --user <caller's uid:gid>`, the image pinned by digest (fact 8), and one bind mount: the method's own folder, read-only. The repository, the private folder and the Docker socket are never mounted. A `timeout` inside the container backs up the bench's own deadline.

**Protocol.** One JSON object per line, at most 1 MiB.

| Message from the method | Effect |
|---|---|
| `model` with a prompt and an output-token limit | Checked against the ceilings, sent to the one configured model, answered by `reply`; or `refused` with `limit_exceeded`, after which the method may still give its result |
| `result` with an output | Ends the attempt: `completed` |
| `order`, or any other type | Refused before anything is called; ends the attempt: `forbidden_request` |
| Not JSON, unknown field, line too long, or exit without a result | Ends the attempt: `invalid_output` or `method_error` |

**No order.** The bench has no order function, the container has no network, `src/` imports no network module (§3.5), and the allowed dependency list holds no trading client (`check_pins.py`, A0002 invariant 10). **No brokerage key**: `src/` reads no environment variable (§3.5), the container receives none, and `secrets-scan` covers every tracked file.

**Same information and ceilings.** A batch has one immutable `Limits`: seconds, model calls, input tokens, output tokens, and prices per token. The cost ceiling follows from the token ceilings and the prices. All methods receive the same bytes, whose SHA-256 is recorded. The number of calls also depends on the method by definition: A has 0, B has 1, C has the ceiling.

Before each call the bench reserves the worst case: the prompt's length in bytes as input tokens, and the requested output limit. It refuses the call if a ceiling would be passed, then books the usage reported by the client. A usage above the reservation, or an answer from another model than the configured one, ends the attempt as a failure (`usage_over_reservation`, `model_mismatch`).

**The model client** is a function given to the bench. This Story has only test stubs. **[DEPARTURE D1]** Method C is therefore a loop whose model calls go through the bench, using the instructions of the agent's skill as its prompt; it is not a session of a coding agent. A coding-agent session has its own network, tools and hidden calls, so neither its ceilings nor its cost would be comparable with B.

**Separation of rights, as far as M0 needs it.**

| Role | May | May not | Enforced by |
|---|---|---|---|
| Method (A, B, C) | Read its case and its own code; ask the model | Read answers, registry, other attempts, the environment; reach the network; order | Container |
| Bench | Launch, call the model, write the attempt record | Read answers or score | It takes no path to answers and never opens one |
| Judge, data reader | Do not exist in M0 | | Epic D |

### 3.3 The attempt record

The caller gives a private folder. The bench refuses it if it, or a parent, holds a `.git` entry (`private_dir_in_repository`).

| File | Written | Content |
|---|---|---|
| `batch.json` | Once, before any launch | Every assigned attempt (case × method × repetition), case hashes, method hashes, commit, image digest, model, ceilings and prices |
| `<case>.<method>.<n>.start.json` | Before the container starts, flushed to disk | Attempt id, start time |
| `<case>.<method>.<n>.end.json` | At the end | Outcome, duration, calls, tokens, cost, refusals, prompts, replies and output |

- Files are created exclusively: an existing batch or attempt is refused (`batch_exists`, `attempt_exists`). There is no resume and no relaunch, so an attempt cannot be replaced (A0007 invariant 4, A0013 invariant 8).
- `read_batch` returns one row per **assigned** attempt. A missing start is `not_started`; a start without an end is `interrupted`; an unreadable file is `trace_lost`. All three are failures, and none leaves the denominator.
- Logs hold the attempt id, outcome code, duration and counts only: never a prompt, a reply or an output (A0008).

### 3.4 Refusal of committed data files

`private_file_patterns` in `policy.toml` gains, without regard to case:

- a top-level `data/` folder;
- data files: `parquet`, `feather`, `arrow`, `orc`, `avro`, `csv`, `tsv`, `xls`, `xlsx`, `npy`, `npz`, `pkl`, `pickle`, `h5`, `hdf5`, `duckdb`, and the archives `zip`, `gz`, `zst`, `7z`, `tar`;
- logs and registries: `*.log`, `*.jsonl`, `*.ndjson`, and the attempt files of §3.3.

The existing `private-files` check applies them to `git ls-files`, so a file force-added despite `.gitignore` is seen. Synthetic fixtures are JSON, Markdown or generated by the test. **Limit**: a data file renamed to an accepted extension is not detected; that stays with the owner's review (A0009 invariant 4).

### 3.5 Code checks

- **Ruff**: `E`, `F`, `I`, `B`, `UP`, `C901` (complexity at most 10), `PLR0912` (12 branches), `PLR0915` (50 statements), `BLE001`, `S110`, `T20`, `TID251`; line length 120.
- **Banned in `src/`** through `TID251`: `logging` (except in `log.py`), `os.environ`, `os.getenv`, and the network modules `socket`, `ssl`, `http`, `urllib`, `ftplib`, `smtplib`, `asyncio`. `CVN-N018-EF-S01` will lift this for one file, the model client. The rule catches ordinary imports, not a deliberate dynamic import; that is a matter for review.
- **[DEPARTURE D2]** `scripts/` stays outside Ruff (fact 5). Passing would mean rewriting the guardrail evaluator in the PR it judges. Its own 115 tests still run.
- **Import check**: a test reads every import of `src/` and fails if one is neither standard library, `cvntradeag`, nor provided by a declared runtime distribution.
- **Audit**: `uv audit --locked` in `qa`. If the service cannot be reached, the job fails.
- **Skips removed** from `ci.yml`, the pre-commit hooks and the `Makefile`. **[DEPARTURE D3]** The check `code-without-pyproject` is removed with them: without `pyproject.toml`, `uv sync --locked` now fails `qa`.

### 3.6 Compatibility of the guardrail gate

The test clones the repository locally into a temporary folder and builds a synthetic PR on the bootstrap commit `a81f7a60026517d1b3718a9173d53985971c03d6`. It calls `guardrails_gate.run_evaluation` for the applicable side, which extracts evaluator and policy from that commit and uses the workflow's arguments. It reads `outcome`, exit code and rules of that evaluation, never the gate's exit code.

| Case | Expected |
|---|---|
| Compliant PR on `src/`, with an approved plan and an evidence block | `PASS`, exit 0, exactly G1 to G6 |
| Same PR without the evidence block | `FAIL`, exit 1, G5 named |
| Evaluator with another interface | `ERROR`; the test's assertion rejects it |
| Evaluator missing; evaluator interrupted by the timeout | `ERROR`; the test's assertion rejects it |

A missing bootstrap commit fails the test; it is never skipped. `fetch-depth: 0` is already set in `repo-hygiene`.

### 3.7 File list

| File | Content |
|---|---|
| `pyproject.toml`, `uv.lock` | New. No runtime dependency; `package = false`, so no build dependency |
| `src/cvntradeag/__init__.py`, `log.py` | Package; `log_event` |
| `src/cvntradeag/bench.py` | Ceilings, broker, container launch |
| `src/cvntradeag/attempts.py` | Batch and attempt record |
| `tests/controls/test_bench_isolation.py` | Refusals, in a real container |
| `tests/test_bench.py`, `test_attempts.py`, `test_log.py`, `test_imports.py`, `tests/fixtures/` | Other tests, stub methods, one synthetic case |
| `scripts/tests/test_gate_compatibility.py` | §3.6 |
| `scripts/hygiene.py`, `scripts/tests/test_hygiene.py`, `test_gate.py` | D3; pattern tests; docstring |
| `.github/guardrails/policy.toml`, `.github/workflows/ci.yml`, `.pre-commit-config.yaml`, `Makefile`, `.gitignore`, `env.example` | §3.4, §3.5; image pulled by digest before `pytest` |
| `observability/README.md` | Events `attempt_started`, `attempt_ended`, `attempt_refused` |
| `CLAUDE.md`, `README.md`, `SECURITY.md`, `COMMITTEE_CONTEXT.md` (version 4) | Status: first code; the bench |
| `documentation/process/CLAUDE_CODE_SESSIONS.md` | Obligations of `CVN-N018-EF-S01` below |
| `documentation/stories/CVN-N018-EA-S01.md`, `CVN-N018-EA-S02.md`, this dossier | Records |

**Passed on to `CVN-N018-EF-S01`**: the real client in one file, the only one exempt from the network ban; its key held by the host process only; the provider's own tools, such as web search, disabled, because they would reach other destinations; the byte bound of §2 checked; an ADR change if the client is a library.

## 4. ADR check

- **New or changed ADRs**: none. A0002 already requires the isolation and A0013 invariant 8 the record; this plan is their mechanism.
- **ADRs that apply**: A0002 (invariants 2, 4, 10); A0006 (1, 2, 4, 5, 6, 7); A0007 (1, 4, 6); A0008 (1 to 4); A0009 (1, 4, 5); A0013 (6, 8). A0008's sentinel test on candidate results stays with the judge; here a sentinel test covers prompts and outputs.

## 5. Dependencies

- **Runtime**: none. `numpy`, `pandas` and `pyarrow` stay allowed, as the owner confirmed on 2026-12-28, and are not declared, because nothing in `src/` imports them (A0006 invariant 5).
- **Development**: `ruff==0.17.8`, `mypy==2.5.0`, `pytest==9.2.0`. `hypothesis` stays allowed and is not added without a use.
- `policy.toml` allowed lists: unchanged, so G4 asks for no ADR. The PR has a `## Dependencies` section (G6).
- **Container image**: `python:3.14.11-slim-trixie`, by digest.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | A container escape through a kernel or Docker flaw | Accepted for M0: the method code is reviewed, the files are synthetic and the machine holds no sealed data |
| R2 | `make test` needs a running Docker daemon, also absent from the devcontainer | The control tests fail with a clear message; they are never skipped |
| R3 | The byte reservation overestimates input tokens, so C may stop early | Ceilings are sized with it in `CVN-N018-EG-S01`; the booked cost is the reported one |
| R4 | A method tries the network inside its container: it fails, but the bench does not see it | Harmless without a network; the limit is stated for the "critical violation" count of `CVN-N018-EG-S01` |
| R5 | An interrupted batch is lost, because nothing resumes | Intended by A0013 invariant 8; batches can be small |
| R6 | `uv audit` is experimental, or finds a new vulnerability on an unrelated PR | uv is pinned; a finding needs a decision, by update or by a reviewed ignore |

**Rollback.** Revert the squash commit: nothing is deployed and no data is written in the repository.

## 7. Test plan

No test calls a model, reads real market data or needs a key. The container image is pulled in a separate CI step; the tests run with `--pull never`.

1. **Isolation** (real container, one hostile stub per row): an order is refused and the model stub is never called; opening the planted answers and registry files fails; a connection to an address and a name lookup fail; the environment holds no planted sentinel; writing outside fails. The planted sentinels appear in no output. Positive control: an honest stub completes.
2. **Equality**: stubs of A, B and C return the hash of what they received; the three are equal. A gets no call, B one, C the ceiling.
3. **Ceilings**: each of time, calls, input tokens and output tokens is refused at the limit plus one and accepted at the limit; an over-reported usage and another model are failures.
4. **Record**: the start file exists when the container starts; a bench killed in mid-attempt gives `interrupted`, the later attempts `not_started`, and the row count stays the assigned count; a truncated end file gives `trace_lost`; a relaunch and a folder inside a repository are refused.
5. **Logs**: a sentinel in the case, prompt, reply and output appears in no log line, on each failure path.
6. **Hygiene**: each new pattern refuses one name; a force-added ignored file fails in a temporary git repository; a synthetic JSON fixture and `src/cvntradeag/registry.py` pass.
7. **Lint and imports**: a temporary file with each banned call fails; an undeclared import fails; `src/` passes.
8. **Gate compatibility**: the table of §3.6.
9. **One-shot proofs, in the PR**: `uv audit` failing on a vulnerable pin; the isolation tests on the owner's machine and in CI; `make lint typecheck test`.

## 8. Success criteria

- Every obligation O1 to O12 has a named test or proof in the PR.
- `guardrails` (applicable and candidate), `repo-hygiene` and `qa` pass, with no skipped step or test.
- `src/` stays under 500 lines, with no runtime dependency.

**Sensitive paths**: yes. The PR needs a committee `pr_review` and the `committee_review` evidence block (G5).

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Accept Docker as the isolation mechanism, running on your machine for each bench run and for `make test`? | Yes: one mechanism for macOS and CI, already installed |
| Q2 | Accept D1: C is a loop inside the bench, not a coding-agent session? | Yes: otherwise C and B cannot be compared at equal resources |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | For M0, method C runs the skill's instructions in a loop inside the bench, while the owner's decision defines agents as skills of a coding agent | §3.2 |
| D2 | `scripts/` is outside Ruff | §3.5 |
| D3 | The check `code-without-pyproject` is removed, replaced by the failure of `qa` | §3.5 |

## 11. Question for the committee

Is this plan fit to implement? In particular:
1. Do the container without network and the two-message protocol establish the exit criteria: orders refused before the network, answers and registry out of reach, only the authorised model reachable?
2. Do the assignment list and the start and end files satisfy A0013 invariant 8?
3. Are the ceilings equal for the three methods, given D1 and the byte reservation?
4. Are D2 and D3 acceptable?
5. What can be removed without losing a required guarantee?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-29 · **Committee session**: `5fcbfc97` · **Meeting**: `meeting#287`

**Blockers**: B1, the read-only mount can expose private files if the private folder lies inside the method's folder; B2, D1 still awaits the owner's explicit, dated agreement; B3, D3 removes a control without evidence of the negative case.

**Owner decision**:

**Waiver**:
