# A0007 — No silent fallback

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories.

## Decision

Invalid configuration, an invalid charter or hypothesis specification, a data defect, an exhausted budget or an interrupted run produces an explicit error or failure state, never a default.

## Invariants

1. Configuration and the campaign charter are validated before anything runs; a missing required value stops the process naming the variable, never its value.
2. Charters and hypothesis specifications are validated against a strict schema; unknown fields are rejected (A0003 invariant 8).
3. A data defect (a failed checksum, a missing file, a schema mismatch, an unknown instrument, a gap outside the registered tolerance) stops the run with a code. Nothing is repaired, filled or dropped implicitly: any fill, exclusion or valuation rule is a registered protocol constant.
4. A run found interrupted is recorded as failed and is not resumed or retried automatically. An interrupted opening of sealed data is never repeated (A0002 invariant 7).
5. A missing access log, a failed reconciliation or an integrity failure blocks the verdict; it is never downgraded to a warning (A0002 invariant 8).
6. No `except` swallows an error without emitting an event and re-raising or returning an error state. Ruff rules `BLE001` (blind except) and `S110` (`try`-`except`-`pass`) enforce the common cases from the first code Story; other cases *(process: code review on the PR)*.

## Alternatives rejected

Best-effort defaults (hide misconfiguration and data defects); forward-filling missing data by default (creates returns that never existed); automatic retry of a failed run (spends a trial twice and hides the failure).

## Consequences

More explicit failure states; a campaign can stop on a data defect that a tolerant pipeline would have absorbed.

## Rollback

Not applicable; individual optional defaults are registered protocol constants.

## References

- [ADR index](index.md)
- `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` (sections 3 and 5)
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
