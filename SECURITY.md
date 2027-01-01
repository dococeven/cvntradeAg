# Security policy — cvntradeAg

## Reporting a vulnerability

Report vulnerabilities **privately** through GitHub: open the repository's **Security** tab and choose **Report a vulnerability** (private security advisory). Do not open a public issue, pull request or discussion for a suspected vulnerability.

Include what you found, how to reproduce it, and its impact. Do not include real secrets, keys, market data or private results in the report; describe them instead.

Status: **first code: the isolated bench, the agent of M0 and the methods of M1b, and the judge's registry on dummy data.** There is no released version and nothing is deployed: the laboratory runs locally, places no order and holds no venue credential. Reports about the bench's isolation and the governance layer (guardrails, CI, hooks) are welcome.

## Threat model

cvntradeAg decides which research hypotheses are promoted. Its inputs are written largely by AI agents, and its main risk is not theft but a wrong decision that looks rigorous: a false promotion, a look-ahead, or evidence that was seen before it was supposed to be.

| Threat | Controls |
|---|---|
| An agent reads market data, the registry or sealed data, and adapts its proposals to them | Agents receive briefs, specifications, code and approved summaries only; the registry and the data live outside agent workspaces; the agent-facing package cannot import the data layer (A0002 invariants 2 and 4) |
| A method of M0 or M1b reads the answers, the registry or another attempt, reaches the network or places an order | Container without network, privileges or environment, whose only mount is an export of the method's committed code; two accepted messages, model call and result, and in M1b a third one, a list of proposals answered by the judge outside the container; proofs in `tests/controls/` (A0002 invariants 2 and 10) |
| The key of the model provider leaks, or is used to spend without control | Read from a private file outside any git tree; passed to a child process on its standard input only; never in a container, argument, environment, record or log (sentinel tests); a dedicated key with its own spend limit; cumulative budget checked before each launch |
| Strategy code written by an agent reads files or the network next to the data | Strategy code runs only as a reviewed, pinned version, without general file or network access, and returns validated target positions only (A0002 invariant 3) |
| Repeated or adaptive trials produce a false promotion | Feasibility gate before any trial; atomic debit before evaluation; closed trial, error and compute budgets; the judge qualified at campaign level; no second confirmation look (A0004) |
| Look-ahead in a strategy or in the data | Truncation test and causal reference for every family; point-in-time universe; one execution convention; benchmark on the same calendar (A0003) |
| Sealed confirmation data is read before its authorised opening, or twice | Absent from the machine until the opening; a data reader separate from the judge; an access log independent of the registry; reconciliation before any verdict (A0002 invariants 7 and 8) |
| A charter or a result is changed after the fact | Private append-only registry written by the judge only; charter hash on the default branch before the first trial, closing hash afterwards (A0002 invariants 4 and 5; `anchors/`) |
| Market data is committed to this public repository, against the sources' terms of use | Ignore rules; `private_files` in CI, which fails on data files, logs, registries and attempt records, even force-added; synthetic fixtures only (A0009) |
| Market data or candidate results are sent to a model provider, by an agent or in a committee dossier | The agent-facing package cannot import the data layer; dossiers hold approved aggregates only (A0002 invariant 2, A0012 invariant 4) |
| A compromised or changed dependency alters a verdict or reads private data | Exact pins and hashes in `uv.lock`; allowed list in `policy.toml`; updates only through a reviewed PR with `## Dependencies`; vulnerability audit (A0006) |
| A promotion is read as permission to trade | No order endpoint, trading client or venue credential anywhere; a promotion permits confirmation only; neither conclusion of the Need authorises trading (A0002 invariant 10, A0004 invariant 8) |
| A pull request weakens the checks that judge it | `scripts/guardrails_gate.py` requires both the base commit's evaluator and policy (applicable) and the PR's (candidate) to pass; G5 committee review of sensitive paths; owner checklist for control files; manual owner merge |
| The tracker's address or a credential leaks through a commit, a PR or a pasted log | Identifiers only; output masking in `scripts/gov.sh`; forbidden-strings hook; no secret in GitHub settings (A0011) |

## Residual risks accepted

