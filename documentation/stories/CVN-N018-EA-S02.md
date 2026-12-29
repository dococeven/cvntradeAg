# Story `CVN-N018-EA-S02` — No real order, no private data, and an isolated bench for the three methods

**Epic**: `CVN-N018-EA` — Initialisation and governance · **wp**: `wp#308` · **Issue**: #10 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Bring the first code of the laboratory: an isolated bench that runs the three methods of M0 on the same synthetic file, under the same ceilings, and records every attempt. CI refuses committed data files.

## Scope

- In: `pyproject.toml` and `uv.lock`, the code checks of CI, `log_event`, the bench and its attempt record, the refusal of data files, the compatibility test of the guardrail gate.
- Out: the real methods and the model client (`CVN-N018-EF-S01`); hidden files and scoring (`CVN-N018-EF-S02`, `CVN-N018-EG-S01`); the judge, the registry and the data reader (Epic D).

## Acceptance criteria

- [x] On a synthetic case every order is refused before the network; no brokerage key exists. `test_an_order_is_refused_before_any_call`, for the three methods.
- [x] A CI test fails on a committed data file, log or registry. `test_data_logs_and_registries`, `test_a_force_added_file_is_seen`.
- [x] One synthetic file feeds the three methods with the same information and ceilings; answers, registry and orders are out of their reach. `tests/controls/test_bench_isolation.py`; the access test runs one hostile stub, and the three methods use the same container.
- [x] Versions, duration, calls and cost are recorded for every attempt. `batch.json` holds the commit, image, methods, model and limits; the end file of each attempt holds the rest.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [x] A compatibility test runs the gate with the evaluator and policy of this repository's bootstrap squash commit, extracted from that commit, with the workflow's arguments. It reads the evaluation of the historical evaluator itself (`outcome`, exit code, rules), never the gate's exit code, which turns every error into 1. A compliant PR gives `PASS` with exactly G1 to G6; a non-compliant PR gives `FAIL` with the expected rule named. Any `ERROR` fails the test; two negative controls prove it: an incompatible interface, and a missing or interrupted evaluator. CI keeps the full history for it (`fetch-depth: 0`). Due in the first PR intended for merging after the bootstrap, whatever it changes.
- [x] `pyproject.toml` and a hash-locked `uv.lock`; exact `==` pins; public PyPI only; versions re-checked before pinning, with dates.
- [x] The allowed runtime list of `policy.toml` confirmed, or changed with an ADR change in the same PR (G4); no trading client (A0006 invariant 5).
- [x] The visible skip of `qa` and of the `lint`/`typecheck` hooks is removed; `make lint typecheck test` run.
- [x] Ruff rules `C901`, `PLR0912`, `PLR0915` (simplicity), `BLE001` and `S110` (A0007 invariant 6) enabled from the first commit, with thresholds stated in the plan.
- [x] The `log_event` helper and the lint rule against `print` and direct `logging` in `src/` (A0008 invariant 1).
- [x] The import check of A0006 invariant 5 and the vulnerability audit of invariant 7 in CI.
- [x] No market data, registry content or candidate result in the repository or in a dossier; private fixtures stay on the private side.
- [x] Negative control: a committed data file, log or registry fails `repo-hygiene`, including one force-added despite `.gitignore`. Positive control: a synthetic fixture passes. The refused patterns live in `policy.toml` only; `test_hygiene.py` covers each.
- [x] The three methods receive the same file, information and ceilings (time, cost, tokens for the two model variants); a test on stubs shows that each is refused access to the answers, the registry and any order, and to any network destination but the authorised model.
- [x] Every attempt is recorded before its launch, then completed with versions, duration, calls and cost; an interrupted attempt stays in the record as a failure (A0013 invariant 8). Tests cover it without calling a model.
- [x] No model client enters the runtime dependencies without an ADR change (A0006 invariant 5, G4).

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ea-s02-isolated-bench` |
| Plan dossier | `documentation/reviews/2026-12-29-CVN-N018-EA-S02-isolated-bench-plan.md` |
| Plan review | revision 1: session `5fcbfc97` · `meeting#287` · `REJECTED`; revision 2: session `6a16ff18` · `meeting#288` · `PASSED` |
| PR | #16 |
| PR review | revision 1: session `20207292` · `meeting#289` · `REJECTED`; revision 2: session `70919d26` · `meeting#290` · `REJECTED`; revision 3: session `3eea5ad0` · `meeting#291` · `PASSED` |
| Merged | 2026-12-29 by the owner, squash commit `d45244a`; CI of `main` passes (run 52630513494) |
| Obligations carried | to `CVN-N018-EF-S01` and milestone M0, in `documentation/process/CLAUDE_CODE_SESSIONS.md` |
