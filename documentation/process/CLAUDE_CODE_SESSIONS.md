# Claude Code sessions

Prompts to start the next Stories, and the obligations each later Story carries from the plan of `CVN-N018-EA-S01` (`documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`) and from the ADRs. Replace `<n>` and dates with the values the owner gives. Each prompt is self-contained.

## Before the first session (owner)

1. The tracker project `cvntradeag` exists, with the Need `CVN-N018`, the seven Epics, the bootstrap Story and the four Stories of M0 as work packages, and the versions M0 to M4 (`documentation/process/GOVERNANCE_TOOLING.md`, tracker-side checklist).
2. After the PR of `CVN-N018-EA-S01` merges: apply `documentation/process/GITHUB_SETUP.md` and record the evidence on the Story's issue.
3. On each clone that runs governance targets: `.governance.mk`, `.forbidden-strings`, `make hooks`.
4. `make obs-check` passes. No skill runs until it does.

## Story `CVN-N018-EA-S02` — No real order, no private data, and an isolated bench for the three methods (M0)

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
- the isolated bench of M0: one synthetic file feeds the script (A), the single model call (B)
  and the agent (C), with the same information and ceilings; the answers, the registry and any
  order are out of their reach; only the authorised model and the declared local tools are
  reachable;
- the record of each attempt, written before its launch: versions, duration, calls, output,
  outcome and cost (A0013 invariant 8). The methods themselves come with CVN-N018-EF-S01 and
  CVN-N018-EG-S01: stubs are enough here;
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
outcome; the visible examples it is developed on, and the SHA-256 of the first hidden batch, frozen
beforehand and never read. The agent never decides admission. Then stop for the committee.
```

## Carried obligations

Copy each list into the Story when it is created and into its plan dossier as acceptance criteria. Every item is planned, not executed.

### `CVN-N018-EA-S01`, after merge (owner)

- [ ] GitHub settings applied as in `GITHUB_SETUP.md`: capture before, target, observed; evidence recorded on the Story's issue.
- [ ] CodeRabbit installed with "Only select repositories", this repository included.
- [ ] `.governance.mk` and `.forbidden-strings` created on the owner's clone; `make hooks` run; `make obs-check` passes with the service name `cvntradeag-governance`.
- [ ] The Need, the seven Epics, this Story and the four Stories of M0 exist as work packages; their `wp#<n>` are in the documents. The versions M0 to M4 exist in the tracker.
- [ ] Owner decision recorded on the initial allowed runtime dependencies (`policy.toml`) and on the open decision of A0013.

### `CVN-N018-EA-S02`, the first code Story

- [ ] A compatibility test runs the gate with the evaluator and policy of this repository's bootstrap squash commit, extracted from that commit, with the workflow's arguments. It reads the evaluation of the historical evaluator itself (`outcome`, exit code, rules), never the gate's exit code, which turns every error into 1. A compliant PR gives `PASS` with exactly G1 to G6; a non-compliant PR gives `FAIL` with the expected rule named. Any `ERROR` fails the test; two negative controls prove it: an incompatible interface, and a missing or interrupted evaluator. CI keeps the full history for it (`fetch-depth: 0`). Due in the first PR intended for merging after the bootstrap, whatever it changes.
- [ ] `pyproject.toml` and a hash-locked `uv.lock`; exact `==` pins; public PyPI only; versions re-checked before pinning, with dates.
- [ ] The allowed runtime list of `policy.toml` confirmed, or changed with an ADR change in the same PR (G4); no trading client (A0006 invariant 5).
- [ ] The visible skip of `qa` and of the `lint`/`typecheck` hooks is removed; `make lint typecheck test` run.
- [ ] Ruff rules `C901`, `PLR0912`, `PLR0915` (simplicity), `BLE001` and `S110` (A0007 invariant 6) enabled from the first commit, with thresholds stated in the plan.
- [ ] The `log_event` helper and the lint rule against `print` and direct `logging` in `src/` (A0008 invariant 1).
- [ ] The import check of A0006 invariant 5 and the vulnerability audit of invariant 7 in CI.
- [ ] No market data, registry content or candidate result in the repository or in a dossier; private fixtures stay on the private side.

