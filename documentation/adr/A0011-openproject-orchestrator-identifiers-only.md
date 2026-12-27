# A0011 — OpenProject is the orchestrator; identifiers only; the laboratory never contacts it

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories.

## Decision

OpenProject tracks the Need, the Epics and the Stories; GitHub holds code and reviews; they are linked by identifiers only. The laboratory's code has no OpenProject client, credential or address.

## Invariants

1. No OpenProject address, link or screenshot appears in any committed file, commit message, pull request, issue or comment of this repository.
2. This repository has no GitHub Actions secret and no workflow that contacts OpenProject.
3. No Story work starts without a Story in the active OpenProject version whose state allows it; state changes are made only through the governance tooling, each with a verdict and evidence *(process: the tracker's state history)*.
4. The OpenProject credential is read by the governance tooling from its own private location; it is never copied into this working tree, never exported in the shell used by the coding agent, and never printed *(process: the governance tooling's own checks)*.
5. Tool output pasted into a pull request or issue is checked for addresses first; the local forbidden-strings pre-commit hook is installed on every clone that has access to the governance tooling *(process: `make hooks`)*.
6. A GitHub issue exists for the Need, each Epic and each Story, and carries its identifier in the title; the link from OpenProject to GitHub is stored in OpenProject, never the reverse.
7. No source file under `src/` references OpenProject, its API or a tracker credential.

## Alternatives rejected

GitHub Issues as tracker (splits the owner's portfolio); a tracker client in the laboratory (a credential next to the judge for no research benefit).

## Consequences

Two systems to keep aligned; the governance tooling does it.

## Rollback

Superseding ADR.

## References

- [ADR index](index.md)
- `documentation/process/GOVERNANCE_TOOLING.md`
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
