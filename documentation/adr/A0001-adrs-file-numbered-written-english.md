# A0001 — ADRs are per-file, numbered, and written in English

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories.

## Context

Decisions are taken in conversation and with AI agents; reviews need a stable, citable statement of each decision and its rules.

## Decision

One Markdown file per decision in `documentation/adr/`, named `A<NNNN>-<kebab-slug>.md`, from `TEMPLATE_adr.md`, listed in `index.md`, in English.

## Invariants

1. Each ADR has an `Invariants` section. Each item is either a code or configuration invariant, checkable by reading the repository, or a process invariant marked *(process)*, which names its proof artefact: a CI check, a PR record (including the owner's review recorded on the PR), a registry or runbook record, or a dossier.
2. Numbers are never reused or renumbered. A changed decision of an `active` ADR is a new ADR that supersedes the old one. A `draft` ADR may be amended in place: its History line names the Story and the decision that amended it, and the index records the amendment. An ADR becomes `active` only by an owner decision recorded in its History line and in the index; merging a Story activates nothing *(process: owner review; deletions and renames are visible to `adr_index`)*.
3. The index lists exactly the ADR files (CI: `adr_index`), and a PR that changes an ADR also changes the index and `COMMITTEE_CONTEXT.md` (CI: G4).
4. ADRs are written in English *(process: owner review)*.
5. An ADR states decisions and invariants. Patterns, versions, parameters and file formats live in `policy.toml`, the campaign charter or configuration, and the ADR refers to them instead of copying them *(process: owner review of each ADR change, G4)*.

## Alternatives rejected

One monolithic file (unbounded, noisy diffs); decisions in issues and PR threads (not versioned with the code).

## Consequences

Citable decisions; small writing cost. The governance ADRs keep the numbers they have in the owner's other governed repositories (A0001, A0006 to A0013); A0005 is unassigned here.

## Rollback

Stop adding ADRs; existing files remain as a record.

*Note: CI's index check globs `documentation/adr/A[0-9]*.md`.*

## References

- [ADR index](index.md)
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
