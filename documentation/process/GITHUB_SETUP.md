# GitHub setup

The **target configuration** of the repository's GitHub settings, applied by the owner after the PR of Story `CVN-N018-EA-S01` merges. This file says what the settings must be; it never records that they are applied. The evidence of application (pre-change capture, applied and observed values, proofs) is recorded in a comment on the Story's issue, sanitised as below, never in this file. A departure of the applied configuration from this target is corrected by a PR that changes this file, decided by the owner.

The agent never changes these settings: `.claude/settings.json` denies it `gh api` calls on rulesets and branch protection.

## Identity model

The coding agent opens pull requests under the **owner's GitHub identity**, as in the owner's other governed repositories. The author of a pull request cannot approve it, so a required approval or a required code-owner review would block every PR. Therefore:

- required status checks, not required approvals;
- **no required `CODEOWNERS` approval**, and no `CODEOWNERS` file;
- merge is **manual, by the owner**, after checking the committee sessions (A0012 invariant 3);
- the agent never merges and never pushes to `main` (A0010 invariant 5), enforced by the deny rules of `.claude/settings.json` (`gh pr merge`, `git push` to `main`, ruleset and branch-protection calls). These rules match command text only (R9); the owner's merge remains the control.

## Merge settings

- **Squash merge only**; merge commits and rebase merges disabled.
- Default squash commit message: the PR title and body.
- Delete head branches after merge.
- Auto-merge disabled.

## Ruleset on `main`

One repository ruleset named `main`, targeting the default branch, enforcement **Active**. Repository rulesets are available on public repositories with GitHub Free.

- restrict deletions; block force pushes;
- require a pull request before merging, with **0** required approvals;
- require status checks to pass, each with source **GitHub Actions**, and **branches up to date before merging** (strict mode):
  - `guardrails` (`.github/workflows/pr-workflow-guardrails.yml`),
  - `repo-hygiene` (`.github/workflows/ci.yml`),
  - `qa` (`.github/workflows/ci.yml`);
- require linear history;
- **bypass list: empty**. No one bypasses the ruleset in normal operation. The owner keeps the administrative power to edit or disable the ruleset; that power is the reason break-glass is recorded.

**Strict mode and evidence.** A PR behind `main` must be updated before merge. The update moves the head, so a `committee_review` evidence block bound to the previous head no longer validates (G5) and the `pr_review` is run again. Update the branch from `main` before requesting the `pr_review`.

Paths and guardrail rules are defined only in `.github/guardrails/policy.toml`.

## Applicable and candidate policy

The job `guardrails` runs `scripts/guardrails_gate.py`:

- **applicable**: the evaluator and policy of the PR's base commit (`github.event.pull_request.base.sha`);
- **candidate**: the evaluator and policy of the PR's head commit (`github.event.pull_request.head.sha`);
- each extracted from its own commit with `git archive`; the synthetic merge commit (`GITHUB_SHA`) is never used as either;
- each called only with the evaluator interface frozen at this repository's bootstrap (`--policy`, `--repo`, and `PR_TITLE`, `PR_BODY`, `PR_LABELS`, `BASE_SHA`, `HEAD_SHA`). Changing that interface takes two PRs: one adds the new interface and keeps the old, the next uses it;
- each with a timeout (`GUARDRAILS_TIMEOUT`, 120 s initially);
- the gate passes only if both evaluations pass; a failure, a crash, a timeout, a missing evaluator or policy is a failure.

The committee evidence is bound to the head SHA. The `qa` job may test the synthetic merge commit.

**Bootstrap exception.** The PR of Story `CVN-N018-EA-S01` brings the gate itself: its base, the initial commit, holds no policy, so the gate reports `reason=no_applicable_policy` and fails by construction. It is the only such PR. The owner merges it only if all of these hold, and records them on the Story's issue:

- [ ] `applicable` fails with `no_applicable_policy` and nothing else, and `git ls-tree -r --name-only <base SHA>` shows that the base holds no policy. The reason code alone is not proof: an extraction error could carry it too;
- [ ] `candidate` passes G1 to G6 on the PR's head;
- [ ] `repo-hygiene` passes;
- [ ] the committee's `plan_review` and `pr_review` are obtained, and the evidence block of the second matches the PR's current head;
- [ ] the exception is recorded with the PR number and the base and head SHAs, for this PR only.

The ruleset is applied after it merges. Every later PR is judged by the policy of `main`.

## Residual R10 and the owner checklist

