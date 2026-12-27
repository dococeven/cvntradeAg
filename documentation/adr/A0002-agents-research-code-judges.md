# A0002 — Agents research, code judges

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Revised the same day after review: private registry, sandboxed strategy code, custody of sealed data, mechanical separation of lock and launch.

## Context

An agent that proposes a hypothesis, writes its evaluation and reads its confirmation data will find false positives quickly. The pilot of 2026-12-26 showed the opposite arrangement working: a frozen judge refused a thirteenth trial and was corrected twice by its negative control before any trial ran. The pilot also showed two gaps. Strategy code written by an agent runs next to the data, and one operator holds every human role, so independence cannot rest on people.

## Decision

Research and judgement are separate powers. Agents propose hypothesis specifications, write strategy code and criticise protocols. A deterministic, versioned judge admits trials, simulates execution, applies the registered tests and writes the verdict. A data reader separate from the judge has custody of sealed data. Independence is enforced by mechanisms, not by roles.

## Invariants

1. The verdict is computed by code from registry inputs; no field of a verdict is copied from a model output. The committee can challenge a protocol; it cannot change a verdict. Checked by a test that renders verdicts with all model access disabled.
2. Agents never read market data, the live registry or access logs. They receive briefs, specifications, code and approved summaries. Checked by the skills' declared tool scope and an import-boundary rule on the agent-facing package.
3. Strategy code runs only as a reviewed, pinned version, without general file or network access, and returns nothing but validated target positions. Checked by a test in which a strategy attempting a file or network access fails.
4. The registry is private, append-only and written by the judge only. It lives outside this repository and outside agent workspaces. Each campaign's charter hash is committed to the repository's anchors file (`anchors/anchors.txt`) before its first trial, and its closing registry hash afterwards.
5. The owner approves the campaign lock. The judge starts only from a charter whose hash is already in the anchors file on the default branch; no manual launch path exists. Checked by a test that an unanchored charter is refused.
6. The trial debit is atomic and precedes evaluation. A duplicate request returns the recorded state without re-execution; an exhausted budget blocks. Checked by a test with two concurrent requests for the last slot: exactly one reservation.
7. Sealed confirmation data is absent from the machine until its authorised opening. The data reader fetches it once, verifies checksums and writes an access log independent of the registry. A second opening, or a retry after an interrupted opening, is refused and yields no promotion.
8. The registry and the access log are reconciled before any verdict is released. A missing log blocks execution; an integrity failure invalidates the run and blocks promotion.
9. A change to the judge, the data reader, the controls or a protocol constant is a `sensitive` path and needs a committee review *(process: `committee_review` evidence block on the PR)*. A protocol amendment is allowed only while the campaign registry is empty; it is hashed and recorded with its reason.
10. The laboratory places no order and holds no venue credential. Checked by the absence of any order endpoint in the dependency allow-list.

## Alternatives rejected

- A statistician agent rendering verdicts — non-reproducible, and it shares the proposing model's biases.
- A public registry in this repository — exposes candidate performance to agents and to adaptive search; hash anchors give verifiability without disclosure.
- A lock approver and a launch authority who are different people — the project has one operator; a control nobody can perform is not a control.

## Consequences

Agents cannot produce a false promotion; they can only spend a trial. The judge and the data reader become the critical components, which is why controls run before trials. A reader of the public repository can verify that a charter predates its results, not the results themselves. Residual risks: a flaw the controls do not exercise; a download of sealed data outside the reader, which no local mechanism can prevent and which the access log would not show.

## Rollback

Supersede with an ADR that names the new verdict authority; registry entries keep the judge version that rendered them.

## References

- [ADR index](index.md)
- `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` (K2, K3, K4)
- Pilot report, 2026-12-26: protocol, two amendments, twelve trials, two confirmations
