# Changelog

All notable changes to this project are documented in this file.
The format is based on Keep a Changelog 1.1.0.

## [Unreleased]

### Added

- Governance layer of the repository (Story `CVN-N018-EA-S01`), cloned from the owner's other governed repositories and adapted; no application code, no runtime dependency, no infrastructure.
- Founding documents: Need `CVN-N018` under `documentation/needs/` and the seven Epics `CVN-N018-EA` to `CVN-N018-EG` under `documentation/epics/`.
- ADRs under `documentation/adr/` with their index: the founding decisions A0002–A0004 (agents research and code judges; one strategy contract; feasibility gate) and the governance decisions A0001 and A0006–A0013.
- PR guardrails G1–G6, declared in `.github/guardrails/policy.toml` and evaluated by `scripts/guardrails.py`; the gate `scripts/guardrails_gate.py`, which judges a PR with the policy of its base and of its head; the `committee_review` evidence block for sensitive paths.
- CI: `repo-hygiene` (pinned Actions, no publish permission, ADR index, script tests, policy render, secret scan, private files, dependency-pin check) and a Python `qa` job, skipped visibly until `pyproject.toml` or `src/` exists.
- Pre-commit hooks: forbidden local files, forbidden strings (fails closed), secret detection, `lint` and `typecheck`.
- Python 3.14.11 pin (`.python-version`), devcontainer pinned by digest, `uv` 0.14.0 installed by hash.
- Governance wiring: `scripts/gov.sh` with seven capabilities and output masking, the `make obs-check` probe, the git-ignored `.governance.mk`.
- Claude Code settings (deny rules for `local/`, merge, push to `main` and ruleset calls) and the skills `committee-review`, `create-story`, `story-advance`, `cr-round`.
- Process documents (`STORY_WORKFLOW`, `GITHUB_SETUP`, `SKILL_AUTHORING_STANDARD`, `GOVERNANCE_TOOLING`, `CLAUDE_CODE_SESSIONS`, `COMMITTEE_CONTEXT`), dossier, ADR, Story and Epic templates.
- `anchors/`: the hash-anchor file of the campaigns, empty, and its format.
- `CLAUDE.md`, `SECURITY.md`, `README.md`, `LICENSE` (MIT), `observability/README.md`.

Temporary line: proof of the branch protection, never merged.
