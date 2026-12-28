# A0006 — Minimal, exact-pinned dependencies; no release automation; Actions pinned by SHA

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories.

## Context

The judge decides which hypotheses are promoted, and it runs next to private market data and the trial registry. A compromised or silently changed dependency could alter a verdict or read that data. A replayed verdict is only meaningful if the environment is the one that rendered it (Need `CVN-N018`, K3).

## Decision

Exact versions in `pyproject.toml` and a committed, hash-locked `uv.lock`. Installs with `uv sync --locked`. No publishing workflow, third-party Actions pinned by SHA, base images pinned.

## Invariants

1. Every dependency in `pyproject.toml`, runtime and development, is pinned with `==`.
2. `uv.lock` is committed with hashes, and CI fails when it is out of sync (`uv sync --locked`).
3. No workflow has `packages: write`, `id-token: write` or a publish or push step (CI: `publish_permission`).
4. Every third-party `uses:` references a 40-character SHA (CI: `actions_unpinned`).
5. A direct runtime dependency is a distribution that provides a module imported by `src/`; the standard library and `cvntradeag` itself are excluded. The allowed runtime and development dependencies are listed in `policy.toml` only, not copied here; a change to either list needs an ADR in the same PR (G4). CI enforces them (`not_allowed`). No trading client and no library that places orders is ever listed (A0002 invariant 10). From the first code Story, an import check fails if `src/` imports a module whose distribution is not declared.
6. A PR that changes dependencies has a `## Dependencies` section (CI: G6) explaining why *(process: owner review of the content)*.
7. CI runs a vulnerability audit of the lockfile from the first code Story.

## Alternatives rejected

Version ranges with automatic updates (silent drift, verdicts no longer replayable); a workflow that publishes packages or images (a release pipeline to protect).

## Consequences

Manual updates. Every registry entry can name the lockfile it was judged under.

## Rollback

Superseding ADR stating the compensating control.

## References

- [ADR index](index.md)
- `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` (K3)
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