| Risk | Why it is accepted | Source |
|---|---|---|
| Sealed data is downloaded outside the data reader | No local mechanism can prevent it and the access log would not show it; one operator holds every human role, so independence is mechanical, not personal | A0002, consequences; Need, section 5 |
| The files of a campaign are replaced: folder deleted and opened again, both files rewritten, an older copy put back, another account or machine | The hashes show an edit or a gap, not a careful forgery, nor the removal of the last lines. The access log put back to empty is not seen from the commit of an opening until the registry records a later line, a reader killed in between included. Accepted on dummy data only; an independent copy of the last hashes is an obligation of `CVN-N018-ED-S05` | Plan of `CVN-N018-ED-S01`, §3.7 |
| An old local copy of `main` hides that a charter was superseded or a campaign closed | The judge has no network; the command that opens a campaign fetches first and stops if it cannot (`CVN-N018-EA-S04`) | Plan of `CVN-N018-ED-S01`, §3.7 |
| A flaw of the judge that no control exercises | Negative and positive controls run before trials; the decisive statistics of the first campaign are recomputed independently | A0002; Need, K3 |
| A look-ahead the truncation test cannot see, such as a data vendor's revised history | Dated inventories, checksums and a recorded data version per verdict | A0003, consequences |
| Planted effects that do not resemble a real one | Several shapes are planted: persistent, episodic, concentrated | A0004, consequences |
| A flaw of the kernel or of Docker lets a method leave its container | For M0 the method's code is reviewed, the files are synthetic and no sealed data is on the machine | Plan of `CVN-N018-EA-S02`, R1 |
| A data file renamed to an accepted extension is committed | The check reads names, not content; the owner reviews fixtures | A0009 invariant 4 |
| The repository's forbidden-strings hook is local only (CI cannot hold the private list) and `--no-verify` bypasses it | CodeRabbit instructions and a search before each PR; `secrets_scan` and `private_files` run in CI | Governance layer |
| Claude Code can read `local/` through the shell despite the deny rules (they match command text only) | `local/` holds development material only; the live registry, access logs and market data live outside the working tree | A0002 invariant 4 |
| A PR can edit the workflow file that judges it | "Require workflows to pass" is an organization or enterprise ruleset rule, unavailable on a personal-account repository. Mitigation: the gate's applicable evaluation, the G5 review of `.github/` and `scripts/`, checks pinned to GitHub Actions, and the owner checklist of `documentation/process/GITHUB_SETUP.md`. A PR that disables the gate is caught only if the owner applies the checklist | `GITHUB_SETUP.md`, residual R10 |
| The bootstrap PR is judged without an applicable policy | Its base is the initial commit; the gate fails by construction and the owner's review is the control. It is the only such PR | `GITHUB_SETUP.md`, bootstrap exception |
| The owner can edit or disable the ruleset (empty bypass list notwithstanding) | Single-owner model; any bypass follows the break-glass procedure and is recorded within one working day | `GITHUB_SETUP.md` |
| Evidence and waiver lines are self-attested | CI checks format, Story, reviewed commits, dossier digest and verdict; the owner checks that the session exists before merging | A0012 invariant 3 |

## Before the first campaign

Each item has a recorded proof (test run, registry record or PR) before the first economic trial (`CVN-N018-EG`).

- [ ] The judge release is qualified: false promotion per campaign at most 5 % and power at the declared minimum detectable effect at least 80 %, with simultaneous bounds (Need, K1).
- [ ] The reception test of the registry and the data reader passes (on dummy data: `tests/controls/test_reception.py`; again with the real reader): a too-weak hypothesis, two concurrent requests for the last slot and a confirmation interrupted after reading give a refusal without debit, one reservation, one opening and no promotion.
- [ ] Nothing dated 2026-05-01 or later is on the machine; the confirmation period is disjoint from every research period.
- [ ] A strategy attempting a file or network access fails; a deliberately leaking strategy fails the truncation test.
- [ ] The charter hash is in `anchors/anchors.txt` on the default branch before the first trial, and CI refuses an edit of an existing anchor.
- [ ] The usage rights of each data source are recorded with their date and re-checked.
- [ ] Agent workspaces contain no market data, no registry and no access log.
- [ ] The repository contains no market data, host name, key or private string; the forbidden-strings hook and the secret scan pass.
