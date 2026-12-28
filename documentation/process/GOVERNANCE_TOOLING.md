# Governance tooling: OpenProject and the expert committee

Applies A0011 and A0012. This repository is public; the tracker and the review tooling are private. This page says how the two are connected without leaking anything. The laboratory's **code** never depends on the tooling: it has no tracker client, credential or address (A0011), and no committed file names the tooling or where it lives.

## Model

```
this repository (public)                 owner's machine                      private
┌──────────────────────────┐   make <capability>         ┌───────────────────────────┐   HTTPS   ┌─────────────┐
│ identifiers only:        │ ──────────────────────────▶ │ governance checkout        │ ────────▶ │ OpenProject │
│  Need, Epic, Story ids,  │   (.governance.mk, ignored) │  scripts, prompts, .env    │           └─────────────┘
│  wp#<n>, session id      │                             │  session records           │ ────────▶ LLM providers
└──────────────────────────┘                             └───────────────────────────┘
        GitHub Actions: no secret, never contacts the tracker
```

## What may appear in this repository

| Allowed | Never |
|---|---|
| Need id `CVN-N<nnn>`, Epic id `CVN-N<nnn>-E<x>`, Story id `CVN-N<nnn>-E<x>-S<nn>` | The tracker's address, in any form, including in error output |
| Work package number `wp#<n>` | API keys, tokens, `.env` content |
| Committee session id (8 hex characters), verdict, blockers | Session JSON files, expert prompts, retrieved knowledge |
| Meeting number `meeting#<n>` | Links or screenshots of the tracker |

## Tracker

- Tracker: OpenProject, project **`cvntradeag`** (`OP_PROJECT ?= cvntradeag` in the `Makefile`).
- One Need, `CVN-N018`; seven Epics, `CVN-N018-EA` to `CVN-N018-EG`; Stories belong to Epics.
- Each of them is a work package (`wp#<n>`) and has one GitHub issue in this repository, titled `[Need]`, `[Epic]` or `[Story]`, then its identifier (A0011 invariant 6).
- Only identifiers appear in this repository: ids, `wp#<n>`, `meeting#<n>`, issue numbers. No tracker address, link or screenshot (A0011 invariant 1).

## What the tooling must provide

The same wiring as the owner's other governed projects: one command per capability, called by `scripts/gov.sh`.

| Capability | Make target | Used by | Notes |
|---|---|---|---|
| Governance observability probe (contract below) | `make obs-check` | every skill, first step | Fails until the tooling meets the contract; that failure blocks the skills (A0013) |
| Committee run, `plan_review` or `pr_review`, with this repository's `documentation/process/COMMITTEE_CONTEXT.md` ahead of the dossier | `make committee ARGS="..."` | `/committee-review` | Returns a verdict, an 8-hex session id, blockers and a cost. The session record stays private |
| Meeting logging of a committee session, linked to the Story | `make meeting ARGS="..."` | `/committee-review` | Returns the meeting number written in the verdict block |
| Story state change, with verdict and evidence | `make story-state ARGS="..."` | `/story-advance` | States of `STORY_WORKFLOW.md`; refuses a second Story in progress |
| Story creation under an Epic | `make story-create ARGS="..."` | `/create-story` | Returns the Story id and `wp#<n>` |
| Work package for an existing GitHub issue (Need, Epic or Story) | `make story-import ARGS="..."` | `/create-story`, when the issue already exists; the owner, for the Need and the Epics | Never creates an issue |
| Work package fields synchronised (for example the version) | `make story-sync ARGS="..."` | the owner's requests | Dry run first |

The tooling reads its own tracker credential from its own private location; the credential is never copied into this working tree, never exported in the agent's shell, never printed (A0011 invariant 4).

## Location: `.governance.mk`

The `Makefile` includes an optional, **git-ignored** `.governance.mk` that sets where the tooling lives:

```make
# .governance.mk — private, never committed
GOV_DIR := /path/to/the/governance/tooling
# One command per capability, run from GOV_DIR by scripts/gov.sh
GOV_OBS_CHECK    := <command>
GOV_COMMITTEE    := <command>
GOV_STORY_CREATE := <command>
GOV_STORY_IMPORT := <command>
GOV_STORY_SYNC   := <command>
GOV_STORY_STATE  := <command>
GOV_MEETING      := <command>
```

- Created by the owner on each clone that may run governance targets. `OP_PROJECT` is exported to every command: a command must not hard-code another project. `scripts/gov.sh` also exports `CVNTRADEAG_ROOT`, the root of this working tree.
- Without it, governance targets and `make obs-check` refuse loudly. `scripts/gov.sh` refuses with `event=gov_refused capability=<name> reason=<no_governance_mk|governance_dir_missing|capability_not_configured|unknown_capability|forbidden_strings_unavailable|output_filter_failed>`.
- Never print, commit or quote its value; refer to it as `$(GOV_DIR)`.
- Output of every capability but the probe goes through `scripts/gov.sh`'s filter: the tooling's location is shown as `<governance>`, and any line containing a string of the git-ignored `.forbidden-strings` is masked. Without a usable list (missing, unreadable or empty) the command is not run; a failure of the filter is an error. The probe passes on only `event=` lines.

