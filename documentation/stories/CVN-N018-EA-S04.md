# Story `CVN-N018-EA-S04` — Dry run that fails cleanly

**Epic**: `CVN-N018-EA` — Initialisation and governance · **wp**: `wp#314` · **Issue**: #24 · **State**: In progress

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

One command runs every part of the judge together, on a dummy campaign, and shows that they refuse and stop cleanly.

## Scope

- In: the command, its redacted trace, the anchor of the dummy charter, what happens when an interrupted campaign is started again.
- Out: the real measure (M2), the real sealed data (`CVN-N018-ED-S04`), the approval of a judge (`CVN-N018-ED-S05`).

## Acceptance criteria

- [ ] After approval, one command shows a free refusal, one debit for two concurrent requests, and an interrupted read with no reopening and no promotion, on dummy data.
- [ ] The same run shows the four verdicts on the acceptance cases, and a replay that reproduces them (exit of M1).
- [ ] A third party reconstructs it from the redacted traces.

### Carried obligations

The two obligations copied in section 1 of the plan dossier, from `documentation/process/CLAUDE_CODE_SESSIONS.md`.

## Sensitive paths expected

Yes: a committee `pr_review` is required at PR time (G5).

## Records

| Item | Value |
|---|---|
| Branch | `feat/cvn-n018-ea-s04-dry-run` |
| Plan dossier | `documentation/reviews/2027-01-01-CVN-N018-EA-S04-dry-run-plan.md` |
| Plan review | Revision 1: `REJECTED`, session `317c7b01`, `meeting#326`: an interrupted command leaves the same counts as the planned interrupted read; four agreements do not show which cases ran. Revision 2: `PASSED`, session `4b273b0b`, `meeting#327` |
| Owner's decision (Q1) | 2027-01-01: one campaign on dummy data, run by the owner after the merge, closing hash anchored by a second PR; on condition that B1 and B2 are corrected and the revised plan is `PASSED`. Text drafted by the reviewer and sent by the owner |
| PR | #33 |
| PR review | Revision 1: `REJECTED`, session `05930833`, `meeting#328`: the command did not check the hash of the reference cases when it ran, so a changed file could give both the results and the expected answers. The run was reconstructed from the trace alone. Revision 2: `REJECTED`, session `41a009f4`, `meeting#329`: a file changed during the fetch was refused after the opening, which spent the campaign |
