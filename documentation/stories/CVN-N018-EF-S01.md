# Story `CVN-N018-EF-S01` — A refutable hypothesis from a brief

**Epic**: `CVN-N018-EF` — Research agents · **wp**: `wp#309` · **Issue**: #11 · **State**: In progress (plan back in review since 2026-12-30: no implementation before revision 4 is `PASSED`; the tracker has no transition back to `In specification`)

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Deliver the research agent of M0: it turns a brief into a refutable hypothesis file, or refuses it with a reason. It is developed on visible synthetic examples only.

## Scope

- In: the agent and its verification loop, the model client and its measurement, the check and score of an answer, eight visible examples, the preservation of brief, first output and corrections.
- Out: the hidden batch (`CVN-N018-EF-S02`); the script, the single call and the comparison (`CVN-N018-EG-S01`); any market data, registry or admission.

## Acceptance criteria

- [ ] The agent produces a file with mechanism, contrary hypothesis, indicator, benchmark, horizon, costs, expected effect and abandonment condition, or a justified refusal.
- [ ] The brief, the first output and the human corrections are kept and linked; a correction never changes a score.
- [ ] The agent has no field and no right for admission.

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md`:

- [ ] The model client is one file of `src/`, the only one exempt from the lint ban on network modules; its key stays in the host process and never reaches a container or a log.
- [ ] The provider's own tools (web search and the like) are disabled: they would reach destinations other than the authorised model.
- [ ] The fixed input overhead per call is measured and the bound "one token is at least one byte" is checked on the chosen model, before any real call counts.
- [ ] The client respects `ModelRequest.timeout`, raises `ModelError` only, and reports no usage as `None`, never as zero.
- [ ] If the client is a library, an ADR change in the same PR (A0006 invariant 5, G4).
- [ ] Synthetic and hidden files only: no market data, no registry, no economic trial (Need, section 6).
- [ ] First hidden batch, answers and correction grid prepared independently of the agent and frozen before `CVN-N018-EF-S01` starts, their SHA-256 recorded in its plan dossier. `EF-S01` uses visible examples only. Hidden files and answers stay outside the repository and out of reach of the three methods.
- [ ] Every attempt recorded before launch and kept in the denominator, with its trace and cost; failures score zero; no positive conclusion if a needed trace or cost is irrecoverable; no telemetry export (A0013 invariant 8).
- [ ] The scoring compares each `completed` attempt with the conditions of `batch.json` before it counts: model, call right of the method, input reservation and ceilings, cost at the prices of the batch. The reader of `CVN-N018-EA-S02` checks a trace against itself and its assignment only.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ef-s01-refutable-hypothesis` |
| Plan dossier | `documentation/reviews/2026-12-30-CVN-N018-EF-S01-refutable-hypothesis-plan.md` |
| Plan review | revision 2: session `47e40c22` · `meeting#292` · `REJECTED`; revision 3: session `98e8a12a` · `meeting#293` · `PASSED`; revision 4 (bound broken by the measurement): pending |
| PR | |
| PR review | |
| Merged | |
