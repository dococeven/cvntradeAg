# Story `CVN-N018-EA-S02` — No real order, no private data, and an isolated bench for the three methods

**Epic**: `CVN-N018-EA` — Initialisation and governance · **wp**: `wp#308` · **Issue**: #10 · **State**: Developed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Bring the first code of the laboratory: an isolated bench that runs the three methods of M0 on the same synthetic file, under the same ceilings, and records every attempt. CI refuses committed data files.

## Scope

- In: `pyproject.toml` and `uv.lock`, the code checks of CI, `log_event`, the bench and its attempt record, the refusal of data files, the compatibility test of the guardrail gate.
- Out: the real methods and the model client (`CVN-N018-EF-S01`); hidden files and scoring (`CVN-N018-EF-S02`, `CVN-N018-EG-S01`); the judge, the registry and the data reader (Epic D).

## Acceptance criteria

- [ ] On a synthetic case every order is refused before the network; no brokerage key exists.
- [ ] A CI test fails on a committed data file, log or registry.
- [ ] One synthetic file feeds the three methods with the same information and ceilings; answers, registry and orders are out of their reach.
- [ ] Versions, duration, calls and cost are recorded for every attempt.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [ ] A compatibility test runs the gate with the evaluator and policy of this repository's bootstrap squash commit, extracted from that commit, with the workflow's arguments. It reads the evaluation of the historical evaluator itself (`outcome`, exit code, rules), never the gate's exit code, which turns every error into 1. A compliant PR gives `PASS` with exactly G1 to G6; a non-compliant PR gives `FAIL` with the expected rule named. Any `ERROR` fails the test; two negative controls prove it: an incompatible interface, and a missing or interrupted evaluator. CI keeps the full history for it (`fetch-depth: 0`). Due in the first PR intended for merging after the bootstrap, whatever it changes.
- [ ] `pyproject.toml` and a hash-locked `uv.lock`; exact `==` pins; public PyPI only; versions re-checked before pinning, with dates.
- [ ] The allowed runtime list of `policy.toml` confirmed, or changed with an ADR change in the same PR (G4); no trading client (A0006 invariant 5).
- [ ] The visible skip of `qa` and of the `lint`/`typecheck` hooks is removed; `make lint typecheck test` run.
- [ ] Ruff rules `C901`, `PLR0912`, `PLR0915` (simplicity), `BLE001` and `S110` (A0007 invariant 6) enabled from the first commit, with thresholds stated in the plan.
- [ ] The `log_event` helper and the lint rule against `print` and direct `logging` in `src/` (A0008 invariant 1).
- [ ] The import check of A0006 invariant 5 and the vulnerability audit of invariant 7 in CI.
- [ ] No market data, registry content or candidate result in the repository or in a dossier; private fixtures stay on the private side.
- [ ] Negative control: a committed data file, log or registry fails `repo-hygiene`, including one force-added despite `.gitignore`. Positive control: a synthetic fixture passes. The refused patterns live in `policy.toml` only; `test_hygiene.py` covers each.
- [ ] The three methods receive the same file, information and ceilings (time, cost, tokens for the two model variants); a test on stubs shows that each is refused access to the answers, the registry and any order, and to any network destination but the authorised model.
- [ ] Every attempt is recorded before its launch, then completed with versions, duration, calls and cost; an interrupted attempt stays in the record as a failure (A0013 invariant 8). Tests cover it without calling a model.
- [ ] No model client enters the runtime dependencies without an ADR change (A0006 invariant 5, G4).

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ea-s02-isolated-bench` |
| Plan dossier | `documentation/reviews/2026-12-29-CVN-N018-EA-S02-isolated-bench-plan.md` |
| Plan review | revision 1: session `5fcbfc97` · `meeting#287` · `REJECTED`; revision 2: session `6a16ff18` · `meeting#288` · `PASSED` |
| PR | #16 |
| PR review | revision 1: session `20207292` · `meeting#289` · `REJECTED`; revision 2: session `70919d26` · `meeting#290` · `REJECTED`, rest of B1 corrected; revision 3: pending |
| Merged | pending |
