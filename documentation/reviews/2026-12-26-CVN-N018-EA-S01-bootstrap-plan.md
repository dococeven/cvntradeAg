# Plan — `CVN-N018-EA-S01` — Governance layer of the cvntradeAg repository

**Story**: `CVN-N018-EA-S01` (Epic A — Initialisation and governance, Story A1) · **wp**: `wp#307` · **Issue**: #9 · **Date**: 2026-12-27 · **Revision**: 2.1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). No host, cluster, key, market data, candidate result other than an approved aggregate, personal data or content of a private repository. Examples use `example.invalid`. Every departure is marked **[DEPARTURE Dn]** and listed in §10.
>
> **History.** Revision 1: first submission, together with the tree it describes (D1). Revision 2 (2026-12-27): corrections after an external review requested by the owner, before any committee session; findings and treatment in §12. Revision 2.1 (same day): second external review, still before any committee session; it changes `policy.toml` and two test tables.

## 1. Goal and scope

**Context** (for a reader without the repository): cvntradeAg is a new, public repository for an agentic quantitative research laboratory on crypto spot markets (Need `CVN-N018`). Agents propose hypotheses and write strategy code; a deterministic judge admits trials and records verdicts. It follows a pilot of 2026-12-26 in which none of twelve pre-registered hypotheses was promoted. The owner already governs two public repositories with one process: Stories tracked in OpenProject, plan dossiers reviewed by an expert committee, guardrails G1–G6 in CI, squash merges by the owner.

**This Story**: gives cvntradeAg that governance layer, adapted to a laboratory that runs locally and has no service, and its founding documents. No application code.

**In scope.**
- The governance layer cloned from the owner's public repository Areopagus (`main` at `e3a1aa2`): guardrails and gate, hygiene checks, pin check, CI workflows, pre-commit hooks, Claude Code settings and skills, process documents, templates.
- The governance wiring helper `scripts/gov.sh` in its newer form (seven capabilities, output masking), from the owner's public repository mcp-factory.
- The governance ADRs A0001 and A0006–A0013, adapted; the founding ADRs A0002–A0004; the index and `COMMITTEE_CONTEXT.md`.
- The Need `CVN-N018` with its delivery milestones M0 to M4, the seven Epics with their 50 Stories, this Story's file, `anchors/`.

**Exit.** The script tests and every `repo-hygiene` check pass; the ADR index equals the ADR files; no name, path or dependency of the source project remains; the repository holds no market data and no private string.

