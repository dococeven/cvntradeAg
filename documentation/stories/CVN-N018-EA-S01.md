# Story `CVN-N018-EA-S01` — Governance layer of the repository: process, ADRs, guardrails, CI green on an empty project, anchors file

**Epic**: `CVN-N018-EA` — Initialisation and governance · **wp**: `wp#307` · **Issue**: #9 · **State**: Closed

> Identifiers only (A0011): no tracker address or link. States and their criteria: `documentation/process/STORY_WORKFLOW.md`.

## Goal

Give the new, public cvntradeAg repository the governance layer of the owner's other governed repositories, adapted to a local research laboratory, together with its founding documents: the Need, the seven Epics and the ADRs. No application code.

## Scope

- In:
  - the governance layer, cloned and adapted: guardrails G1–G6 and their gate, `repo-hygiene` and `qa` (skipped visibly) in CI, pre-commit hooks, governance wiring (`scripts/gov.sh`, seven capabilities), Claude Code settings and skills, process documents and templates;
  - the governance ADRs A0001 and A0006–A0013, adapted; the founding ADRs A0002–A0004; their index and `COMMITTEE_CONTEXT.md`;
  - the Need `CVN-N018` and the Epics `CVN-N018-EA` to `CVN-N018-EG`;
  - `anchors/`: the empty anchor file and its format.
- Out:
  - any code, `pyproject.toml`, dependencies and the CI check that a committed data file fails: `CVN-N018-EA-S02`, the first Story of the agentic MVP (M0);
  - the append-only check of the anchor file and the judge's refusal of an unanchored charter: `CVN-N018-ED-S01`;
  - the application of the GitHub settings: the owner, after merge.

## Acceptance criteria

- [x] `python3 -m unittest discover -s scripts/tests -t .` passes; every `repo-hygiene` check passes locally (`actions-unpinned`, `publish-permission`, `adr-index`, `policy-render`, `secrets-scan`, `private-files`, `code-without-pyproject`, pin check).
- [x] The path table of `scripts/tests/test_patterns.py` covers every prefix and file of `policy.toml`.
- [x] The ADR index equals the set of ADR files; all ADRs are `draft`.
- [x] No reference to another project's Stories, paths or dependencies remains in the cloned files.
- [x] No market data, registry content, candidate result, host, key or private string in the repository.
- [x] The plan dossier is `PASSED` by the committee, or waived by the owner, before merge (G3); the PR carries the `committee_review` evidence block (G5).

### Carried obligations

Copied from `documentation/process/CLAUDE_CODE_SESSIONS.md` (after merge, owner):

- [x] GitHub settings applied as in `GITHUB_SETUP.md`: capture before, target, observed; evidence recorded on this Story's issue.
- [x] CodeRabbit installed with "Only select repositories", this repository included.
- [x] `.governance.mk` and `.forbidden-strings` created on the owner's clone; `make hooks` run; `make obs-check` passes with the service name `cvntradeag-governance`.
- [x] The Need, the seven Epics, this Story and the four Stories of M0 exist as work packages; their `wp#<n>` are in the documents. Stories of M0, confirmed by the owner on 2026-12-28: `CVN-N018-EA-S02` `wp#308`, `CVN-N018-EF-S01` `wp#309`, `CVN-N018-EF-S02` `wp#310`, `CVN-N018-EG-S01` `wp#311`.
- [x] Owner decision recorded on the initial allowed runtime dependencies (`policy.toml`) and on the open decision of A0013. Decided on 2026-12-28: `numpy`, `pandas` and `pyarrow` only; the telemetry of the laboratory's runs is decided in Epic D, before any judge run.

## Sensitive paths expected

Yes: `.github/`, `scripts/`, `.claude/hooks/`, `.claude/skills/`, `anchors/anchors.txt`, `.claude/settings.json`, `.devcontainer/`, `Makefile`, `CLAUDE.md`, `.gitignore`, `.python-version`, `.pre-commit-config.yaml`, `.coderabbit.yaml`, `.secrets.baseline`, `documentation/process/COMMITTEE_CONTEXT.md`. A committee `pr_review` is required at PR time (G5). Bootstrap exception: the base holds no policy, so the gate fails by construction on this PR; the cumulative merge conditions are in `GITHUB_SETUP.md`.

## Records

| Item | Value |
|---|---|
| Branch | `chore/cvn-n018-ea-s01-bootstrap` |
| Plan dossier | `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md` |
| Plan review | revision 2.1: `REJECTED`, session `6f3ac4d4` (manual, 2026-12-27), `meeting#283`; revision 2.2: `PASSED`, session `77dae0b9` (manual, 2026-12-27), `meeting#284` |
| PR | #14 |
| PR review | dossier revision 1: `REJECTED`, session `ed3af253` (manual, 2026-12-27), `meeting#285`; revision 2: `PASSED`, session `95ec09a2` (manual, 2026-12-28), `meeting#286` |
| Merged | 2026-12-28 by the owner, squash commit `a81f7a6`, under the bootstrap exception D3 recorded on issue #9 |
