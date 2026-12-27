# Claude Code sessions

Prompts to start the next Stories, and the obligations each later Story carries from the plan of `CVN-N018-EA-S01` (`documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`) and from the ADRs. Replace `<n>` and dates with the values the owner gives. Each prompt is self-contained.

## Before the first session (owner)

1. The tracker project `cvntradeag` exists, with the Need `CVN-N018`, the seven Epics, the bootstrap Story and the four Stories of M0 as work packages, and the versions M0 to M4 (`documentation/process/GOVERNANCE_TOOLING.md`, tracker-side checklist).
2. After the PR of `CVN-N018-EA-S01` merges: apply `documentation/process/GITHUB_SETUP.md` and record the evidence on the Story's issue.
3. On each clone that runs governance targets: `.governance.mk`, `.forbidden-strings`, `make hooks`.
4. `make obs-check` passes. No skill runs until it does.

## Story `CVN-N018-EA-S02` — No real order, and no private data in the repository (M0)

```text
We start Story CVN-N018-EA-S02 (wp#<n>, issue #<n>) of the cvntradeAg repository, the first
Story of the agentic MVP (milestone M0). cvntradeAg is governance only, no code yet; this Story
brings the first code.

Read first: CLAUDE.md, documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md
(section 6, milestones), documentation/adr/ (A0001-A0013), documentation/process/STORY_WORKFLOW.md,
COMMITTEE_CONTEXT.md, scripts/hygiene.py, .github/guardrails/policy.toml and the "Carried
obligations" for this Story in documentation/process/CLAUDE_CODE_SESSIONS.md.

Write the plan dossier from documentation/templates/TEMPLATE_plan_dossier.md. It covers:
- how every order is refused before the network on a synthetic case, and how the absence of
  any brokerage key and trading client is checked (A0002 invariant 10);
- the separation of rights between agents, judge and data reader, as far as M0 needs it;
- the CI check that a committed data file, log or registry fails: patterns in policy.toml only,
  a negative control and a positive control with a synthetic fixture;
- pyproject.toml, uv.lock and every pin, each version re-checked on PyPI with its date, within
  the allowed lists of policy.toml or with an ADR change (G4); the removal of the visible skip
  of qa and of the lint and typecheck hooks.
Verified facts cite links and dates. Mark departures. No market data, registry content or
candidate result in any file. src/cvntradeag/, .github/guardrails/ and scripts/ are sensitive:
the PR needs a committee pr_review with the evidence block. Then stop: the dossier goes to the
committee before any implementation.
```

## Story `CVN-N018-EF-S01` — A refutable hypothesis from a brief (M0)

```text
We start Story CVN-N018-EF-S01 (wp#<n>, issue #<n>) of the cvntradeAg repository: the research
agent that turns a brief into a refutable hypothesis file. Milestone M0: synthetic material
only, no market data, no registry, no economic trial.

Read first: CLAUDE.md, the Need (sections 2 and 6), documentation/adr/A0002-agents-research-code-judges.md,
A0004, documentation/epics/CVN-N018-EF-research-agents.md, documentation/process/SKILL_AUTHORING_STANDARD.md
and the "Carried obligations" for M0 in documentation/process/CLAUDE_CODE_SESSIONS.md.

Write the plan dossier from documentation/templates/TEMPLATE_plan_dossier.md. It covers: the
skill and what it may read; the fields of the hypothesis file (mechanism, contrary hypothesis,
indicator, benchmark, horizon, costs, expected effect, abandonment condition); how the brief,
the first output and the human corrections are preserved; why a justified refusal is a valid
outcome. The agent never decides admission. Then stop for the committee.
```

## Carried obligations

Copy each list into the Story when it is created and into its plan dossier as acceptance criteria. Every item is planned, not executed.

### `CVN-N018-EA-S01`, after merge (owner)