**Out of scope.**
- Code, `pyproject.toml`, dependencies, removal of the `qa` skip, and the CI check that a committed data file fails: `CVN-N018-EA-S02`, the first Story of the agentic MVP (M0).
- The append-only check of the anchor file and the refusal of an unanchored charter: `CVN-N018-ED-S01`.
- GitHub settings, CodeRabbit, the private wiring: the owner, after merge (`GITHUB_SETUP.md`).

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`): none inbound, this is the first Story. Outbound obligations are listed there and in §8.

## 2. Verified facts

**Confirmed (checked on 2026-12-26):**
1. The source layer is the `main` branch of Areopagus at `e3a1aa2`, whose governance Stories are closed; its working tree equals that commit.
2. On the adapted tree, `python3 -m unittest discover -s scripts/tests -t .` runs 111 tests, all passing (Python 3.13, git 2.43), and the seven hygiene checks pass: `actions-unpinned`, `publish-permission`, `adr-index`, `policy-render`, `secrets-scan` (detect-secrets 1.5.0), `private-files`, `code-without-pyproject`. The pin check is skipped: no `pyproject.toml`.
3. A search of the tree for the source project's name, Story labels, paths and dependencies returns nothing outside this dossier, which names its sources.
4. Revision 2.1 re-ran the tests and the hygiene checks after its changes; the result is in §12. `.secrets.baseline` was regenerated with detect-secrets 1.5.0; its three entries are commit SHAs in `.pre-commit-config.yaml` and `scripts/tests/test_hygiene.py`.
5. The Need, the seven Epics, this Story and the four Stories of M0 have GitHub issues, created before this PR; the documents carry their numbers.

**Assumed (not re-verified):**
- The pins inherited unchanged are still current: Python 3.14.11, `uv` 0.14.0 and its hashes, the commit SHAs of the GitHub Actions and of the pre-commit hooks, the devcontainer image digest, the hashes of `.github/hygiene-requirements.txt`. They were verified in the source repository on 2026-12-23.
- The GitHub facts behind `GITHUB_SETUP.md` (rulesets on a personal-account public repository, residual R10), verified in the source repository on 2026-12-23.

**Could not verify** (each with an owner Story and a stop rule):
- The two workflows on GitHub Actions: no run exists before the PR. Owner: this Story; stop rule: a `repo-hygiene` failure on the PR is fixed before merge.
- The forbidden-strings check: the list is private to the owner's machine. Owner: this Story; stop rule: the owner runs it on the tree before the first push, and nothing is pushed on a match.
- `make obs-check` and the seven capabilities with `OP_PROJECT=cvntradeag`: they depend on the private wiring. Owner: after merge (carried obligation).

## 3. Approach

### 3.1 Order of work on the branch `chore/cvn-n018-ea-s01-bootstrap`

1. Initial commit on `main` by the owner: `README.md` and `LICENSE` only (A0010 invariant 1).
2. One commit on the branch with the whole layer and the founding documents.
3. PR; committee `plan_review` of this dossier, then `pr_review`; owner merge.
4. After merge, the owner applies `GITHUB_SETUP.md` and the carried obligations.

### 3.2 File list

| Files | Content |
|---|---|
| `scripts/check_pins.py`, `scripts/hygiene.py`, `scripts/guardrails.py`, `scripts/guardrails_gate.py`, `scripts/gov_probe.py`, `scripts/check_forbidden_strings.sh` | Cloned; code unchanged, docstrings point to this plan |
| `scripts/gov.sh` | Cloned from mcp-factory: capabilities `obs-check`, `committee`, `story-create`, `story-import`, `story-sync`, `story-state`, `meeting`; output masking; default project `cvntradeag`; exports `CVNTRADEAG_ROOT` |
| `scripts/tests/` (8 files, 27 pin fixtures) | Cloned; path table, example paths and fixture dependencies adapted (§3.3); the compatibility test with the source repository's first commit removed (D4) |
| `.github/workflows/ci.yml`, `pr-workflow-guardrails.yml`, `uv-requirements.txt`, `hygiene-requirements.txt` | Cloned; comments only |
| `.github/guardrails/policy.toml` | Cloned and adapted (§3.3) |
| `.coderabbit.yaml` | Generated block re-rendered from the policy; hand-written instructions rewritten for A0002–A0004 |
| `.pre-commit-config.yaml`, `.claude/settings.json`, `.claude/hooks/save-plan.sh`, `.devcontainer/`, `.editorconfig`, `.python-version`, `.vscode/` | Cloned; names and comments only |
| `.claude/skills/` (4 skills) | Cloned; project name, Epic range, `[Story]` issue titles, `story-import` when the issue exists |
| `Makefile` | Cloned; seven governance targets; the service-only target removed |
| `documentation/process/` (6 files) | `STORY_WORKFLOW`, `GITHUB_SETUP`, `SKILL_AUTHORING_STANDARD` adapted; `GOVERNANCE_TOOLING`, `CLAUDE_CODE_SESSIONS`, `COMMITTEE_CONTEXT` rewritten |
| `documentation/templates/` (5 files) | Cloned; test rule and references adapted |
| `documentation/adr/` | A0001, A0006–A0013 adapted; A0002–A0004 new; index |
| `documentation/needs/`, `documentation/epics/`, `documentation/stories/CVN-N018-EA-S01.md` | New |
| `anchors/README.md`, `anchors/anchors.txt` | New; the file holds no anchor |
| `CLAUDE.md`, `README.md`, `SECURITY.md`, `CHANGELOG.md`, `observability/README.md`, `env.example`, `.gitignore`, `.secrets.baseline`, `LICENSE` | Rewritten for this project |

### 3.3 Design details

**Path categories** (`policy.toml`, the only source).

| Category | Prefixes | Change from the source |
|---|---|---|
| `code` (G3) | `src/`, `.github/workflows/`, `.github/actions/`, `documentation/adr/`, container files | The API and deployment prefixes are removed: the laboratory has neither |
| `sensitive` (G5) | `src/cvntradeag/`, `tests/contract/`, `tests/controls/`, `.github/`, `.devcontainer/`, `scripts/`, `.claude/hooks/`, `.claude/skills/`, `anchors/anchors.txt`, container files, and the same control files | The package name; the governance skills and the anchor file are added; `tests/controls/` replaces the security tests; the API and deployment prefixes are removed |

`tests/contract/` holds the truncation and causal-reference tests of the strategy contract (A0003); `tests/controls/` holds the negative and positive controls and the qualification of the judge (A0004). Weakening either weakens a verdict, hence G5.

**Rules, dossier and evidence formats**: unchanged.

**Hygiene**: the pattern for a service's client-key file is removed; `.governance.mk` and `.forbidden-strings` are refused in CI, even when force-added; `local/`, `.env`, `.env.*` and database files stay private. `.gitignore` also ignores `data/` and columnar data files, as a first net before the CI check of `CVN-N018-EA-S02`.

**Allowed dependencies** (A0006 invariant 5): runtime `numpy`, `pandas`, `pyarrow`, the stack of the pilot that `CVN-N018-EA-S03` replays; development `ruff`, `mypy`, `pytest`, `hypothesis`, unchanged. No trading client is ever listed. The pin fixtures use these names instead of the source's.

**ADR numbers.** The governance ADRs keep the numbers they have in the owner's other repositories (A0001, A0006–A0013), so that skills, templates and policy comments stay valid across projects. The three founding decisions take A0002–A0004 (D2). A0005 is unassigned. Service-only decisions of the source (API, cluster, authentication, private prompts, review engine, store) are not cloned.

**A0013.** The source decision governs a running service. Here it keeps the gate on governance skills (`make obs-check`) and names one open decision: whether the laboratory's runs export telemetry, to be taken by amending the ADR before any judge run (Q2). The M0 runs, which precede the judge, are allowed without export. Every attempt is recorded before its launch and stays in the denominator; failures score zero (A0013 invariant 8).

**Gate and bootstrap exception.** The gate judges a PR with the policy of its base and of its head. This PR's base is the initial commit, which holds no policy: the gate reports `reason=no_applicable_policy` and fails by construction (D3). The candidate evaluation is expected to pass G1, G2, G4 and G6, and to fail G3 and G5 until the reviews are recorded. Because this dossier arrives in the PR itself, G3 needs more than its `PASSED` verdict line: a well-formed evidence block whose reviewed commit already holds the same dossier text. G5 needs that block to be fully valid. So the plan verdict is written before the head submitted to the `pr_review`. The owner merges only under the cumulative conditions of `GITHUB_SETUP.md`: `applicable` fails for this reason alone, and the absence of a policy is confirmed on the base commit itself; `candidate` passes G1 to G6; `repo-hygiene` passes; both committee reviews are obtained and match the content merged; the exception is recorded and limited to this PR. The base commit `9ef4362` holds `LICENSE` and `README.md` only (`git ls-tree`, 2026-12-27). The ruleset is applied after merge.

**Anchors.** `anchors/anchors.txt` is the public half of the registry's integrity (A0002 invariants 4 and 5): one appended line per charter hash and per closing hash. The merge of an anchor PR by the owner is the approval of the campaign lock. The file is empty; the check that it is append-only belongs to `CVN-N018-ED-S01`.

**Delivery.** The Need orders the work by milestones that cut across the seven Epics. M0, the agentic MVP, has four Stories after this one (`EA-S02`, `EF-S01`, `EF-S02`, `EG-S01`) and runs on synthetic and hidden files only: no market data, no registry, no economic trial. It compares three methods: a deterministic script (A), a single model call (B) and the agent with its verification loop (C). Without B, a gain of C over A could come from the model or from the loop. The final files are disjoint from those that tested the agent in `EF-S02`, and everything is frozen before the first run on them. M0 does not establish K5. M1 builds the minimal judge on dummy data whatever M0 concludes. Every Story carries the reference of the owner's backlog next to its identifier.

**Private data.** The live registry, access logs and market data live outside the working tree and outside agent workspaces (A0002 invariant 4). `local/` is git-ignored, denied to Claude Code, and holds development material only.

## 4. ADR check

- **New or changed ADRs**: A0001, A0002, A0003, A0004, A0006, A0007, A0008, A0009, A0010, A0011, A0012, A0013, all `draft`. Index and `COMMITTEE_CONTEXT.md` version 3 are in the same PR (G4).
- **ADRs that apply**: A0009 (no private string or data: searched, and scanned by `secrets_scan` and `private_files`); A0010 invariant 1 (initial commit, then a PR); A0011 (identifiers only: no tracker address in any file); A0012 (this dossier and its verdict block).

## 5. Dependencies

None: no `pyproject.toml`. The allowed lists of `policy.toml` are set (§3.3) and submitted to the owner (Q1).

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | An adaptation silently weakens a cloned control | Control code is unchanged; only the policy's paths and lists, comments and test tables change; the 111 tests pass; §3.3 lists every change of substance |
| R2 | A private string from the source environment survives in a cloned file | The source is itself public; the tree was searched; the owner runs the private forbidden-strings check before the first push |
| R3 | The gate cannot pass on this PR | Bootstrap exception under cumulative conditions (§3.3); every later PR has an applicable policy |
| R4 | The initial dependency list pre-empts a decision | Listed as an owner question; a change costs one ADR amendment (G4) |
| R5 | The compatibility test of the gate is missing | Carried obligation on the first PR after the bootstrap (`CVN-N018-EA-S02`), pinned to this repository's bootstrap commit |
| R6 | The adapted governance ADRs state more than the owner decided | All `draft`; A0013 names its open decision; activation needs an owner decision |

**Rollback.** Before merge: close the PR. After merge: a revert PR of the squash commit; the repository returns to its initial commit.

## 7. Test plan

1. Committed tests, run by `script_tests` in CI: 111 tests. One failing and one passing case per guardrail rule, the exemption labels, every evidence-block and waiver defect, the gate matrix on stub evaluators in temporary git repositories, guardrails judging themselves on temporary histories, the path table (every prefix and file of the policy has a case), the hygiene rules, 14 pin fixtures, the probe checker, the deny rules of `.claude/settings.json` and the setup record.
2. One-shot proofs, recorded in the PR: the `repo-hygiene` run; the `guardrails` log showing `evaluation=applicable ... reason=no_applicable_policy` and the candidate results; the owner's forbidden-strings run before the first push.

No test reads real market data or sealed data, calls the network or needs a real key.

## 8. Success criteria

- The exit of §1 is met and recorded in the PR.
- After merge: the carried obligations of `CVN-N018-EA-S01` in `CLAUDE_CODE_SESSIONS.md` (settings, CodeRabbit, wiring, `make obs-check`, work packages, owner decisions on Q1 and Q2).

**Sensitive paths**: yes — `.github/`, `scripts/`, `.claude/hooks/`, `.claude/skills/`, `anchors/anchors.txt`, `.claude/settings.json`, `.devcontainer/`, `Makefile`, `CLAUDE.md`, `.gitignore`, `.python-version`, `.pre-commit-config.yaml`, `.coderabbit.yaml`, `.secrets.baseline`, `documentation/process/COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and the `committee_review` evidence block (G5).

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Is the initial allowed runtime list `numpy`, `pandas`, `pyarrow`? | Yes: it is the pilot's stack and nothing more; additions come with an ADR amendment |
| Q2 | Is the telemetry of the laboratory's own runs decided with the judge (Epic D)? | Yes: deciding it now would be a decision about code that does not exist. M0 runs without export, with a local trace and its cost |
| Q3 | Are `tests/contract/` and `tests/controls/` the two sensitive test folders? | Yes, together with the governance skills and the anchor file, now sensitive too |
| Q4 | Do the founding ADRs take A0002–A0004, the governance ADRs keeping their usual numbers? | Yes (D2) |
| Q5 | Is the tracker project identifier `cvntradeag`, the repository being named `cvntradeAg`? | Yes: a tracker identifier is lower-case |
| Q6 | In M0, do the hidden-file test and the comparison of the three methods run without the dry run and without the budgeted orchestration? The reference version of the owner's backlog (Q8) does not list them as prerequisites | Yes, in a reduced form: a correction grid, a fixed script and a single model call replace them on synthetic files; the full comparison of K5 stays at M3 |
| Q7 | Is admission `E_expected ≥ MDE > E_min`, as in the backlog and now in A0004? | Yes. Promotion must clear `E_min`, so the effect detected with the required power is above it; revision 1 wrongly admitted an `MDE` below `E_min` |
| Q8 | Which of the two versions of the backlog is the reference? They differ on M0. Version X: B047 waits for the dry run (B036), B014 for the budgeted orchestration (B011) and compares the script and the agent only; B001 is the refusal of orders and private data. Version Y: B047 and B001 have no prerequisite, B009 follows both, B014 follows B009 and compares three methods; B001 is the isolation of the three methods and the tracing of their costs | **Decided by the owner on 2026-12-27: version Y.** The scope of `CVN-N018-EA-S02`, written from version X, keeps the refusal of orders and private data and also takes the isolated bench and the cost tracing |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | The plan is submitted with its implementation: the layer is a clone of a reviewed layer, and the committee judges the actual adaptation. Nothing is merged before the verdict | History, §3.1 |
| D2 | The founding ADRs, drafted as A0001–A0003, are numbered A0002–A0004 | §3.3 |
| D3 | The evaluator and its gate arrive in one PR; in the source repository they came in two Stories, so the gate never met a base without policy | §3.3 |
| D4 | The test that ran the gate against the source repository's first governance commit is removed: that commit does not exist here | §3.2, R5 |