Also, once per machine: create `.forbidden-strings` (git-ignored), one string per line (the tracker's, collector's and Grafana's host names, the tailnet name, account identifiers), and run `make hooks`. The forbidden-strings hook fails closed without that file. Never put the tracker's key in this repository's `.env`, the shell profile or GitHub settings.

## Probe contract of `make obs-check`

`make obs-check` runs `scripts/gov.sh obs-check`, which runs `scripts/gov_probe.py` around the command `GOV_OBS_CHECK`:

1. `gov_probe.py` generates the `probe_id` (a random UUID) and calls `GOV_OBS_CHECK [ARGS] --probe-id <uuid>` from `GOV_DIR`, under an outer timeout of 75 s (`GOV_OBS_TIMEOUT`).
2. The command emits one synthetic `governance_probe` event carrying that `probe_id` through the collector, with the service name `cvntradeag-governance` (set in the owner's `.governance.mk`): a probe is never counted as an event of the laboratory (A0013 invariant 3).
3. The command queries Loki for that `probe_id` until found or until its own timeout of 60 s.
4. It exits 0 and prints `event=governance_probe result=found probe_id=<the same uuid>` only when the event was read back. Otherwise it exits non-zero.

`gov_probe.py` accepts success only with exit 0 **and** that exact line with the id it generated. A different id, a stale success line, a malformed id, a non-zero exit or a hung command is refused with `event=gov_refused capability=obs-check reason=<reason>`. There is no default success. Tests: `make script-tests`.

The collector is reached from the owner's machine, by the means the owner starts before any skill. Without it the probe fails; restore the path and run `make obs-check` again.

## Manual fallback

When `.governance.mk` is absent or a capability refuses:

1. The owner creates the Story in the tracker and gives the agent its id and `wp#<n>`.
2. The owner or the agent opens the GitHub issue, titled with the Story id.
3. Committee reviews run from the owner's governance checkout with `COMMITTEE_CONTEXT.md` ahead of the dossier; the owner gives the agent the session id and meeting number.
4. State changes are made by the owner in the tracker.

Once every capability is configured, `/create-story`, `/story-advance` and `/committee-review` replace these manual steps.

## Rules for the coding agent

- Run governance targets only inside the `create-story`, `story-advance` and `committee-review` skills, which are user-invoked and ask for the owner's approval before any write.
- Never read, print or copy anything from the governance checkout other than the verdict fields of a session.
- Evidence strings contain PR numbers, commit SHAs, session ids and meeting numbers. No addresses.
- Never send market data, registry content or a candidate result to the committee: dossiers hold approved aggregates only (A0012 invariant 4).

## Threats considered

| Threat | Control |
|---|---|
| A workflow change or a fork pull request exfiltrates the tracker key | No secret exists in this repository's GitHub settings; no workflow contacts the tracker |
| The address leaks through a commit, PR body or pasted log | Identifiers-only rule, output masking, `forbidden-strings` hook, CodeRabbit instruction |
| The coding agent reads the key | Key lives outside this working tree; `.claude/settings.json` denies reading `.governance.mk`, `.env` and `.forbidden-strings` |
| A dossier sent to an LLM provider contains private data or market data | Dossiers are public documents by construction (A0012 invariant 4) |
| Private prompts or reference material become public | Session records stay in the governance checkout and in the tracker |
| The key is stolen from the owner's machine | Dedicated tracker account limited to this project, not an administrator account; key rotated on suspicion |

The tracker's address is not a strong secret: a public host name can be found by other means. The controls that matter are on the tracker itself (see below). Not advertising the address here is a precaution, not the protection.

## Tracker-side checklist (owner)

- A separate project `cvntradeag`, with the same Need, Epic and Story types, statuses, workflow and custom fields as the owner's other projects.
- A dedicated non-administrator account, member of that project only, used for the API key of this project's tooling.
- Authentication required for every page and for the API; no public project; self-registration disabled; two-factor authentication on human accounts.
- Custom field holding the GitHub issue link filled for the Need, each Epic and each Story.

## What the governance repository must provide

Tracked as Stories in the governance repository, not here: the seven capabilities above, each runnable with `OP_PROJECT=cvntradeag`, a committee context taken from this repository's `COMMITTEE_CONTEXT.md`, and an OTLP entry point with authentication reachable from the owner's machine, where the probe runs.