A ruleset on a personal-account repository cannot require a workflow from the default branch: "Require workflows to pass" is an organization or enterprise rule (checked 2026-12-23 for the owner's other governed repositories against <https://docs.github.com/en/enterprise-cloud@latest/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets>; re-checked when the ruleset is applied here). With `pull_request`, the workflow file comes from the PR, so a PR can still change the workflow that judges it. R10 is accepted as a residual risk (`SECURITY.md`).

Mitigation: `.github/` and `scripts/` are `sensitive` (G5 committee review), the checks are pinned to GitHub Actions, and the owner applies this checklist before merging a PR that changes `.github/workflows/`, `.github/actions/`, `.github/guardrails/`, `scripts/guardrails.py`, `scripts/guardrails_gate.py`, `scripts/hygiene.py`, `scripts/check_pins.py`, `scripts/gov.sh` or `scripts/gov_probe.py`:

- [ ] (for the PR of `CVN-N018-EA-S01` only, the five conditions of the bootstrap exception above replace this line) the log of the job `guardrails` shows `evaluation=applicable sha=<the PR's base SHA> outcome=PASS` and `evaluation=candidate sha=<the PR's head SHA> outcome=PASS`;
- [ ] the workflow diff neither removes nor weakens the gate step, its conditions or its trigger types;
- [ ] the three required checks are still reported by GitHub Actions under their names;
- [ ] the committee `pr_review` evidence block matches the current head.

The same checklist is in `.github/PULL_REQUEST_TEMPLATE.md`.

## Break-glass

Only when a broken required check blocks its own fix:

1. The owner adds the repository admin role to the bypass list, mode **For pull requests only** (no direct push).
2. The owner merges the fix PR; the bypass is recorded in the PR and the audit log.
3. The owner removes the bypass entry immediately after the merge; the bypass list is empty again.
4. Within one working day, a `chore(break-glass)` PR records the date, the reason, the bypassed checks, the merged commit and the ruleset history showing the entry added and removed, and goes through the normal guardrails.

It is the only exception to A0010 invariant 3 and A0012 invariants 2–3.

## Security features

- **Private vulnerability reporting**: on (see `SECURITY.md`).
- **Dependabot alerts**: on.
- **Dependabot security updates and version updates**: off; no `dependabot.yml`; no automatic update PRs (A0006). Dependencies change only through a reviewed PR with a `## Dependencies` section (G6).
- **Secret scanning**: on. **Push protection** at repository level: on if the settings page offers it; otherwise the user-level push protection remains and the gap is recorded in the evidence and in `SECURITY.md`.

## Other settings

- Workflow permissions: read-only `GITHUB_TOKEN` by default; workflows declare their own minimal `permissions:`; no `pull_request_target`.
- No GitHub Actions secret and no environment (A0011 invariant 2).
- Labels `docs`, `chore` and `trivial` exist: they exempt a PR from G1 and G2 only. Story states live in the tracker, not in labels.
- CodeRabbit installed with **Only select repositories**, this repository included; never **All repositories**, which would also grant every future repository. Other repositories of the owner may be selected; the public evidence does not name them. Configured by `.coderabbit.yaml`; advisory, never a required check.
- Issues on; each Story has an issue with its Story id in the title (A0011 invariant 6).

## Applying the target (owner)

1. **Capture before any change**: for every row below, record the current value.
2. Apply the target values.
3. Record the observed value of every row.
4. Run the post-settings proofs on a scratch PR that is not merged: a PR with an invalid title is refused by `guardrails`, and the three required checks are reported under their names.

| Setting | Before | Target | Observed |
|---|---|---|---|
| Rulesets on this repository | | Ruleset `main` active as above | |
| Merge methods, branch deletion, auto-merge | | Squash only, delete head branches, auto-merge off | |
| Actions workflow permissions | | Read-only; Actions may not create or approve PRs | |
| Dependabot | | Alerts on; security updates off | |
| Secret scanning, push protection | | On; push protection on if offered | |
| CodeRabbit | | App installed with "Only select repositories", this repository included; never "All repositories" | |

**Evidence published in the public issue** is limited to what proves compliance: ruleset name and id, the normative values of the table, test results and links to public runs. Raw configuration exports and detailed operational output are kept privately by the owner when they contain owner, integration or infrastructure metadata. The tracker receives identifiers and links only (A0011).

## Rollback

In this order:

1. **Repository content**: a corrective PR that restores or removes only the faulty files and keeps the governance mechanisms: `.github/workflows/`, `.github/guardrails/` and `scripts/`. The ruleset stays active; the PR passes the applicable and the candidate evaluation, the three required checks and, on a sensitive path, the committee `pr_review`. The bootstrap squash commit is **never reverted as a whole**: that would delete the workflows, the evaluator and the policy that must approve the PR, and the bootstrap exception covers the first PR only. If a broken required check blocks the correction, the break-glass procedure above applies, and nothing else.
2. **Settings** (owner), only if a setting itself is at fault: restore its captured value. Only if the ruleset itself is at fault, **disable** the `main` ruleset (do not delete it); it is active again before any other PR merges. Never remove a security control that existed before; secret scanning and push protection stay on.
3. **CodeRabbit** (owner), if it is at fault: remove this repository from the app's access. Uninstall the app only when no other selected repository should keep CodeRabbit: uninstalling removes it from every repository of the installation.
4. **Governance wiring** (owner), if it is at fault: delete `.governance.mk`; the targets refuse again with `event=gov_refused reason=no_governance_mk`.
5. **Tracker**: the Story back to In progress, with the reason.

To abandon the project, the owner archives the repository, which makes it read-only with its history and its controls. No commit is reverted.

## Verify the applied settings (owner, read-only)

Run from a clone after any settings change, and record the result in the evidence comment. `{owner}/{repo}` is filled in by `gh`. The agent does not run these commands (`.claude/settings.json`).

```bash
ID=$(gh api repos/{owner}/{repo}/rulesets --jq '.[] | select(.name=="main") | .id')
gh api repos/{owner}/{repo}/rulesets/$ID --jq '{target, enforcement, conditions, bypass_actors, rules: [.rules[].type]}'
gh api repos/{owner}/{repo}/rulesets/$ID --jq '.rules[] | select(.type=="required_status_checks") | .parameters'
gh api repos/{owner}/{repo}/private-vulnerability-reporting --jq .enabled
gh api repos/{owner}/{repo}/commits/<PR head SHA>/check-runs --jq '[.check_runs[].name] | unique'
```

Expected: the ruleset targets the default branch, is `active`, has an empty `bypass_actors`, and holds `deletion`, `non_fast_forward`, `required_linear_history`, `pull_request` and `required_status_checks`; strict mode is on and the required checks are exactly `guardrails`, `repo-hygiene` and `qa`, each from GitHub Actions; private vulnerability reporting is `true`; the check-run names of a PR head include the three required checks, spelled the same.
