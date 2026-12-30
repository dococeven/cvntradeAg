# Story `CVN-N018-EF-S01` — A refutable hypothesis from a brief

**Epic**: `CVN-N018-EF` — Research agents · **wp**: `wp#309` · **Issue**: #11 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Deliver the research agent of M0: it turns a brief into a refutable hypothesis file, or refuses it with a reason. It is developed on visible synthetic examples only.

## Scope

- In: the agent and its verification loop, the model client and its measurement, the check and score of an answer, eight visible examples, the preservation of brief, first output and corrections.
- Out: the hidden batch (`CVN-N018-EF-S02`); the script, the single call and the comparison (`CVN-N018-EG-S01`); any market data, registry or admission.

## Acceptance criteria

- [x] The agent produces a file with mechanism, contrary hypothesis, indicator, benchmark, horizon, costs, expected effect and abandonment condition, or a justified refusal. Final run, 24 attempts out of 24; `test_form`.
- [x] The brief, the first output and the human corrections are kept and linked; a correction never changes a score. `test_corrections_are_linked_and_replace_nothing`, `test_a_correction_never_changes_the_score`, on synthetic records: no real answer needed a correction.
- [x] The agent has no field and no right for admission. An added key `admission` is invalid: `test_form`, `test_loop`.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [x] The model client is one file of `src/`, the only one exempt from the lint ban on network modules; its key stays in the host process and never reaches a container or a log.
- [x] The provider's own tools (web search and the like) are disabled: they would reach destinations other than the authorised model.
- [x] The fixed input overhead per call is measured and the bound "one token is at least one byte" is checked on the chosen model, before any real call counts. The bound was refuted and became two tokens per byte (plan revision 4).
- [x] The client respects `ModelRequest.timeout`, raises `ModelError` only, and reports no usage as `None`, never as zero.
- [x] If the client is a library, an ADR change in the same PR (A0006 invariant 5, G4). Not applicable: standard library only.
- [x] Synthetic and hidden files only: no market data, no registry, no economic trial (Need, section 6).
- [x] First hidden batch, answers and correction grid prepared independently of the agent and frozen before `CVN-N018-EF-S01` starts, their SHA-256 recorded in its plan dossier. `EF-S01` uses visible examples only. Hidden files and answers stay outside the repository and out of reach of the three methods.
- [x] Every attempt recorded before launch and kept in the denominator, with its trace and cost; failures score zero; no positive conclusion if a needed trace or cost is irrecoverable; no telemetry export (A0013 invariant 8).
- [x] The scoring compares each `completed` attempt with the conditions of `batch.json` before it counts: model, call right of the method, input reservation and ceilings, cost at the prices of the batch. The reader of `CVN-N018-EA-S02` checks a trace against itself and its assignment only.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ef-s01-refutable-hypothesis` |
| Plan dossier | `documentation/reviews/2026-12-30-CVN-N018-EF-S01-refutable-hypothesis-plan.md` |
| Plan review | revision 2: session `47e40c22` · `meeting#292` · `REJECTED`; revision 3: session `98e8a12a` · `meeting#293` · `PASSED`; revision 4 (bound broken by the measurement): session `09b96107` · `meeting#294` · `PASSED` |
| Measurement | 2026-12-30: 18 texts within two tokens per byte plus 19. Before it, one measurement stopped on a refused text, and one refuted the bound of revision 3 |
| Development run | 2026-12-30, commit `ed5f3a6`: 8 assigned, 8 completed, 8 valid, 8 right; 0.45 USD |
| Final run | 2026-12-30, commit `fc2d29c`, launched once: 24 assigned, 24 completed, 24 valid, 24 right; 1.38 USD. In all 24, the verification confirmed the first draft: on these examples the loop corrected nothing |
| Cost | 1.89 USD known, and 0.20 USD held for the stopped measurement, for a budget of 40. The owner compared the cost with the provider's console before the final run, and on 2026-12-30 after it: 1.88 USD shown there |
| Replay | 2026-12-30: the replies recorded in the 32 attempts, replayed offline in the corrected agent, give the same prompts, answers and scores. Accepted by the owner in place of a new paid run |
| PR | #17 |
| PR review | revision 1: session `2b5ebf42` · `meeting#295` · `REJECTED`; revision 2: session `c1c82f75` · `meeting#296` · `PASSED` |
| Merged | 2026-12-30 by the owner, squash commit `372455d`; CI of `main` passes (run 52782719487) |
| Obligations carried | to `CVN-N018-EF-S02` and `CVN-N018-EG-S01`, in `documentation/process/CLAUDE_CODE_SESSIONS.md` |
