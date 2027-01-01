# CLAUDE.md — cvntradeAg

## What cvntradeAg is

An agentic quantitative research laboratory for crypto spot markets (Need `CVN-N018`). Agents propose hypotheses, write strategy code and challenge protocols. A deterministic, versioned judge alone admits trials, simulates execution, applies the registered tests and records the verdict (`INFEASIBLE`, `KILL`, `INCONCLUSIVE`, `PROMOTE`) **in code**. A defensible rejection is a successful research outcome. The laboratory runs locally, places no order and holds no venue credential.

The repository is public. Market data, the trial registry and access logs are private and live outside it (A0002, A0009).

## Status

**M0 and M1 are over; M1b is next.** M0 ended on 2026-12-30 without the comparison of its three methods: the added value of the agent is not demonstrated, and a single model call is the provisional reference. The script and the single call are not on `main` (Story `CVN-N018-EG-S01`). `src/cvntradeag/` holds `log_event`, the bench (`bench.py`) and its attempt record (`attempts.py`), from Story `CVN-N018-EA-S02`; the agent (`agent/`), the check and score of an answer (`answers.py`), the rates of a batch (`rates.py`, from `CVN-N018-EF-S02`), the model client (`client.py`) and the commands (`m0.py`), from `CVN-N018-EF-S01`. For M1, `charter.py` reads the charter of a campaign (`CVN-N018-EA-S03`); the dummy charter and the verdicts that the judge must give are frozen in `tests/controls/`. The judge exists in part, on dummy values: `admission.py` refuses a hypothesis before any trial is spent (`CVN-N018-EC-S01`), and `verdict.py` turns registered intervals into one of the four verdicts (`CVN-N018-EC-S02`). `registry.py` records and debits (on `journal.py`), `anchors.py` refuses an unapproved charter, and `reader.py` simulates the one opening of the sealed data (`CVN-N018-ED-S01`). `replay.py` measures and judges the recorded hypotheses again (`CVN-N018-ED-S02`); a campaign is only read by the version of the judge that opened it. `dry_run.py` runs all of them once on the frozen dummy campaign (`CVN-N018-EA-S04`); the owner ran it on 2027-01-01, and it passed. For M1b (`CVN-N018-EG-S08`), a benchmark and not a campaign: `worlds.py` holds the invented worlds and the judge's answers in them, `research/` the three methods, `contribution.py` the evidence and the readings, `references.py` the two scripts published beside them, `m1b.py` the commands. Nothing computes the intervals of a campaign yet, and no new agent Story starts before the owner's decision after `CVN-N018-EG-S08` (Need, section 6). The committee review context is `documentation/process/COMMITTEE_CONTEXT.md`.

## Simplicity

**Minimise the total maintained surface.** Prefer solutions that remove code, files, configuration, dependencies and documentation while keeping the required behaviour. Every addition has a maintenance cost: look for what the change makes obsolete and remove it when safe. When correctness, clarity and research guarantees are equal, the smaller solution wins. The ADRs win over this section.

**Before writing**
- Look for an existing helper, type or pattern in the repository, and reuse it.
- Prefer, in order: delete code, change existing code, use the standard library or an already pinned dependency, write new code. A new dependency is a last resort (A0006).
- No new file or module when an existing one is the natural home.

**While writing**
- No option, parameter, extension point or configuration key without a current use. "Later Epics will need it" is not a current use.
- No protocol, factory or base class for a single implementation, unless it marks an architectural boundary (the strategy contract, the data reader, the registry) or a demonstrated test need.
- Default to functions and immutable data. Use a class to protect state, manage a resource or carry an invariant; prefer composition to inheritance.
- Extract a function when it is reused or makes its caller clearer. Two similar occurrences are fine; consider factoring at the third.
- Validate strictly at boundaries: charters, hypothesis specifications, data files, strategy outputs, the registry. Inside them, trust the types.
- Never swallow an exception or return a silent default (A0007).
- Comment the why when it is not obvious, never the what.
- Each test brings a distinct proof of an observable behaviour or an ADR invariant; parametrize variants. Never delete or weaken a test to make it pass.
- Create no document, example or summary beyond what the plan or the Story process requires.
- Size is a design question, never a reason to split artificially: review a function above 50 lines, a module above 400, a test file above 500.

