# PR review — `CVN-N018-EA-S01` — PR #14 — Governance layer and founding documents of the cvntradeAg repository

**Story**: `CVN-N018-EA-S01` · **PR**: #14 · **Plan**: `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md` · **Date**: 2026-12-28 · **Revision**: 1 · **Size**: 541 lines, ~9,500 tokens
**Reviewed base**: `9ef43629b6bcb6e9f1e8acdfeca25315f47b7bb7` · **Reviewed content**: commit `df1313737960f888937442f7974648643e7081e5`. The next commit adds this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change, a new commit, a merge from the base branch or a rebase invalidates the evidence and needs a new review. Contents and sizes follow "Size and evidence" in `documentation/process/STORY_WORKFLOW.md`.

**Previous reviews.** This is the first `pr_review` of this PR. The plan had two committee sessions, both manual: `6f3ac4d4` (`meeting#283`, revision 2.1, `REJECTED`: blockers `6f3ac4d4`-B1 to `6f3ac4d4`-B3) and `77dae0b9` (`meeting#284`, revision 2.2, `PASSED`, no blocker). The two external reviews that came before them also used the numbers B1 to B3; here, a finding is always cited with its session.

**Size.** Above the budget for a critical control: the PR creates the whole governance layer, so the inventory names 110 files and the excerpts cover the gate, the policy, the workflow, the deny rules and the emergency procedure.

## 1. What changed

The PR gives a new, public repository its governance layer and its founding documents. There is no application code, no `pyproject.toml` and no dependency. The base commit holds `LICENSE` and `README.md` only.

- **Cloned controls.** The guardrails G1–G6, the gate, the hygiene and pin checks, the CI workflows, the hooks and the deny rules come from the owner's public repository Areopagus at `e3a1aa2`; `scripts/gov.sh` comes from the owner's public repository mcp-factory.
- **Adapted policy.** Path categories, private-file patterns and allowed dependencies fit a local laboratory. E5 gives every difference.
- **Written for this project.** ADRs A0002–A0004, the Need, seven Epics, this Story, the committee context and the anchor file.

**Comparison with the source** (2026-12-28, against `e3a1aa2`). The five Python control scripts have the same syntax tree as their source once docstrings are removed. `check_pins.py`, `check_forbidden_strings.sh`, `save-plan.sh`, `settings.json`, `hygiene-requirements.txt` and `.python-version` are byte-identical. The two workflows and the pre-commit configuration differ in comments, names and messages only.

**Since the plan was approved**, the content changed in three files, 7 lines added and 7 removed: the verdict block of the plan; the state and the records of the Story; and, in `scripts/tests/test_gate.py`, a docstring that gave a wrong due date for the compatibility test (it now names the first PR after the bootstrap, as the plan does).

### Change inventory

110 files, +7109/−1: 109 added, `README.md` modified, none deleted. 66 are `sensitive`. The `+/−` counts follow each path.

