# Plan — `CVN-N018-EA-S02` — No real order, no private data, and an isolated bench for the three methods

**Story**: `CVN-N018-EA-S02` (Epic A — Initialisation and governance, Story A2) · **wp**: `wp#308` · **Issue**: #10 · **Date**: 2026-12-29 · **Revision**: 2

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Examples use `example.invalid`. Every departure is marked **[DEPARTURE Dn]** and listed in §10.
>
> **History.** Revision 1: first version, `REJECTED` (session `5fcbfc97`, `meeting#287`). Revision 2 (same day): answers its three blockers and its recommendations; findings and treatment in §12.
>
> **Size.** About 6,900 estimated tokens for a budget of 5,000: the plan stays complete and adds §12, the Story carries twelve obligations and defines the isolation protocol, which the committee must be able to judge without the repository.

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
5. With the planned Ruff rules and thresholds, `scripts/` has 43 findings, among them three functions above the complexity limit, two of them in the guardrail evaluator; 9 of its 15 Python files would be reformatted. With `BLE001` and `S110` only, `scripts/` passes unchanged; both rules report a planted blind `except`.
6. Docker's [`none` network driver](https://docs.docker.com/engine/network/drivers/none/) creates only a loopback device. [`docker run`](https://docs.docker.com/reference/cli/docker/container/run/) offers `--read-only`, `--cap-drop`, `--pids-limit`, `--memory` and `--pull never`.
7. The [`ubuntu-24.04` runner image](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md) used by CI ships Docker 28.0.4.
8. The official image [`python:3.14.11-slim-trixie`](https://hub.docker.com/_/python) has the index digest `sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0`, updated 2026-12-23, for amd64 and arm64.
9. No tracked file matches the patterns of §3.4.
10. `uv sync --locked`, uv 0.14.0 and Python 3.14.11, in a temporary project with `src/`, `uv.lock` and no parent project: exit 0 with `pyproject.toml`, exit 2 without it ("No `pyproject.toml` found in current directory or any parent directory"), exit 0 once restored. Run twice, by the reviewer and by the author ([command reference](https://docs.astral.sh/uv/reference/cli/#uv-sync)).
11. `git status --porcelain --ignored --untracked-files=all -- <folder>` prints nothing for a committed folder, and one line for an ignored, an untracked or a modified file in it. A file marked `assume-unchanged` escapes it. `git archive <tree>` of the same folder exports the committed content only: a hidden modification and an ignored file were absent from the export, and a change made afterwards did not reach it. Observed in a temporary repository.

**Assumed (not re-verified):**
- A text of *n* UTF-8 bytes gives at most *n* model tokens, plus a fixed overhead per call. `CVN-N018-EF-S01` measures the overhead and checks the bound on the chosen model, before any real call counts.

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

**Launch.** `docker run --rm -i --pull never --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 64 --memory 512m --cpus 1 --user <caller's uid:gid>`, the image pinned by digest (fact 8), and one bind mount: an export of the method's own folder, read-only. The rest of the repository, the private folder and the Docker socket are never mounted. A `timeout` inside the container backs up the bench's own deadline.

**What is mounted.** Before a batch is written, the bench resolves both paths, symbolic links included, and refuses to start unless all of this holds:

| Rule | Code of the refusal |
|---|---|
| The method's folder is strictly inside the repository | `method_outside_repository` |
| The private folder is outside every git working tree (no `.git` in it or in a parent), and neither folder contains the other | `private_dir_not_separate` |
| Git reports no untracked, ignored or modified file in the method's folder (fact 11) | `method_not_committed` |

The bench then exports the method's folder, with `git archive`, from the commit recorded in `batch.json` into a new temporary folder that it creates, and mounts that export, never the working folder. Nothing that changes in the working folder between the check and the launch, or during the batch, can reach a container (fact 11). The mount holds only files committed in this public repository, where private files are refused (§3.4). The git tree id of the folder, recorded as the method's hash, names exactly the code that ran.

The three rules remain because they stop a mistaken configuration instead of silently running other code than the caller sees.

**Protocol.** One JSON object per line, at most 1 MiB.

| Message from the method | Effect |
|---|---|
| `model` with a prompt and an output-token limit | Checked against the ceilings, sent to the one configured model, answered by `reply`; or `refused` with `limit_exceeded`, after which the method may still give its result |
| `result` with an output | Ends the attempt: `completed` |
| `order`, or any other type | Refused before anything is called; ends the attempt: `forbidden_request` |
| Not JSON, unknown field, line too long, or exit without a result | Ends the attempt: `invalid_output` or `method_error` |

**No order.** The bench has no order function, the container has no network, `src/` imports no network module (§3.5), and the allowed dependency list holds no trading client (`check_pins.py`, A0002 invariant 10). **No brokerage key**: `src/` reads no environment variable (§3.5), the container receives none, and `secrets-scan` covers every tracked file.

**Same information and ceilings.** A batch has one immutable `Limits`: seconds, model calls, input tokens, output tokens, the fixed input overhead per call, and prices per token. The model and its parameters are set once for the batch. The cost ceiling follows from the token ceilings and the prices. All methods receive the same bytes, whose SHA-256 is recorded. The number of calls also depends on the method by definition: A has 0, B has 1, C has the ceiling.

Before each call the bench reserves the worst case: the prompt's length in bytes plus the fixed overhead as input tokens, and the requested output limit. It refuses the call if a ceiling would be passed, then books the usage reported by the client. A usage above the reservation, or an answer from another model than the configured one, ends the attempt as a failure (`usage_over_reservation`, `model_mismatch`). If a call fails or reports no usage, the attempt ends as `model_error` and its cost is recorded as unknown (`null`), never as zero.

**The model client** is a function given to the bench. This Story has only test stubs. **[DEPARTURE D1]** Method C is therefore a loop whose model calls go through the bench, using the instructions of the agent's skill as its prompt; it is not a session of a coding agent. A coding-agent session has its own network, tools and hidden calls, so neither its ceilings nor its cost would be comparable with B. Scope and limit of the conclusion: §10.

**Separation of rights, as far as M0 needs it.**

| Role | May | May not | Enforced by |
|---|---|---|---|
| Method (A, B, C) | Read its case and its own code; ask the model | Read answers, registry, other attempts, the environment; reach the network; order | Container |
| Bench | Launch, call the model, write the attempt record | Read answers or score | It takes no path to answers and never opens one |
| Judge, data reader | Do not exist in M0 | | Epic D |

### 3.3 The attempt record

The caller gives a private folder, checked as in §3.2.

| File | Written | Content |
|---|---|---|
| `batch.json` | Once, before any launch | Every assigned attempt (case × method × repetition), case hashes, method hashes, commit, image digest, model, ceilings and prices |
| `<case>.<method>.<n>.start.json` | Before the container starts, flushed to disk | Attempt id, start time |
| `<case>.<method>.<n>.end.json` | At the end | Outcome, duration, calls, tokens, cost, refusals, prompts, replies and output |

- Files are created exclusively: an existing batch or attempt is refused (`batch_exists`, `attempt_exists`). There is no resume and no relaunch, so an attempt cannot be replaced (A0007 invariant 4, A0013 invariant 8).
- `read_batch` returns one row per **assigned** attempt. A missing start is `not_started`; a start without an end is `interrupted`; an unreadable file is `trace_lost`. All three are failures, and none leaves the denominator. A cost that cannot be recovered is reported as unknown, so that the comparison can apply A0013 invariant 8: no positive conclusion.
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
- **[DEPARTURE D2]** On `scripts/`, Ruff applies `BLE001` and `S110` only (A0007 invariant 6), without the format check (fact 5). The full profile would mean rewriting the guardrail evaluator in the PR it judges. Its own 115 tests still run.
- **Import check**: a test reads every import of `src/` and fails if one is neither standard library, `cvntradeag`, nor provided by a declared runtime distribution.
- **Audit**: `uv audit --locked` in `qa`. If the service cannot be reached, the job fails.
- **Skips removed** from `ci.yml`, the pre-commit hooks and the `Makefile`. **[DEPARTURE D3]** The check `code-without-pyproject` is removed with them: without `pyproject.toml`, `uv sync --locked` exits 2 (fact 10). In `qa` this step carries no `if` and no `continue-on-error`, so its failure fails the required check. The `pr_review` dossier quotes the job.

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

**Passed on to `CVN-N018-EF-S01`**: the real client in one file, the only one exempt from the network ban; its key held by the host process only; the provider's own tools, such as web search, disabled, because they would reach other destinations; the overhead measured and the byte bound of §2 checked before any real call counts; an ADR change if the client is a library.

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
| R3 | The reservation overestimates input tokens, and C, which makes more calls, meets a ceiling earlier than B; or it underestimates them if the overhead is wrong, and a call passes a ceiling before the bench sees it | Overhead measured and bound checked in `CVN-N018-EF-S01` before real calls; ceilings sized with it in `CVN-N018-EG-S01`; the booked cost is the reported one |
| R4 | A method tries the network inside its container: it fails, but the bench does not see it | Harmless without a network; the limit is stated for the "critical violation" count of `CVN-N018-EG-S01` |
| R5 | An interrupted batch is not resumed | Intended by A0013 invariant 8: its attempts and failures stay in the record, unknown costs included; batches can be small |
| R6 | `uv audit` is experimental, or finds a new vulnerability on an unrelated PR | uv is pinned; a finding needs a decision, by update or by a reviewed ignore |

**Rollback.** Revert the squash commit: nothing is deployed and no data is written in the repository.

## 7. Test plan

No test calls a model, reads real market data or needs a key. The container image is pulled in a separate CI step; the tests run with `--pull never`.

1. **Separation of folders**: each rule of §3.2 has one refused configuration, with a synthetic answer or trace that the mount would have exposed: a private folder inside the method's folder, a method's folder outside the repository, an ignored file and a symbolic link to the private folder. The test asserts that no container was started. A file changed after the check, and one hidden with `assume-unchanged`, do not reach the container. Positive control: separate folders complete.
2. **Isolation** (real container, one hostile stub per row): an order is refused and the model stub is never called; opening the planted answers and registry files fails; a connection to an address and a name lookup fail; the environment holds no planted sentinel; writing outside fails. The planted sentinels appear in no output. Positive control: an honest stub completes.
3. **Equality**: stubs of A, B and C return the hash of what they received; the three are equal. A gets no call, B one, C the ceiling.
4. **Ceilings**: each of time, calls, input tokens and output tokens is refused at the limit plus one and accepted at the limit; an over-reported usage and another model are failures; a failed call leaves an unknown cost, not zero.
5. **Record**: the start file exists when the container starts; a bench killed in mid-attempt gives `interrupted`, the later attempts `not_started`, and the row count stays the assigned count; a truncated end file gives `trace_lost`; a relaunch and a folder inside a repository are refused.
6. **Logs**: a sentinel in the case, prompt, reply and output appears in no log line, on each failure path.
7. **Hygiene**: each new pattern refuses one name; a force-added ignored file fails in a temporary git repository; a synthetic JSON fixture and `src/cvntradeag/registry.py` pass.
8. **Lint and imports**: a temporary file with each banned call fails; an undeclared import fails; `src/` passes.
9. **Gate compatibility**: the table of §3.6.
10. **One-shot proofs, in the PR**: `uv audit` failing on a vulnerable pin; the isolation tests on the owner's machine and in CI; `make lint typecheck test`.

## 8. Success criteria

- Every obligation O1 to O12 has a named test or proof in the PR.
- `guardrails` (applicable and candidate), `repo-hygiene` and `qa` pass, with no skipped step or test.
- `src/` has no runtime dependency.

**Sensitive paths**: yes. The PR needs a committee `pr_review` and the `committee_review` evidence block (G5).

## 9. Questions for the owner

| # | Question | Decision |
|---|---|---|
| Q1 | Accept Docker as the isolation mechanism, running on the owner's machine for each bench run and for `make test`? | Accepted by the owner on 2026-12-29, for each bench run and for `make test`; the stop rule of §2 stays if the isolation cannot be shown on the owner's Mac and in CI |
| Q2 | Accept D1 within the limits of §10? | Accepted by the owner on 2026-12-29, for M0 only |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | For M0 only, method C runs the skill's instructions in a loop inside the bench, while the owner's decision defines agents as skills of a coding agent. C against B then measures what this loop adds. It shows neither the autonomy of a coding-agent session nor K5 | §3.2 |
| D2 | On `scripts/`, Ruff applies `BLE001` and `S110` only | §3.5 |
| D3 | The check `code-without-pyproject` is removed, replaced by the failure of `qa` (fact 10) | §3.5 |

**Owner's decision on D1**: accepted on 2026-12-29 by the repository owner, for M0 only, in the terms above: comparing C with B measures the contribution of the verification loop; it shows neither the autonomy of a coding-agent session nor K5.

## 11. Question for the committee

Does revision 2 resolve B1, B2 and B3 of session `5fcbfc97` (§12), without a new blocker? In particular:
1. Do the three rules and the export of §3.2 guarantee that the mount exposes no private file, including after a change between check and launch?
2. Is the owner's decision on D1 recorded with its scope and its limit?
3. Does fact 10, with an unconditional step in `qa`, establish that D3 loses no detection?
4. May the plan be implemented?

## 12. Previous session: findings and treatment

**Committee session `5fcbfc97`** (`meeting#287`, manual, 2026-12-29, revision 1): `REJECTED`. Digest of the dossier reviewed: `9637140dfcf0fbd94ec09e7eabf79699f235492634476c4952963cbe1f267be9`. Accepted: Docker for M0, D2, the attempt record, equal ceilings for the stubs, no new ADR.

| Finding | Treatment |
|---|---|
| B1: the mount can expose private files if the private folder lies inside the method's folder | Three rules checked before launch; the mount is an export of the recorded commit, not the working folder, so a later change cannot enter it; refusal tests (§3.2, §7 item 1, fact 11) |
| B2: D1 awaits the owner's explicit, dated agreement | Accepted by the owner on 2026-12-29; scope and limit in §10 |
| B3: D3 removes a control without evidence of the negative case | Fact 10; unconditional step in `qa` (§3.5) |
| R3: overhead per call missing from the reservation | Added to the reservation and to R3; measured in `CVN-N018-EF-S01` |
| R5: an unknown cost is not zero | Recorded as `null`, reported as unknown (§3.2, §3.3) |
| §8: the line count is not a success criterion | Removed |
| D2: keep `BLE001` and `S110` on `scripts/` | Adopted (§3.5, fact 5) |

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