- [ ] Negative control: a committed data file, log or registry fails `repo-hygiene`, including one force-added despite `.gitignore`. Positive control: a synthetic fixture passes. The refused patterns live in `policy.toml` only; `test_hygiene.py` covers each.

- [ ] The three methods receive the same file, information and ceilings (time, cost, tokens for the two model variants); a test on stubs shows that each is refused access to the answers, the registry and any order, and to any network destination but the authorised model.
- [ ] Every attempt is recorded before its launch, then completed with versions, duration, calls and cost; an interrupted attempt stays in the record as a failure (A0013 invariant 8). Tests cover it without calling a model.
- [ ] No model client enters the runtime dependencies without an ADR change (A0006 invariant 5, G4).

### `CVN-N018-EF-S01`, from the bench of `CVN-N018-EA-S02`

- [ ] The model client is one file of `src/`, the only one exempt from the lint ban on network modules; its key stays in the host process and never reaches a container or a log.
- [ ] The provider's own tools (web search and the like) are disabled: they would reach destinations other than the authorised model.
- [ ] The fixed input overhead per call is measured and the bound "one token is at least one byte" is checked on the chosen model, before any real call counts.
- [ ] The client respects `ModelRequest.timeout`, raises `ModelError` only, and reports no usage as `None`, never as zero.
- [ ] If the client is a library, an ADR change in the same PR (A0006 invariant 5, G4).

### Milestone M0 (`CVN-N018-EF-S01`, `CVN-N018-EF-S02`, `CVN-N018-EG-S01`)

- [ ] Synthetic and hidden files only: no market data, no registry, no economic trial (Need, section 6).
- [ ] Cases, correction grid, sample size and number of repetitions frozen before the test; every repetition kept, failures included.
- [ ] First hidden batch, answers and correction grid prepared independently of the agent and frozen before `CVN-N018-EF-S01` starts, their SHA-256 recorded in its plan dossier. `EF-S01` uses visible examples only. Hidden files and answers stay outside the repository and out of reach of the three methods.
- [ ] Three methods compared: deterministic script (A), single model call (B), agent with a verification loop (C); B and C use the same model.
- [ ] The files of the final comparison are disjoint from those of `CVN-N018-EF-S02`; files, budgets, protocol and the three methods are frozen before any run on them. No result on them improves a method before the comparison is closed.
- [ ] The scoring compares each `completed` attempt with the conditions of `batch.json` before it counts: model, call right of the method, input reservation and ceilings, cost at the prices of the batch. The reader of `CVN-N018-EA-S02` checks a trace against itself and its assignment only.
- [ ] `CVN-N018-EF-S02` checks the SHA-256 of the first hidden batch before its first use. A suspected leak replaces the batch and erases no attempt already made.
- [ ] In the comparison, B receives the same information and instructions as C, verification included, and the same total ceilings: its one call may use the whole output ceiling. Real usage is reported. The case is the unit, and C against B measures the whole loop, not verification alone.
- [ ] Every method returns its answer as the text that it produced: the score reads the numbers from this text, without rounding. An answer returned as a JSON object is invalid.
- [ ] Minimum gain and quality margin fixed before the comparison; zero critical violation.
- [ ] Every attempt recorded before launch and kept in the denominator, with its trace and cost; failures score zero; no positive conclusion if a needed trace or cost is irrecoverable; no telemetry export (A0013 invariant 8).
- [ ] The owner's decision recorded: continue with agents, or keep the simplest method that does as well. M0 does not establish K5.

### `CVN-N018-EG-S01`, from the hidden run of `CVN-N018-EF-S02`

The Story ended before the comparison (its record, "Outcome"). The obligations of this list and of the previous one that concern the comparison, its batch and its run have no object left; they apply again if a comparison is resumed.