**Scope**
- Change only what the plan requires: no opportunistic reformatting or renaming. Report other problems at the end of the reply.
- Remove what the change makes obsolete in the same PR. A refactoring independent of the change goes in its own PR, because squash-merge erases commit boundaries.

**Never traded for brevity:** the verdict rule, the admission gate, the atomic trial debit, the truncation and control tests, the custody of sealed data, typed failures, readable names.

**Before opening the PR**, re-read the full diff and remove whatever the plan does not need.

## Environment

- Python **3.14.11**, pinned in `.python-version`; the devcontainer image is pinned by tag and digest and checks the interpreter version at creation.
- `uv` **0.14.0**, installed with `pip install --require-hashes -r .github/uv-requirements.txt` (devcontainer and CI).
- Every tool runs through `uv run --locked …`. Never `pip install` into the project environment, never `uv lock` without a dependency PR (G6, A0006).
- The live registry, access logs and market data live outside the working tree and outside agent workspaces (A0002 invariant 4). The campaigns have one fixed root in the owner's home folder (`ROOT` in `registry.py`), denied to Claude Code. The git-ignored `local/` folder holds development material only; Claude Code is denied to read it.

## Commands

| Command | What it does |
|---|---|
| `make hooks` | Installs the pre-commit hooks (`forbidden-local-files`, `forbidden-strings`, secret scan, `lint`, `typecheck`) |
| `make obs-check` | Observability probe of the governance tooling, from the path set in the git-ignored `.governance.mk`. Every governance skill starts with it |
| `make lint`, `make typecheck`, `make test` | Ruff, `mypy --strict`, pytest through `uv run --locked`. `make test` needs a running Docker daemon; the isolation tests fail without it and are never skipped |
| `make bench-image` | Pulls the bench's container image, pinned by digest in `bench.py`; once before `make test` |
| `make m0` | Commands of M0 (`ARGS="run …"`, `"score …"`, `"correct …"`). `run` calls the real model with the owner's key, costs money and uses the hidden batch, once: only the owner launches it, never a test. `score` reads the records again, without any call |
| `make m1b` | Commands of M1b (`ARGS="trial --key …"`, `"run --key …"`, `"score trial-1"`). `trial` and `run` call the real model with the owner's key and cost money: only the owner launches them, never a test. Ctrl-C stops after the attempt in progress; started again at the same commit, the command goes on |
| `make dry-run` | The dry run of the judge on dummy data, in the real folder of the campaigns. It opens its campaign once: only the owner launches it, never a test. Started again at the same version, it closes an interrupted campaign, as failed unless the exercise was complete, and only reports on a closed one |
| `make policy-render` | Regenerates the path-instruction blocks of `.coderabbit.yaml` from `.github/guardrails/policy.toml`; CI fails with `policy_render_stale` if they differ |
| `make script-tests` | Tests of the repository scripts: `python3 -m unittest discover -s scripts/tests -t .` |
| `make committee`, `make meeting`, `make story-create`, `make story-import`, `make story-sync`, `make story-state` | Governance capabilities through `scripts/gov.sh` and `.governance.mk` (`ARGS="..."`); they refuse with `event=gov_refused` when a capability is not wired |

The repository's own scripts (`scripts/`) use the standard library only.

## Tests

- **No test reads real market data or sealed data, calls the network or needs a real key.** Fixtures are synthetic, generated or written by hand (A0009 invariant 4).
- Contract tests of the strategy contract (truncation, causal reference) live in `tests/contract/`; control tests (negative and positive controls, qualification of the judge) in `tests/controls/`. Both folders are `sensitive` paths.

## Target architecture

Decided by the ADRs, built by the Epics; create a module only in the Story that needs it.