## 11. Question for the committee

1. Do the path categories of §3.3 protect what decides a verdict in this project (the package, the contract and control tests, the control files), without gating paths that carry no control?
2. Is the bootstrap exception (D3) acceptable for this one PR, given that the ruleset is applied after merge and the merge conditions of §3.3 are cumulative?
3. Is the adaptation of A0013 sound: the governance probe kept, the run telemetry left as a named open decision?
4. Do the adapted governance ADRs (A0006–A0012) state anything that contradicts the founding ADRs (A0002–A0004) or the Need?
6. Is the M0 milestone sound: an agentic demonstration before the judge exists, confined to synthetic files, with K5 left to M3?
5. Is the removal of the compatibility test (D4), with its carried obligation, an acceptable temporary gap?

## 12. Findings of the external reviews and treatment

These reviews are not committee sessions and set no verdict.

| Finding | Treatment (revision 2 unless stated) |
|---|---|
| B1 — the single model call is missing from the M0 comparison | Corrected: Need §6, Epics F and G, M0 obligations |
| B2 — A0004 admits an `MDE` below `E_min` | Corrected: A0004 (definition, invariants 1 and 3), Need §2, Epic C, `CLAUDE.md`, committee context |
| B3 — the bootstrap exception has no explicit conditions | Corrected: §3.3 and `GITHUB_SETUP.md` |
| R1 — `.claude/skills/` and `anchors/` are not sensitive paths | Corrected in 2.1: `.claude/skills/` and `anchors/anchors.txt` are `sensitive`, with their test cases; approval process in `anchors/README.md` |
| R2 — A0013 forbids any run before Epic D | Corrected: A0013, decision and invariant 8 |
| R3 — no CI check of data files before `CVN-N018-EA-S02` | Split in 2.1: the private governance files are refused now, with tests; data files stay in `CVN-N018-EA-S02`, forced additions included |
| R4 — the compatibility test waits for a change of the evaluator | Corrected: due in the first PR after the bootstrap |
| B4 — a run without a trace left the denominator, so a method could gain by failing | Corrected in 2.1: A0013 invariant 8 |
| B5 — the owner checklists still required `applicable` to pass on this PR | Corrected in 2.1: `GITHUB_SETUP.md`, PR template, and the G3 evidence in §3.3 |
| B6 — the compatibility test read an exit code that hides an incompatibility | Corrected in 2.1: it reads the historical evaluation itself, with two negative controls |
| Power and false promotion under-defined in A0004 | Corrected in 2.1: A0004 invariant 3, committee context |
| M0 developed the agent before its hidden cases were frozen | Corrected in 2.1: order in Need §6, M0 obligations |
| Q6 misquotes the backlog | Two versions of the backlog existed; the owner chose version Y (Q8). `CVN-N018-EA-S02` extended: Epic A, its prompt and obligations |

**Checks of revision 2.1** (2026-12-27, uncommitted tree, Python 3.11.13, detect-secrets 1.5.0): 111 tests pass, none skipped; the seven hygiene checks pass.

**Size.** Slightly above the 5,000-token budget of a `plan_review` dossier: this section keeps the treatment of two external reviews, so that the committee can judge the corrections without the repository.

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