- [ ] The agent (C) is that of the hidden run: git tree `99434df50e75577795b8c0ab69057ab2429200f3` of `src/cvntradeag/agent/`. Nobody improves it before the comparison is closed.
- [ ] The second batch asks for harder cases: on the first, every attempt was right and the loop changed no score (`too_easy_to_separate`).
- [x] Before any new paid run, the owner reads in the provider's console the cost of the hidden run: about 6.01 USD expected for the workspace, 1.88 before it plus 4.13. A clear difference is explained first. Read on 2026-12-30: 6.01 USD.
- [ ] The plan says, before the run, what is concluded if the methods reach the ceiling again.
- [ ] The first batch, its answers and the records of its run stay closed to the assistant that develops the methods until the comparison is closed. The batch is then a development set and never measures again.

### After M0

- [ ] The single call is the provisional reference, without comparative validation. An agent loop is used beyond it only where a measure shows that it earns its cost.
- [ ] The next measure of an agent, `CVN-N018-EG-S08`, bears on tasks where iterating has a reason: analysing a failed experiment, proposing another hypothesis, naming the missing data. It includes several independent calls with the same total budget: without them, an agent could win by the number of its tries alone. Frozen before the run: the model, the worlds, the common information, the limits, the rule that turns the independent answers into one, and the count of failures. The choice between answers and the feedback are charged to their method; the truth of the worlds is out of reach of the methods and never chooses an answer; the analysis is paired by world.
- [ ] Before any new paid run, the owner reads in the provider's console the cost of the last ones: about 7.76 USD expected for the workspace, 6.01 before the two trials of `CVN-N018-EG-S01` plus 1.75. A clear difference is explained first.
- [ ] The first hidden batch, its answers and the records of its run stay closed to the assistant until the owner decides otherwise.
- [x] The next PR that needs a committee `pr_review` updates `CLAUDE.md` and `documentation/process/COMMITTEE_CONTEXT.md`, both `sensitive`: M0 is over, and the script and the single call are not on `main`.

### Epic B

- [ ] Usage rights of each source recorded with their date; re-checked before the first campaign.
- [ ] Nothing dated 2026-05-01 or later is downloaded (Need, section 5). The reader of a charter does not enforce it: it accepts a research period that ends later. The rule is applied before any real read.
- [ ] A data defect stops the run with a code; no implicit fill (A0007 invariant 3).

### `CVN-N018-EC-S01` and `CVN-N018-EC-S02`, from the plan of `CVN-N018-EA-S03`

- [ ] The judge gives the eleven verdicts of `tests/controls/reference_verdicts.json`, which does not change. R02 and R08 differ by the expected effect alone: a change of it after admission changes nothing.
- [ ] Settle, before writing the verdict rule, the verdict when a charter requires a positive absolute return and only this condition fails: the Need speaks of excluding "a required effect", A0004 of excluding `E_min`.

### From the plan of `CVN-N018-EC-S01`

- [x] `CVN-N018-ED-S01` records every screening attempt, admitted or refused, with its inputs, the justification of the expected effect, its reasons and the hash of the charter. A larger expected effect after a refusal stays visible.
- [x] `CVN-N018-ED-S01` binds an admission to one hypothesis with its parameters, one screening and one charter, and debits only that hypothesis. The hash of the charter alone is not enough: an admission of A never pays for B.
- [x] `CVN-N018-ED-S01` gives the filter an expected effect on the scale and horizon of the charter. The hypothesis file of M0 has its own horizon: no implicit conversion.
- [ ] `CVN-N018-EC-S04` replaces the dummy `MDE`, caps the compute of screening (`screening_seconds`), and checks the power at the proposed effect if power does not always grow with the effect (Need, section 2).

### From the plan of `CVN-N018-EC-S02`

