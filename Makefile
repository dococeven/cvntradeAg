# cvntradeAg — developer and governance commands. See CLAUDE.md.
#
# The location and commands of the owner's governance tooling come from the
# git-ignored .governance.mk (documentation/process/GOVERNANCE_TOOLING.md).

OP_PROJECT ?= cvntradeag
-include .governance.mk
export OP_PROJECT GOV_DIR GOV_OBS_CHECK GOV_COMMITTEE GOV_STORY_CREATE GOV_STORY_IMPORT GOV_STORY_SYNC GOV_STORY_STATE GOV_MEETING
# The governance scripts read the tracker project from OPENPROJECT_PROJECT.
export OPENPROJECT_PROJECT := $(OP_PROJECT)

SHELL := /bin/bash
PYTHON ?= python3
UV_RUN := uv run --locked

.DEFAULT_GOAL := help
.PHONY: help hooks obs-check lint typecheck test bench-image m0 m1b dry-run policy-render script-tests \
        committee story-create story-import story-sync story-state meeting

help: ## List the targets
	@grep -E '^[a-z0-9-]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | sort

hooks: ## Install the pre-commit hooks
	@if ! command -v pre-commit >/dev/null 2>&1; then \
	  echo "event=make_refused target=hooks reason=pre_commit_missing hint='install pre-commit, then run make hooks again'" >&2; exit 2; fi
	pre-commit install --install-hooks

obs-check: ## Observability check of the governance tooling (every skill starts with it)
	@scripts/gov.sh obs-check

lint: ## Ruff lint and format check
	$(UV_RUN) ruff check
	$(UV_RUN) ruff format --check

typecheck: ## Mypy, strict
	$(UV_RUN) mypy --strict src tests

test: ## Pytest; needs a running Docker daemon and `make bench-image` once (no test reads real market data, calls the network or needs a real key)
	$(UV_RUN) pytest

bench-image: ## Pull the container image of the bench, pinned by digest
	@image=$$(PYTHONPATH=src $(UV_RUN) python -c 'from cvntradeag.bench import IMAGE; print(IMAGE)') && docker pull --quiet "$$image"

m0: ## Commands of M0: run, score, correct (ARGS="..."; run calls the real model and costs money)
	@PYTHONPATH=src $(UV_RUN) python -m cvntradeag.m0 $(ARGS)

m1b: ## Commands of M1b: trial, run, score (ARGS="..."; trial and run call the real model, and only the owner launches them)
	@PYTHONPATH=src $(UV_RUN) python -m cvntradeag.m1b $(ARGS)

dry-run: ## The dry run of the judge on dummy data, once; only the owner launches it
	@PYTHONPATH=src $(UV_RUN) python -m cvntradeag.dry_run

script-tests: ## Tests of the repository scripts (standard library only)
	$(PYTHON) -m unittest discover -s scripts/tests -t .

policy-render: ## Regenerate the policy blocks of .coderabbit.yaml from policy.toml
	$(PYTHON) scripts/hygiene.py policy-render --write

# Governance targets: arguments through ARGS="...".
committee: ## Run a committee review (ARGS="...")
	@scripts/gov.sh committee $(ARGS)

story-create: ## Create a Story in the tracker (ARGS="...")
	@scripts/gov.sh story-create $(ARGS)

story-import: ## Create the work package of an existing GitHub issue: Need, Epic or Story (ARGS="...")
	@scripts/gov.sh story-import $(ARGS)

story-sync: ## Synchronise work package fields with the repository, dry run first (ARGS="...")
	@scripts/gov.sh story-sync $(ARGS)

story-state: ## Change a Story's state (ARGS="...")
	@scripts/gov.sh story-state $(ARGS)

meeting: ## Log a committee session as a meeting (ARGS="...")
	@scripts/gov.sh meeting $(ARGS)
