# Story `CVN-N018-EA-S04` — Dry run that fails cleanly

**Epic**: `CVN-N018-EA` — Initialisation and governance · **wp**: `wp#314` · **Issue**: #24 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

One command runs every part of the judge together, on a dummy campaign, and shows that they refuse and stop cleanly.

## Scope

- In: the command, its redacted trace, the anchor of the dummy charter, what happens when an interrupted campaign is started again.
- Out: the real measure (M2), the real sealed data (`CVN-N018-ED-S04`), the approval of a judge (`CVN-N018-ED-S05`).

## Acceptance criteria

- [x] After approval, one command shows a free refusal, one debit for two concurrent requests, and an interrupted read with no reopening and no promotion, on dummy data.
- [x] The same run shows the four verdicts on the acceptance cases, and a replay that reproduces them (exit of M1).
- [x] A third party reconstructs it from the redacted traces.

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
| PR review | Revision 1: `REJECTED`, session `05930833`, `meeting#328`: the command did not check the hash of the reference cases when it ran, so a changed file could give both the results and the expected answers. The run was reconstructed from the trace alone. Revision 2: `REJECTED`, session `41a009f4`, `meeting#329`: a file changed during the fetch was refused after the opening, which spent the campaign. Revision 3: `PASSED`, session `8a0360cc`, `meeting#330` |
| Merged | 2027-01-01 (by the owner), commit `3ef1521`; CI of `main` green |
| First start | 2027-01-01, by the owner: `dry_run_refused code=root_in_git`, before any campaign was created. The owner's home folder was a git repository; it was renamed with their agreement. The refusal protects the private registry (A0009) |
| The run | 2027-01-01, by the owner, once: `result=pass`. The charter, the judge and the command (`measure`) have the hashes of `main` |
| Closing PR | #34: closing hash and trace; its review is in `documentation/reviews/2027-01-01-CVN-N018-EA-S04-closing-pr-review.md` |

### Trace of the run

```text
event=requests_raced requests=2 debits=1
event=reader_stopped openings=1 reads=0
event=second_chance_refused code=already_opened
event=second_chance_refused code=opening_incomplete
event=campaign_read campaign=dry-run charter=36e2aff78201d5433f48d53cee9288224869cf2700411d7c481e4cef731dff03 judge=6ef0531603ccadf53ac2ba60c9bc35c4b314e962b6f073af1beb168c84d252cb measure=8aeef8dcef52e27f5ae2fc2735a94b218293865365a03157cb7ba5a40d19bfae
event=requests_counted requests=5 refused=1 reserved=3 exhausted=1
event=trials_counted judged=3 failed=0 replayed=3
event=confirmation_counted authorized=1 openings=1 reads=0 confirmed=0 failed=1 planned=1
event=requests_compared expected=5 equal=5
event=verdicts_compared expected=4 equal=4
event=campaign_closed sha256=f82d86bd55869849d8fe12df74666b8aea1a44288771b8643a6c442fd08062d7
event=dry_run_ended result=pass
```

The third party of the PR review reconstructed a run of the same command from its trace alone. Two runs of the same version differ only by their closing hash.