- [x] `CVN-N018-ED-S01` records the verdict with its two inputs: the reasons as recorded at admission, never computed again, and the evidence. The record says which required effect was excluded.
- [ ] `CVN-N018-EC-S04` measures the joint power: the probability that every condition of `PROMOTE` holds at once, for a candidate that truly meets them all.
- [ ] `CVN-N018-EC-S04` measures the false rejection: how often `KILL` falls on a candidate that truly meets every required effect. A0004 sets no limit for it; the Story reports it and proposes one if needed. A false `KILL` is only one way to miss a good candidate.
- [ ] `CVN-N018-EC-S04` tells the promotion at the first look from the final one, under the registered extension rule. `KILL` instead of `INCONCLUSIVE` changes nothing at the first look; it can lower the final promotion, because it closes the way to a funded extension.
- [ ] `CVN-N018-EC-S04` keeps the dependence between the excess and the absolute return in its simulations, and includes candidates that fail the absolute condition alone.
- [ ] Epic E computes both intervals from the same simulated positions and costs, on the same calendar.

### From the plan of `CVN-N018-ED-S01`

- [x] `CVN-N018-ED-S02` compares the version of the judge recorded in each line with the one that replays, before it checks the lines: the registry checks each recorded answer of the filter and each verdict with the current rules.
- [ ] `CVN-N018-ED-S04` declares the batch before any research verdict; the reader checks the authorisation and the expected checksums by itself; decide whether it needs its own journal code.
- [ ] `CVN-N018-ED-S05` refuses a judge whose version changes during a campaign, and keeps an independent copy of the last hash of both files, against a replaced campaign or a restored access log. The window to cover starts when a line of the access log is committed and ends when the registry, or an independent witness, records its hash. It includes a reader killed after `opening` and before `read`.
- [ ] `CVN-N018-ED-S05`, before the first real campaign: the owner looks again at telemetry (A0013 invariant 7), for example neutral events only: start, end, duration, code.
- [ ] `CVN-N018-EC-S04` debits the statistical error and the compute in the same transaction as the trial.
- [x] `CVN-N018-EA-S04` uses an anchored charter, or a temporary repository; never a way around the check. It fetches `main` before it opens a campaign, and a failed fetch stops it. It records interrupted trials as failed when it starts again.

### From the plan of `CVN-N018-ED-S02`

- [ ] `CVN-N018-EC-S04` adds to the `judged` and `confirmed` lines what produced the evidence: hashes of the data, of the positions and of the environment, and the seed. The replay refuses to measure from anything else. The Story reviews the tolerance of the replay on the real measure, on two machines.
- [ ] `CVN-N018-EE-S01`: the recorded hash of the strategy code designates code that is still available. A replay finds it, or stops.
- [x] `CVN-N018-EA-S04` says how many trials were measured again, and fails if there is none. The replay runs in another process than the campaign.
- [ ] `CVN-N018-ED-S05` records the commit of an approved judge beside its version, so that an old campaign can be replayed.

### From the run of `CVN-N018-EA-S04`

- [ ] `CVN-N018-ED-S05`, before the first real campaign: every step that precedes the opening is checked on the owner's machine without opening, the folder above the campaigns included. The dry run was first refused there with `root_in_git`.

### Epic D, first Story

- [x] A0013 amended with the rule for the telemetry of the laboratory's runs, before any judge run (A0013 invariant 7).
- [x] The sentinel test of A0008 invariant 5.
- [x] With the registry (`CVN-N018-ED-S01`), `anchors/anchors.txt`: a CI check that an existing anchor is never edited or removed; the judge refuses an unanchored charter (A0002 invariants 4 and 5).
- [x] The reception test of `SECURITY.md`, "Before the first campaign", on dummy data. The item of `SECURITY.md` stays open for the real reader (`CVN-N018-ED-S04`).

### Epic E

- [ ] The truncation contract test fails on a deliberately leaking strategy (A0003 invariant 1).
- [ ] A strategy attempting a file or network access fails (A0002 invariant 3).

### Epic F

- [ ] An import-boundary rule: the agent-facing package cannot import the data layer (A0002 invariant 2).
- [ ] The scripted baseline is defined before `CVN-N018-EG-S01` starts (Need, K5).