- [ ] GitHub settings applied as in `GITHUB_SETUP.md`: capture before, target, observed; evidence recorded on the Story's issue.
- [ ] CodeRabbit installed with "Only select repositories", this repository included.
- [ ] `.governance.mk` and `.forbidden-strings` created on the owner's clone; `make hooks` run; `make obs-check` passes with the service name `cvntradeag-governance`.
- [ ] The Need, the seven Epics, this Story and the four Stories of M0 exist as work packages; their `wp#<n>` are in the documents. The versions M0 to M4 exist in the tracker.
- [ ] Owner decision recorded on the initial allowed runtime dependencies (`policy.toml`) and on the open decision of A0013.

### First Story that changes `scripts/guardrails.py`, `scripts/guardrails_gate.py` or the evaluator's interface

- [ ] A compatibility test runs the gate with the evaluator and policy of this repository's bootstrap squash commit, extracted from that commit, with the workflow's arguments: it must answer 0 or 1, never 2. CI keeps the full history for it (`fetch-depth: 0`).

### `CVN-N018-EA-S02`, the first code Story

- [ ] `pyproject.toml` and a hash-locked `uv.lock`; exact `==` pins; public PyPI only; versions re-checked before pinning, with dates.
- [ ] The allowed runtime list of `policy.toml` confirmed, or changed with an ADR change in the same PR (G4); no trading client (A0006 invariant 5).
- [ ] The visible skip of `qa` and of the `lint`/`typecheck` hooks is removed; `make lint typecheck test` run.
- [ ] Ruff rules `C901`, `PLR0912`, `PLR0915` (simplicity), `BLE001` and `S110` (A0007 invariant 6) enabled from the first commit, with thresholds stated in the plan.
- [ ] The `log_event` helper and the lint rule against `print` and direct `logging` in `src/` (A0008 invariant 1).
- [ ] The import check of A0006 invariant 5 and the vulnerability audit of invariant 7 in CI.
- [ ] No market data, registry content or candidate result in the repository or in a dossier; private fixtures stay on the private side.

- [ ] Negative control: a committed data file, log or registry fails `repo-hygiene`. Positive control: a synthetic fixture passes. The refused patterns live in `policy.toml` only; `test_hygiene.py` covers each.

### Milestone M0 (`CVN-N018-EF-S01`, `CVN-N018-EF-S02`, `CVN-N018-EG-S01`)

- [ ] Synthetic and hidden files only: no market data, no registry, no economic trial (Need, section 6).
- [ ] Cases, correction grid, sample size and number of repetitions frozen before the test; every repetition kept, failures included.
- [ ] Minimum gain and quality margin fixed before the comparison with the script; zero critical violation.
- [ ] The owner's decision recorded: continue with agents, or keep the simple method. M0 does not establish K5.

### Epic B

- [ ] Usage rights of each source recorded with their date; re-checked before the first campaign.
- [ ] Nothing dated 2026-05-01 or later is downloaded (Need, section 5).
- [ ] A data defect stops the run with a code; no implicit fill (A0007 invariant 3).

### Epic D, first Story

- [ ] A0013 amended with the rule for the telemetry of the laboratory's runs, before any run (A0013 invariant 7).
- [ ] The sentinel test of A0008 invariant 5.
- [ ] With the registry (`CVN-N018-ED-S01`), `anchors/anchors.txt`: a CI check that an existing anchor is never edited or removed; the judge refuses an unanchored charter (A0002 invariants 4 and 5).
- [ ] The reception test of `SECURITY.md`, "Before the first campaign".

### Epic E

- [ ] The truncation contract test fails on a deliberately leaking strategy (A0003 invariant 1).
- [ ] A strategy attempting a file or network access fails (A0002 invariant 3).

### Epic F

- [ ] An import-boundary rule: the agent-facing package cannot import the data layer (A0002 invariant 2).
- [ ] The scripted baseline is defined before `CVN-N018-EG-S01` starts (Need, K5).