- **Strategy** (A0003): a function from a hypothesis specification and point-in-time market data to target positions at a decision time. It never computes returns, costs or performance.
- **Judge** (A0002, A0004): admission gate (minimum detectable effect), simulation engine, registered tests, verdict. Qualified at campaign level before it may render a verdict.
- **Registry** (A0002): private, append-only, written by the judge only; charter and closing hashes are anchored in `anchors/anchors.txt`.
- **Data reader** (A0002): separate from the judge; sole custody of sealed confirmation data, one authorised opening, its own access log.
- **Bench of M0 and M1b** (A0002, A0013): runs the methods in containers without network, under the same ceilings, and records every attempt outside the repository. For M0 only, the agent is a loop driven by the bench.
- **Agents**: skills of a coding agent. They receive briefs, specifications, code and approved summaries; never market data, the registry or access logs.

## Rules from the ADRs

Reminders only. Read the full ADR in `documentation/adr/` (index: `index.md`) before touching its subject.

**Research integrity**
- The verdict is computed by code from registry inputs; nothing is copied from a model output. The committee can challenge a protocol, never a verdict (A0002, A0012).
- Agents never read market data, the registry or access logs. Strategy code runs as a reviewed, pinned version without general file or network access (A0002).
- Positions at a decision time depend only on data available then; every strategy passes the truncation test. One execution convention, one cost table, a point-in-time universe, a benchmark on the same calendar (A0003).
- No trial without admission: `E_expected ≥ MDE > E_min`. The trial debit is atomic and precedes evaluation. The verdict set is closed. No second confirmation look (A0004).
- Sealed data is absent from the machine until its single authorised opening. Dates before 2026-05-01 never serve confirmation (Need, section 5).
- No order, no venue credential, no trading client (A0002 invariant 10).

**Repository**
- Nothing private in the repository: no secret, host, tracker address or personal data; no market data, registry content, access log or candidate result other than an approved aggregate. Use `example.invalid` and synthetic fixtures (A0009, A0011).
- No silent fallback: invalid configuration, charter or data stops with a code; nothing is filled or repaired implicitly (A0007).
- One `log_event` helper; no market data, candidate result or registry content in any log field (A0008).
- Minimal, exact-pinned, hash-locked dependencies from public PyPI only; GitHub Actions pinned by SHA (A0006).
- Paths and allowed lists come from `.github/guardrails/policy.toml`, the single source; link to it, never copy its lists.

**Governance**
- ADRs are per-file, numbered and in English; every invariant is checkable in the repository or marked *(process)* with its proof (A0001).
- **The agent never merges, never pushes to `main`, and never edits rulesets or branch protection** (A0010); `.claude/settings.json` denies these commands. It never writes a waiver either.
- OpenProject orchestrates; use identifiers only; the laboratory never contacts it (A0011).
- Every plan carries a verdict block and every sensitive PR an evidence block; the owner checks the sessions (A0012).

## The Story process

Follow the 14 steps of `documentation/process/STORY_WORKFLOW.md`; read it before starting or advancing a Story. What must never be missed:

- One Story in progress at a time, on a branch `<type>/<story-id-lowercase>-<slug>` from `main`. Start with `make obs-check`, then read the Story, its carried obligations (`documentation/process/CLAUDE_CODE_SESSIONS.md`) and the ADRs it touches.
- No implementation before the plan dossier has a `PASSED` committee verdict or an owner's waiver. A departure from the plan goes back to the committee.
- Before the PR: `/simplify` once code exists, then `pre-commit run --all-files`, `make lint typecheck test`, `make policy-render` and the forbidden-strings check.
- PR title `type(STORY-ID): summary`; use the PR template; body with `Story: <id>`, `Closes #<n>` or `Refs #<n>`, and `## Dependencies` when manifests change.
- If a `sensitive` path changed, the PR needs a committee review and its `committee_review` evidence block. Any change after the reviewed head (other than the dossier's verdict block) invalidates it: review again.
- Log each committee session as a meeting before the state transition it supports. The owner merges; afterwards, check that every session is logged, carry the obligations for later Stories, and complete the post-merge actions and acceptance criteria before the Story moves to `Closed`.

Skills: `/create-story`, `/committee-review`, `/story-advance`, `/cr-round`.
