# Architecture decision records

One file per decision (A0001). ADRs remain `draft` until an owner decision, recorded in the ADR's History line and in this index, activates them; merging a Story does not activate an ADR. A `draft` ADR may be amended in place with a History entry; an `active` ADR is changed only by a superseding ADR (A0001 invariant 2).

A0002 to A0004 are the founding decisions of the laboratory. A0001 and A0006 to A0013 are the governance decisions shared with the owner's other governed repositories, where they carry the same numbers; they are adapted to a laboratory that runs locally and has no service. A0005 is unassigned.

Amended while `draft`, on 2026-12-31: A0004, invariant 6, by `CVN-N018-EC-S02`; A0013, invariant 7, by `CVN-N018-ED-S01`. On 2027-01-01: A0013, invariant 8, by `CVN-N018-EG-S08`.

CI checks that this list equals the set of `A*.md` files (`adr_index`); a PR that changes an ADR also changes this index and `documentation/process/COMMITTEE_CONTEXT.md` (G4).

| ADR | Title | Status |
|---|---|---|
| [A0001](A0001-adrs-file-numbered-written-english.md) | ADRs are per-file, numbered, and written in English | draft |
| [A0002](A0002-agents-research-code-judges.md) | Agents research, code judges | draft |
| [A0003](A0003-one-strategy-contract-causal-positions.md) | One strategy contract: a hypothesis yields target positions, causally | draft |
| [A0004](A0004-feasibility-gate-minimum-detectable-effect.md) | Feasibility gate: no trial without a minimum detectable effect | draft |
| [A0006](A0006-minimal-exact-pinned-dependencies-release.md) | Minimal, exact-pinned dependencies; no release automation; Actions pinned by SHA | draft |
| [A0007](A0007-silent-fallback.md) | No silent fallback | draft |
| [A0008](A0008-structured-logging-market-data-results.md) | Structured logging; no market data, candidate result or registry content in logs | draft |
| [A0009](A0009-public-repository-hygiene.md) | Public repository hygiene | draft, amended 2026-12-30 (`CVN-N018-EF-S01`) |
| [A0010](A0010-story-driven-process-gated-reviews.md) | Story-driven process with gated reviews | draft |
| [A0011](A0011-openproject-orchestrator-identifiers-only.md) | OpenProject is the orchestrator; identifiers only; the laboratory never contacts it | draft |
| [A0012](A0012-committee-reviews-apply-this-repository.md) | Committee reviews apply to this repository, through the owner's governance tooling | draft |
| [A0013](A0013-governance-observability-probe-fail-closed.md) | Governance observability probe, fail-closed; judge runs export no telemetry | draft |