| File | Risk | Evidence |
|---|---|---|
| **Critical: the gate and what it reads** |  |  |
| `scripts/guardrails.py` +531/−0 | critical | E3, E4; same syntax tree as the source; `test_rules.py`, `test_selfjudge.py` |
| `scripts/guardrails_gate.py` +223/−0 | critical | E1, E2; same syntax tree; `test_gate.py` |
| `.github/guardrails/policy.toml` +210/−0 | critical | E5 (every difference from the source); `test_patterns.py`. **Removed**: `api/`, `deploy/`, `tests/security/` prefixes, client-key file pattern |
| `.github/workflows/pr-workflow-guardrails.yml` +40/−0 | critical | E6; one comment differs from the source |
| `.github/workflows/ci.yml` +102/−0 | critical | §4; comments and skip messages differ; `hygiene.py` checks its pins and permissions |
| `scripts/hygiene.py` +218/−0 | critical | Same syntax tree; `test_hygiene.py` |
| `scripts/check_pins.py` +152/−0 | critical | Identical to the source; `test_pins.py`, 14 fixtures |
| `.claude/settings.json` +44/−0 | critical | E7; identical to the source; `test_settings.py` |
| **Control: other sensitive files** |  |  |
| `scripts/check_forbidden_strings.sh` +42/−0 | control | Identical to the source; fails closed without its list |
| `scripts/gov_probe.py` +74/−0 | control | Same syntax tree; `test_obs_check.py` |
| `scripts/gov.sh` +59/−0 | control | E8; names and default project differ from mcp-factory |
| `scripts/tests/test_gate.py` +287/−0 | control | **Removed**: the three compatibility tests (D4, carried to `CVN-N018-EA-S02`); the rest unchanged |
| `scripts/tests/test_hygiene.py` +157/−0, `scripts/tests/test_patterns.py` +84/−0 | control | Case tables adapted to E5. **Removed** with their pattern: the two client-key file cases. Added: four cases of private governance files; cases for `.claude/skills/` and `anchors/anchors.txt` |
| `scripts/tests/`: `test_obs_check.py` +124/−0, `test_pins.py` +90/−0, `test_rules.py` +510/−0, `test_selfjudge.py` +214/−0, `test_settings.py` +102/−0 | control | Names, example paths and docstrings only; no assertion removed |
| `scripts/tests/fixtures/pins/`: `lock_stale/pyproject.toml` +5/−0, `lock_stale/uv.lock` +12/−0, `no_lock/pyproject.toml` +5/−0, `non_registry_editable/pyproject.toml` +5/−0, `non_registry_editable/uv.lock` +12/−0, `non_registry_git/pyproject.toml` +8/−0, `non_registry_git/uv.lock` +12/−0, `non_registry_index/pyproject.toml` +9/−0, `non_registry_index/uv.lock` +12/−0, `non_registry_local_path/pyproject.toml` +5/−0, `non_registry_local_path/uv.lock` +12/−0, `not_allowed/pyproject.toml` +5/−0, `not_allowed/uv.lock` +12/−0, `root_editable/pyproject.toml` +9/−0, `root_editable/uv.lock` +7/−0, `root_virtual/pyproject.toml` +5/−0, `root_virtual/uv.lock` +7/−0, `unpinned_build/pyproject.toml` +9/−0, `unpinned_build/uv.lock` +12/−0, `unpinned_groups/pyproject.toml` +8/−0, `unpinned_groups/uv.lock` +17/−0, `unpinned_optional/pyproject.toml` +8/−0, `unpinned_optional/uv.lock` +17/−0, `unpinned_project/pyproject.toml` +5/−0, `unpinned_project/uv.lock` +12/−0, `valid/pyproject.toml` +8/−0, `valid/uv.lock` +17/−0 | low | Input of `test_pins.py`; dependency names adapted |
| `scripts/__init__.py` +0/−0, `scripts/tests/__init__.py` +0/−0 | low | Empty |
| `.github/hygiene-requirements.txt` +274/−0, `.github/uv-requirements.txt` +5/−0 | control | Hash-locked CI tools; first file identical, one comment in the second |
| `.github/PULL_REQUEST_TEMPLATE.md` +55/−0 | control | Owner checklist, with the bootstrap conditions of E9 |
| `.coderabbit.yaml` +110/−0 | control | Policy block generated; `policy_render_stale` proves it current; advisory tool |
| `.pre-commit-config.yaml` +50/−0, `.python-version` +1/−0, `.devcontainer/devcontainer.json` +15/−0 | control | Pins identical to the source; names and messages differ |
| `.secrets.baseline` +165/−0 | control | Regenerated; three entries, all public commit SHAs; `secrets_scan` passes |
| `.gitignore` +42/−0 | control | Rewritten; adds `data/` and columnar files; not a control by itself (`private_files` is) |
| `.claude/hooks/save-plan.sh` +45/−0 | control | Identical to the source; writes a draft dossier, never overwrites |
| `.claude/skills/`: `committee-review/SKILL.md` +72/−0, `cr-round/SKILL.md` +22/−0, `create-story/SKILL.md` +18/−0, `story-advance/SKILL.md` +28/−0 | control | Agent instructions; they forbid writing a waiver, merging and reusing stale evidence |
| `Makefile` +73/−0 | control | Targets call the scripts above; refuse without `pyproject.toml` |
| `CLAUDE.md` +113/−0 | control | Agent instructions; reminders of the ADRs, which win |
| `documentation/process/COMMITTEE_CONTEXT.md` +169/−0 | control | Given to you in full with this dossier |
| `anchors/anchors.txt` +3/−0 | control | Header only, no anchor; content in §2 |
| **Decisions: ADRs (`code` paths, G3 and G4)** |  |  |
| `documentation/adr/`: `A0002-agents-research-code-judges.md` +48/−0, `A0003-one-strategy-contract-causal-positions.md` +54/−0, `A0004-feasibility-gate-minimum-detectable-effect.md` +60/−0 | control | Founding decisions, `draft`; summarised in the context; E10 for A0004 |
| `documentation/adr/`: `A0001-adrs-file-numbered-written-english.md` +42/−0, `A0006-minimal-exact-pinned-dependencies-release.md` +43/−0, `A0007-silent-fallback.md` +38/−0, `A0008-structured-logging-market-data-results.md` +41/−0, `A0009-public-repository-hygiene.md` +38/−0, `A0010-story-driven-process-gated-reviews.md` +37/−0, `A0011-openproject-orchestrator-identifiers-only.md` +39/−0, `A0012-committee-reviews-apply-this-repository.md` +39/−0, `A0013-governance-observability-probe-fail-closed.md` +44/−0 | control | Governance decisions, `draft`; summarised in the context; E10 for A0013 |
| `documentation/adr/index.md` +22/−0 | low | `adr_index` compares it with the files |
| **Documents** |  |  |
| `documentation/process/GITHUB_SETUP.md` +144/−0 | control | E9: bootstrap conditions, break-glass, rollback |
| `documentation/process/`: `CLAUDE_CODE_SESSIONS.md` +126/−0, `GOVERNANCE_TOOLING.md` +126/−0, `SKILL_AUTHORING_STANDARD.md` +36/−0, `STORY_WORKFLOW.md` +138/−0 | low | Process documents; no automatic effect |
| `documentation/templates/`: `TEMPLATE_adr.md` +39/−0, `TEMPLATE_epic.md` +35/−0, `TEMPLATE_plan_dossier.md` +109/−0, `TEMPLATE_pr_review_dossier.md` +66/−0, `TEMPLATE_story.md` +39/−0 | low | Templates |
| `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` +103/−0 | low | The Need; summarised in the context |
| `documentation/epics/`: `CVN-N018-EA-initialisation-and-governance.md` +48/−0, `CVN-N018-EB-data-feasibility-and-historical-data.md` +50/−0, `CVN-N018-EC-statistical-feasibility.md` +44/−0, `CVN-N018-ED-judge-and-registry.md` +47/−0, `CVN-N018-EE-strategy-contract-and-simulation.md` +47/−0, `CVN-N018-EF-research-agents.md` +59/−0, `CVN-N018-EG-first-economic-research.md` +52/−0 | low | Scope of later Stories; each has its own plan review |
| `documentation/stories/CVN-N018-EA-S01.md` +55/−0 | low | This Story |
| `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md` +233/−0 | low | The approved plan; its text above `## Verdict` is the text reviewed by session `77dae0b9` |
| `CHANGELOG.md` +21/−0, `README.md` +13/−1, `SECURITY.md` +56/−0, `env.example` +11/−0, `anchors/README.md` +22/−0, `observability/README.md` +40/−0, `.editorconfig` +19/−0, `.vscode/extensions.json` +8/−0 | low | Project documents and editor settings; `README.md` is the only file modified, one line replaced |
| `documentation/runbooks/.gitkeep` +0/−0, `observability/dashboards/.gitkeep` +0/−0, `observability/dev/.gitkeep` +0/−0 | low | Empty folder markers |

