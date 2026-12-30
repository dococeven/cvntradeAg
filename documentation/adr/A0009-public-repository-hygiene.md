# A0009 — Public repository hygiene

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories. Amended 2026-12-30 (`CVN-N018-EF-S01`, owner's decision after the PR review `2b5ebf42`): one exception for the public address of the model provider.

## Decision

No secret, real host name, cluster name, account identifier, key or personal identifier is ever committed. No market data, derived data set, registry content or access log is ever committed either: the data sources do not allow redistribution, and a published result would feed adaptive search. Secret scanning runs before each commit and in CI.

One exception: the public address of the model provider, `api.anthropic.com`, as the constant destination in `client.py`. No other host is allowed by it.

## Invariants

1. `.env`, `local/`, database files and data files are git-ignored; only `env.example` with fake values is committed.
2. Pre-commit runs secret detection with a committed baseline, private-key detection and the forbidden-strings hook.
3. Examples use `example.invalid`. In `src/`, the address of the model provider is written once, in `client.py` (`tests/test_client.py`).
4. Test fixtures are synthetic, generated or written by hand, never cut from a market data source *(process: owner review; from `CVN-N018-EA-S02`, a CI check that a committed data file fails)*.
5. CI checks that no secret and no private file is tracked (`secrets_scan`, `private_files`), independently of local hooks.
6. The repository publishes only code, schemas, synthetic fixtures, permitted aggregates and hash anchors (`anchors/`). A candidate result is published only as an approved aggregate *(process: owner review on the PR)*.

## Alternatives rejected

A private repository (the owner chose public; hygiene is needed either way); relying on review alone (one missed commit is irreversible).

## Consequences

Data sets, the registry and access logs are built and kept on the private side.

## Rollback

On a leak of a secret: rotate first, then rewrite history. On a commit of market data: rewrite history and record the incident.

## References

- [ADR index](index.md)
- `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` (section 5, Data and Isolation)
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
