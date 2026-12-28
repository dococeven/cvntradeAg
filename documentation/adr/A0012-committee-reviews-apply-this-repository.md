# A0012 — Committee reviews apply to this repository, through the owner's governance tooling

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories.

## Decision

Plan dossiers are reviewed before implementation, and PRs on sensitive paths before merge. Reviews run through the owner's private governance tooling with this repository's `COMMITTEE_CONTEXT.md`. The committee is advisory; the owner decides.

## Invariants

1. Every plan dossier ends with a verdict block: `PASSED`, `REJECTED` or `INCONCLUSIVE`, date, 8-hex session id, meeting number, blockers, owner's decision, and an optional waiver line in the format of guardrail G3.
2. `REJECTED` and `INCONCLUSIVE` block the next step until a re-run gives `PASSED` or the owner writes a waiver in the dossier. G3 enforces it on PRs. The owner's break-glass merge is the only exception to this invariant and to invariant 3, recorded as in A0010 invariant 1.
3. A PR that changes a `sensitive` path of `.github/guardrails/policy.toml` carries a `committee_review` evidence block for a `pr_review` session, bound to the Story and to the reviewed commit; a code change after that commit invalidates it (CI: G5). That the session exists and covers that diff is checked by the owner before merging *(process: owner merge)*.
4. Dossiers are self-contained and public: nothing that may not be sent to an external model provider. A dossier never contains market data, registry content or a candidate result that is not an approved aggregate (A0009).
5. Session records, prompts and retrieved knowledge are never committed.
6. Each session is logged as a meeting linked to the Story before the Story changes state *(process: the meeting number in the verdict block)*.
7. The committee reviews plans, code and protocols. It never renders or changes a research verdict: `INFEASIBLE`, `KILL`, `INCONCLUSIVE` and `PROMOTE` come from the judge alone (A0002 invariant 1). The committee's own verdict vocabulary (`PASSED`, `REJECTED`, `INCONCLUSIVE`) applies to dossiers only.

## Alternatives rejected

Owner-only review (no second perspective); a committee vote on research results (reintroduces judgement where the registered rule decides).

## Consequences

Dependence on the private tooling. Two vocabularies coexist: the committee's, for dossiers, and the judge's, for hypotheses.

## Rollback

Superseding ADR.

## References

- [ADR index](index.md)
- `documentation/process/STORY_WORKFLOW.md`, `documentation/process/COMMITTEE_CONTEXT.md`
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