**Maintenance delta**: `production +2516/−0 | tests +1823/−0 | docs +2770/−1 | files +109/−0 | dependencies +0/−0`. "Production" is scripts, workflows, policy and configuration; "docs" includes `CLAUDE.md`, the skills and the PR template.

## 2. Sensitive paths touched

| Path | Control it carries |
|---|---|
| `.github/`, `scripts/` | The gate, G1–G6, hygiene, pins, their tests and their CI jobs |
| `.claude/settings.json`, `.claude/hooks/`, `.claude/skills/` | What the coding agent may not read, push or merge; how it runs a review |
| `.pre-commit-config.yaml`, `.secrets.baseline`, `.gitignore`, `.python-version`, `.devcontainer/`, `Makefile`, `.coderabbit.yaml` | Local hooks, secret scan, pinned environment, advisory review |
| `CLAUDE.md`, `documentation/process/COMMITTEE_CONTEXT.md` | Instructions of the agent and of the committee |
| `anchors/anchors.txt` | Public half of the registry's integrity (A0002). It holds three comment lines and no anchor |

No path under `src/`, `tests/contract/` or `tests/controls/` exists yet; the policy already protects them.

## 3. Conformance to the plan

| Plan item (revision 2.2) | Where | Status |
|---|---|---|
| Governance layer cloned and adapted (§1, §3.2) | §1, E1–E8 | done |
| Path categories, private files, dependency lists (§3.3) | E5 | done |
| ADRs, index and committee context in the same PR (§4, G4) | inventory; G4 passes in CI | done |
| Need, seven Epics, Story, anchors (§1) | inventory | done |
| Bootstrap exception under cumulative conditions (§3.3, D3) | E9 | done; conditions still to be met are in §4 |
| Rollback by corrective PR, never a full revert (§6, `6f3ac4d4`-B3) | E9 | done |
| Compatibility test removed, obligation carried (D4, R5) | `test_gate.py`; `CLAUDE_CODE_SESSIONS.md` | done |
| No market data, private string or source-project leftover (§1, exit) | §4 | done |

**Recommendations of session `77dae0b9`.**

| Recommendation | Treatment |
|---|---|
| Keep the currency of the inherited versions as an assumption | Kept as such (plan §2). This dossier does not claim that the pins are current: they were last verified in the source repository on 2026-12-23 |
| Check that the emergency procedure reintroduces neither D3 nor a general authorisation to bypass the controls | E9 gives the complete text; question 3 of §7 |
| Distinguish the B1–B3 series by session | Done in this dossier. The plan is not edited, because its reviewed text must stay unchanged |

## 4. Tests and evidence

