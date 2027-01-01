# Story `CVN-N018-EA-S04` — Dry run that fails cleanly

**Epic**: `CVN-N018-EA` — Initialisation and governance · **wp**: `wp#314` · **Issue**: #24 · **State**: In specification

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
