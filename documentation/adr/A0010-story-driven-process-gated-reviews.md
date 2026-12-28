# A0010 — Story-driven process with gated reviews

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories.

## Decision

Stories through the eight states of `STORY_WORKFLOW.md`; a plan dossier reviewed before implementation; every change through a PR, squash-merged by the owner.

## Invariants

1. No commit on `main` other than squash merges of pull requests, except the owner's initial commit of an empty repository. The owner's break-glass merge (`GITHUB_SETUP.md`) is the only exception to invariant 3, and is followed by a recorded `chore(break-glass)` PR.
2. PR title is a conventional commit and references a Story id unless labelled `docs`, `chore` or `trivial`.
3. A PR that changes a `code` path of `.github/guardrails/policy.toml` references a plan dossier of the same Story whose verdict line is `PASSED`, or `REJECTED` or `INCONCLUSIVE` with the owner's waiver (CI: G3).
4. One Story `In progress` at a time *(process: the tracker's state history)*.
5. The agent never merges and never pushes to `main`.

## Alternatives rejected

Direct commits for small changes (hide changes from review); a lighter process (one process for all of the owner's projects).

## Consequences

Overhead on trivial changes, mitigated by label exemptions. The process governs the laboratory's code; a campaign has its own, stricter lifecycle (A0002, A0004).

## Rollback

Lighten gates through a superseding ADR; the PR-only rule stays.

## References

- [ADR index](index.md)
- `documentation/process/STORY_WORKFLOW.md`
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