**Local run on the reviewed content** (2026-12-28, Python 3.11.13, detect-secrets 1.5.0): 111 tests pass, none skipped; the seven hygiene checks pass; the pin check is skipped (no `pyproject.toml`); all pre-commit hooks pass; the private forbidden-strings check finds nothing in the tracked files.

**CI on the previous commit `81cdb8f`**, which differs from the reviewed content by the docstring and two lines of the Story file: `repo-hygiene` passes ([run](https://github.com/dococeven/cvntradeAg/actions/runs/52189147367)); `qa` passes and is skipped visibly; `guardrails` fails as the plan expects ([run](https://github.com/dococeven/cvntradeAg/actions/runs/52189147446)):

```text
evaluation=applicable sha=9ef4362… outcome=ERROR exit=none reason=no_applicable_policy
guardrail=G1 result=pass
guardrail=G2 result=pass
guardrail=G3 result=fail detail="plan dossier changed by this PR and no valid evidence block binds it"
guardrail=G4 result=pass
guardrail=G5 result=fail detail="sensitive paths changed; evidence block missing"
guardrail=G6 result=pass
evaluation=candidate sha=81cdb8f… outcome=FAIL exit=1
```

**Rehearsal of the end state.** The real gate was run in a temporary clone, with the reviewed content, a draft of this dossier and a made-up session id. It shows that the merge conditions can be reached, and that evidence is refused when the content moves:

| Case | Applicable | Candidate | Failing rules |
|---|---|---|---|
| Verdict filled, evidence block present | `ERROR`, `no_applicable_policy` | `PASS` | none |
| No evidence block | `ERROR`, `no_applicable_policy` | `FAIL` | G3, G5 |
| Another file changed after the review | `ERROR`, `no_applicable_policy` | `FAIL` | G5 |
| Plan changed above its verdict after the review | `ERROR`, `no_applicable_policy` | `FAIL` | G3, G5 |
| This dossier changed above its verdict after the review | `ERROR`, `no_applicable_policy` | `FAIL` | G5 |
| Verdict line of this dossier left unfilled (limit L2) | `ERROR`, `no_applicable_policy` | `PASS` | none |

The gate itself ends in `FAIL` in every case, because the base holds no policy: that is the bootstrap exception.

**Controls and their negative tests** (each rule also has a passing case).

| Control | Refusals proved by a test |
|---|---|
| Gate | A missing, unknown, duplicate or malformed rule; exit 0 with a failure; a crash; a timeout; a missing policy or evaluator, on either side; a merge commit used as head; one side only |
| G3 | No plan; another Story's plan; `REJECTED` or `INCONCLUSIVE` without a waiver; an incomplete waiver; an unfilled verdict; a plan text changed after the review |
| G5 | No block; two blocks; a block in an HTML comment; a wrong or missing field; a wrong digest; a code or dossier change after the review; a merge from the base; a rebase; a verdict that differs from the dossier |
| Labels | `docs`, `chore` and `trivial` exempt G1 and G2 only; G3–G6 are unchanged |
| Self-judgement | A PR that weakens the policy is still judged by the base's policy |
| Hygiene and pins | An unpinned action; a publish step; an ADR missing from the index; a stale rendered block; a new secret; a private file; 11 defective dependency fixtures |
| Deny rules | 14 forms of push to `main`; merges; ruleset and branch-protection calls; reads of `.env` files |

**Known limits**, accepted or carried. L2, L3 and L6 are inherited from the source; the others are specific to this PR or to an empty repository.

| # | Limit | Treatment |
|---|---|---|
| L1 | On this PR no applicable policy exists, so the candidate evaluator judges itself | Bootstrap exception (E9); the comparison with the source (§1) and this review are the independent evidence |
| L2 | G5 compares the evidence verdict with the dossier's verdict line only when that line is filled (E3, line 352) | The digest and the reviewed head still bind the text; the owner checks the session before merging |
| L3 | G5 checks the Story id of the evidence block, not that of the dossier it names (E3) | Same owner check |
| L4 | No CI check refuses a committed data file yet | `CVN-N018-EA-S02`; `.gitignore` until then |
| L5 | The compatibility test of the gate is missing | Due in the first PR after the bootstrap |
| L6 | A PR can change the workflow that judges it (R10); the deny rules match command text only | G5 on `.github/` and `scripts/`, owner checklist, owner merge |
| L7 | The ruleset is applied only after this merge, so no required check blocks it today | The owner merges by hand, under the conditions of E9 |

**Still to be done before the merge** (owner): the evidence block of this review on the final head; a candidate evaluation that passes G1–G6; `repo-hygiene` on that head; the exception recorded on issue #9 with the PR number and both SHAs.

No test reads real market data or sealed data, calls the network or needs a real key.

## 5. Departures from the plan

None beyond D1–D4, which are part of the plan that session `77dae0b9` passed. The docstring correction of §1 aligns a comment with the plan.

## 6. Critical excerpts

New files are quoted as they are; the line numbers are those of the reviewed content.

**E1 — How the gate classifies and combines the evaluations.** `scripts/guardrails_gate.py`, lines 90–113:

```python
def classify(exit_code: int, stdout: str) -> tuple[str, str]:
    pairs, well_formed = result_set(stdout)
    rules = [rule for rule, _ in pairs]
    if exit_code == 1 and any(result == "fail" for _, result in pairs):
        return "FAIL", ""
    if exit_code != 0:
        return "ERROR", f"exit_{exit_code}"
    if not well_formed:
        return "ERROR", "malformed_result"
    if sorted(rules) != sorted(set(rules)):
        return "ERROR", "duplicate_rule"
    if set(rules) - set(EXPECTED_RULES):
        return "ERROR", "unknown_rule"
    if set(rules) != set(EXPECTED_RULES):
        return "ERROR", "incomplete_results"
    if any(result != "pass" for _, result in pairs):
        return "ERROR", "inconsistent_output"
    return "PASS", ""


def combine(evaluations: list[tuple[str, str]]) -> bool:
    """Pass if and only if there are exactly the two sides, each once, both ``PASS``."""
    sides = [side for side, _ in evaluations]
    return sorted(sides) == sorted(SIDES) and all(outcome == "PASS" for _, outcome in evaluations)
```

**E2 — A missing policy is an error, never a pass.** `scripts/guardrails_gate.py`, lines 128–155:

```python
def run_evaluation(side: str, sha: str, repo: Path, env: dict[str, str], workdir: Path, timeout: float) -> Evaluation:
    target = workdir / side
    target.mkdir(parents=True)
    try:
        extract(repo, sha, target, timeout)
    except subprocess.TimeoutExpired:
        return Evaluation(side, sha, "ERROR", None, "extraction_timeout")
    except (subprocess.CalledProcessError, tarfile.TarError, OSError):
        return Evaluation(side, sha, "ERROR", None, f"no_{side}_policy")
    evaluator, policy = target / EVALUATOR, target / POLICY
    if not policy.is_file():
        return Evaluation(side, sha, "ERROR", None, f"no_{side}_policy")
    if not evaluator.is_file():
        return Evaluation(side, sha, "ERROR", None, f"no_{side}_evaluator")
    child_env = {k: v for k, v in env.items() if k != "GITHUB_STEP_SUMMARY"}
    try:
        proc = subprocess.run(
            [sys.executable, str(evaluator), "--policy", str(policy), "--repo", str(repo)],
            env=child_env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        return Evaluation(side, sha, "ERROR", None, "timeout", out)
    outcome, reason = classify(proc.returncode, proc.stdout)
    return Evaluation(side, sha, outcome, proc.returncode, reason, proc.stdout)
```

**E3 — G5: evidence bound to the reviewed commit.** `scripts/guardrails.py`, lines 322–356:

```python
def check_evidence(policy: Policy, pr: PullRequest, repo: Repo, story: str | None) -> list[str]:
    fields, errors = parse_evidence(policy, pr.body)
    if fields is None or errors:
        return errors
    if story is None or fields["story_id"] != story:
        errors.append("evidence story_id differs from the PR's Story")
    base, head = fields["reviewed_base_sha"], fields["reviewed_head_sha"]
    if not repo.is_ancestor(head, pr.head_sha):
        errors.append("reviewed_head_sha is not an ancestor of the PR head (rebased or unknown)")
        return errors
    if not repo.is_ancestor(base, head):
        errors.append("reviewed_base_sha is not an ancestor of reviewed_head_sha")
    if repo.merges(head, pr.head_sha):
        errors.append("merge commit after the reviewed commit: review again")
    dossier = fields["dossier"]
    later = [p for p in repo.changed_files(head, pr.head_sha) if p != dossier]
    if later:
        errors.append("changes after the reviewed commit: " + ", ".join(sorted(later)[:10]))
    text = repo.show(pr.head_sha, dossier)
    if text is None:
        errors.append(f"evidence dossier not found: {dossier}")
        return errors
    reviewed = repo.show(head, dossier)
    if reviewed is None:
        errors.append("evidence dossier did not exist at the reviewed commit")
    elif split_dossier(policy, reviewed)[0] != split_dossier(policy, text)[0]:
        errors.append("evidence dossier changed above its verdict heading after the review")
    if dossier_digest(policy, text) != fields["dossier_sha256"]:
        errors.append("dossier_sha256 does not match the dossier text above its verdict heading")
    info = parse_dossier(policy, text)
    if info.verdict is not None and info.verdict != fields["verdict"]:
        errors.append("evidence verdict differs from the dossier's verdict line")
    if fields["verdict"] != "PASSED" and not info.waiver_complete:
        errors.append(f"evidence verdict {fields['verdict']} without a complete waiver in the dossier")
    return errors
```

**E4 — G3: an approved plan, bound to the reviewed commit when the PR brings it.** `scripts/guardrails.py`, lines 388–418:

```python
def rule_g3(policy: Policy, pr: PullRequest, repo: Repo, paths: list[str]) -> Result:
    code = [p for p in paths if in_category(policy, "code", p)]
    if not code:
        return Result("G3", True, "no code path changed")
    cfg = policy["rules"]["G3"]
    dossier = body_field(pr.body, cfg["body_field"])
    if not dossier or not dossier.startswith(cfg["dossier_dir"]) or not dossier.endswith(".md"):
        return Result("G3", False, f"code paths changed; no `{cfg['body_field']}: {cfg['dossier_dir']}<file>.md` line")
    text = repo.show(pr.head_sha, dossier)
    if text is None:
        return Result("G3", False, f"plan dossier not found: {dossier}")
    story = pr_story(policy, pr)
    info = parse_dossier(policy, text)
    if story is None or info.story != story:
        return Result("G3", False, "plan dossier Story id differs from the PR's")
    ok, detail = verdict_accepted(info)
    if not ok:
        return Result("G3", False, f"plan dossier: {detail}")
    base_text = repo.show(pr.base_sha, dossier)
    if base_text is not None and base_text == text:
        return Result("G3", True, f"plan dossier on the base branch, {detail}")
    fields, errors = parse_evidence(policy, pr.body)
    if fields is None or errors:
        return Result("G3", False, "plan dossier changed by this PR and no valid evidence block binds it")
    reviewed_head = fields["reviewed_head_sha"]
    if not repo.is_ancestor(reviewed_head, pr.head_sha):
        return Result("G3", False, "reviewed_head_sha is not an ancestor of the PR head")
    reviewed = repo.show(reviewed_head, dossier)
    if reviewed is None or split_dossier(policy, reviewed)[0] != split_dossier(policy, text)[0]:
        return Result("G3", False, "plan dossier changed above its verdict heading after the reviewed commit")
    return Result("G3", True, f"plan dossier bound to the reviewed commit, {detail}")
```

**E5 — The policy: every difference from the source** (`.github/guardrails/policy.toml`; `-` is Areopagus at `e3a1aa2`, `+` is the reviewed content; no context lines):

```diff
@@ -1 +1 @@
-# Areopagus guardrail policy: the single declarative source of the PR guardrails
+# cvntradeAg guardrail policy: the single declarative source of the PR guardrails
@@ -44 +44 @@
-description = "Code, interfaces, deployment, workflows and ADRs"
+description = "Code, workflows and ADRs"
@@ -47,2 +46,0 @@
-  "api/",
-  "deploy/",
@@ -63 +61 @@
-description = "The whole package, critical-control tests and every control file"
+description = "The whole package, contract and control tests and every control file"
@@ -65 +63 @@
-  "src/areopagus/",
+  "src/cvntradeag/",
@@ -67,3 +65 @@
-  "tests/security/",
-  "api/",
-  "deploy/",
+  "tests/controls/",
@@ -73,0 +70 @@
+  ".claude/skills/",
@@ -87,0 +85 @@
+  "anchors/anchors.txt",
@@ -93,5 +91,6 @@
-control (authentication, egress, observability, the verdict rule, the guardrails, \
-pinning, secret scanning, the deny rules) as a blocker unless an ADR change in \
-the same PR justifies it. Flag any host name other than public documentation \
-sites and example.invalid, any key, any cluster or namespace name, and any \
-private string."""
+control (the verdict rule, the admission gate, the registry, the custody of \
+sealed data, the truncation and control tests, the guardrails, pinning, secret \
+scanning, the deny rules) as a blocker unless an ADR change in the same PR \
+justifies it. Flag any market data, registry content or access log, any host \
+name other than public documentation sites and example.invalid, any key, and \
+any private string."""
@@ -173 +171,0 @@
-  '(^|/)clients[^/]*\.ya?ml$',
@@ -175 +173,3 @@
-  '(^|/)\.env\.[^/]+$',  # every .env.* is private; the example file is env.example (A2)
+  '(^|/)\.env\.[^/]+$',  # every .env.* is private; the example file is env.example
+  '(^|/)\.governance\.mk$',
+  '(^|/)\.forbidden-strings$',
@@ -192,2 +192,4 @@
-# distribution that provides a module imported by `src/`, or the server process
-# that runs it; the standard library and `areopagus` itself are excluded.
+# distribution that provides a module imported by `src/`; the standard library
+# and `cvntradeag` itself are excluded. The runtime list is the stack of the
+# pilot that Story CVN-N018-EA-S03 replays. No trading client and no library
+# that places orders is ever listed (A0002 invariant 10).
@@ -199,14 +201,3 @@
-  "langgraph",
-  "langchain-core",
-  "langchain-anthropic",
-  "anthropic",
-  "httpx",
-  "pydantic",
-  "fastapi",
-  "starlette",
-  "uvicorn",
-  "opentelemetry-api",
-  "opentelemetry-sdk",
-  "opentelemetry-exporter-otlp-proto-http",
-  # Only in src/areopagus/observability/tracing_policy.py, to disable tracing (A0016).
-  "langsmith",
+  "numpy",
+  "pandas",
+  "pyarrow",
```

The unchanged part holds the other `sensitive` entries (`.github/`, `.devcontainer/`, `scripts/`, `.claude/hooks/`, the settings, hook, dependency and environment files), the rules, the dossier and evidence formats, and the development list (`ruff`, `mypy`, `pytest`, `hypothesis`).

**E6 — The workflow of the gate.** `.github/workflows/pr-workflow-guardrails.yml`, lines 9–40:

```yaml
name: pr-workflow-guardrails

on:
  pull_request:
    types: [opened, synchronize, reopened, edited, labeled, unlabeled, ready_for_review]

permissions:
  contents: read
  pull-requests: read

concurrency:
  group: guardrails-${{ github.event.pull_request.number }}
  cancel-in-progress: true

jobs:
  guardrails:
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 0
          persist-credentials: false
      - name: Evaluate G1-G6 (applicable and candidate)
        env:
          PR_TITLE: ${{ github.event.pull_request.title }}
          PR_BODY: ${{ github.event.pull_request.body }}
          PR_LABELS: ${{ toJSON(github.event.pull_request.labels.*.name) }}
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
          GUARDRAILS_TIMEOUT: "120"
        run: python3 scripts/guardrails_gate.py --repo .
```

**E7 — The deny rules of the coding agent.** `.claude/settings.json`, lines 3–30:

```json
  "permissions": {
    "deny": [
      "Read(./local/**)",
      "Read(/local/**)",
      "Edit(./local/**)",
      "Edit(/local/**)",
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./.governance.mk)",
      "Read(./.forbidden-strings)",
      "Bash(* local/*)",
      "Bash(* ./local/*)",
      "Bash(* local)",
      "Bash(*=local/*)",
      "Bash(gh pr merge*)",
      "Bash(git push * main)",
      "Bash(git push * main *)",
      "Bash(git push *:main)",
      "Bash(git push *:main *)",
      "Bash(git push *+main)",
      "Bash(git push *+main *)",
      "Bash(git push *refs/heads/main)",
      "Bash(git push *refs/heads/main *)",
      "Bash(gh api *rulesets*)",
      "Bash(gh api *branches/*/protection*)",
      "Bash(gh ruleset *)"
    ]
  },
```

**E8 — Masking of the private tooling's output.** `scripts/gov.sh`, lines 49–59:

```bash
# Lines containing a string of the git-ignored .forbidden-strings are masked,
# and the tooling's location is shown as <governance>, so neither can be copied
# into a commit, a PR or an issue (A0009, A0011).
patterns="$(mktemp)"; trap 'rm -f "$patterns"' EXIT
{ [ -f "$CVNTRADEAG_ROOT/.forbidden-strings" ] && grep -vE '^\s*(#|$)' "$CVNTRADEAG_ROOT/.forbidden-strings"; true; } > "$patterns"
set +e
# shellcheck disable=SC2086
$command "$@" 2>&1 | awk -v pf="$patterns" -v home="$GOV_DIR" '
  BEGIN { while ((getline p < pf) > 0) if (length(p)) pat[++n] = tolower(p) }
  { while ((k = index($0, home)) > 0) $0 = substr($0, 1, k - 1) "<governance>" substr($0, k + length(home)); l = tolower($0); for (i = 1; i <= n; i++) if (index(l, pat[i])) { print "[line masked: contained a forbidden string]"; next } print }'
exit "${PIPESTATUS[0]}"
```

**E9 — Bootstrap conditions, emergency procedure and rollback.** `documentation/process/GITHUB_SETUP.md`, lines 53–61, 76–85 and 120–130, complete:

````markdown
**Bootstrap exception.** The PR of Story `CVN-N018-EA-S01` brings the gate itself: its base, the initial commit, holds no policy, so the gate reports `reason=no_applicable_policy` and fails by construction. It is the only such PR. The owner merges it only if all of these hold, and records them on the Story's issue:

- [ ] `applicable` fails with `no_applicable_policy` and nothing else, and `git ls-tree -r --name-only <base SHA>` shows that the base holds no policy. The reason code alone is not proof: an extraction error could carry it too;
- [ ] `candidate` passes G1 to G6 on the PR's head;
- [ ] `repo-hygiene` passes;
- [ ] the committee's `plan_review` and `pr_review` are obtained, and the evidence block of the second matches the PR's current head;
- [ ] the exception is recorded with the PR number and the base and head SHAs, for this PR only.

The ruleset is applied after it merges. Every later PR is judged by the policy of `main`.

## Break-glass

Only when a broken required check blocks its own fix:

1. The owner adds the repository admin role to the bypass list, mode **For pull requests only** (no direct push).
2. The owner merges the fix PR; the bypass is recorded in the PR and the audit log.
3. The owner removes the bypass entry immediately after the merge; the bypass list is empty again.
4. Within one working day, a `chore(break-glass)` PR records the date, the reason, the bypassed checks, the merged commit and the ruleset history showing the entry added and removed, and goes through the normal guardrails.

It is the only exception to A0010 invariant 3 and A0012 invariants 2–3.

## Rollback

In this order:

1. **Repository content**: a corrective PR that restores or removes only the faulty files and keeps the governance mechanisms: `.github/workflows/`, `.github/guardrails/` and `scripts/`. The ruleset stays active; the PR passes the applicable and the candidate evaluation, the three required checks and, on a sensitive path, the committee `pr_review`. The bootstrap squash commit is **never reverted as a whole**: that would delete the workflows, the evaluator and the policy that must approve the PR, and the bootstrap exception covers the first PR only. If a broken required check blocks the correction, the break-glass procedure above applies, and nothing else.
2. **Settings** (owner), only if a setting itself is at fault: restore its captured value. Only if the ruleset itself is at fault, **disable** the `main` ruleset (do not delete it); it is active again before any other PR merges. Never remove a security control that existed before; secret scanning and push protection stay on.
3. **CodeRabbit** (owner), if it is at fault: remove this repository from the app's access. Uninstall the app only when no other selected repository should keep CodeRabbit: uninstalling removes it from every repository of the installation.
4. **Governance wiring** (owner), if it is at fault: delete `.governance.mk`; the targets refuse again with `event=gov_refused reason=no_governance_mk`.
5. **Tracker**: the Story back to In progress, with the reason.

To abandon the project, the owner archives the repository, which makes it read-only with its history and its controls. No commit is reverted.
````

**E10 — The two ADR invariants that earlier reviews corrected.** `documentation/adr/A0004-feasibility-gate-minimum-detectable-effect.md`, lines 25 and 27, and `documentation/adr/A0013-governance-observability-probe-fail-closed.md`, line 26:

````markdown
1. A trial is admitted only if data rights, coverage and causal checks pass, the judge release is qualified and `E_expected >= MDE > E_min`, all three on the scale and horizon named in the charter. Since `PROMOTE` must clear `E_min` (invariant 6), an `MDE` at or below `E_min` shows a procedure that does not test against `E_min`: the release is not qualified. Checked by the registry state machine.
3. A judge release is qualified only if, in each declared null and mixed scenario, the probability of at least one false promotion per campaign is at most 5 %, and end-to-end power at the declared `MDE` is at least 80 %. Power is the probability of promoting the candidate that carries the planted effect; promoting another candidate does not count. Evidence: fresh simulated campaigns that preserve time and asset dependence, with simultaneous 95 % bounds. A false promotion is the promotion of a candidate whose true effect is at or below `E_min`, or that truly fails any other economic condition the charter makes mandatory, such as a positive absolute return (invariant 11). The scenarios include candidates exactly at `E_min`, and each mandatory condition failed on its own. Scenarios, precision and sample sizes are frozen before validation.

8. M0 runs export no telemetry. Each attempt is recorded outside the repository before its launch (method and version, case id), then completed with its output, outcome and cost. Every assigned attempt stays in the denominator, for every method: an error, a timeout, an invalid output or a lost trace scores zero, and a relaunch never replaces an attempt. A justified abstention is not an error; the correction grid scores it. If a trace or a cost that the comparison needs cannot be recovered, no positive conclusion is drawn. This rule is frozen before any M0 evaluation *(process: the plan dossiers of the M0 Stories)*.
````

Full diff: `git diff --no-ext-diff --no-color --full-index 9ef43629b6bcb6e9f1e8acdfeca25315f47b7bb7 df1313737960f888937442f7974648643e7081e5`, SHA-256 of its output `d9477034300d7d8165a8b1b77eb4b3f35e0197de7ad0cd27820207d8766595ac`. This dossier is not in it: the next commit adds it.

## 7. Question for the committee

1. Does the PR implement the approved plan, with no unmarked departure?
2. Does the adapted policy (E5) keep every control that applies to this project, given what was removed?
3. Does the emergency procedure (E9) stay limited to its case, without bringing back D3 or a general authorisation to bypass the controls?
4. Is the evidence sufficient to accept L1, the candidate evaluator judging itself on this PR only?
5. Are the limits L2 and L3 acceptable as inherited, or must one of them be corrected before the merge?

---

## Verdict

**Verdict**: `REJECTED` · **Date**: 2026-12-27 · **Committee session**: `ed3af253` · **Meeting**: `meeting#285`

**Blockers**: B1 — G5 does not compare the Story of the evidence dossier with the PR's; B2 — a loading error can disable the masking of private strings in `scripts/gov.sh`

**Owner decision**:

**Waiver**:
