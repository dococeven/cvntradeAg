# CVN-N018 — Agentic quantitative research laboratory

**need_id**: `CVN-N018` · **wp**: `wp#299` · **Issue**: #1
**Status**: `draft`
**Created**: 2026-12-26
**Owner**: the repository owner
**Repository**: `cvntradeAg` (public)
**Related**: `CVN-N001-EK`, `ADR-0102` (methodological precedent)

> Use identifiers only. Keep tracker addresses and links out of the public repository.

## 1. Need and impact

The research lead needs to know which hypotheses the available data can resolve before committing a trial. After the trial, an independent reviewer must be able to reconstruct the decision and account for every use of protected data.

Agents may propose hypotheses, implement strategies and challenge assumptions. A versioned judge alone admits trials, computes returns and records verdicts. **A defensible rejection is a successful research outcome.** Profitability and the value of agent assistance are separate questions.

In the 2026-12-26 pilot (`H01–H12`), none of twelve hypotheses earned promotion. Two candidates selected afterwards entered a separate confirmation exercise. Neither met its threshold. With 24 simulations per effect size, the promotion rate was 0% at a planted annual net advantage of 30% and 83% at 100%. The next campaign must estimate its own power before it starts.

## 2. What earns a trial

The operator approves the campaign charter before evaluating candidates. It fixes the claim, eligible universe, benchmark, evaluation period, execution and cost rules, capacity, error limits, trial and compute budgets, confirmation slots and stopping rule. Each proposal states a mechanism, a falsifying observation, a parameter set and an independently justified expected effect. The operator caps expected effects by family. Agents cannot change the cap.

Use one scale and horizon for all three quantities. For example, measure annual net excess return over a named investable benchmark. State separately whether positive absolute return is required. A smaller loss than the benchmark cannot establish absolute profitability.

| Quantity | Definition and authority |
|---|---|
| `E_min` | Smallest worthwhile true effect after costs. The operator sets it before screening. |
| `E_expected` | Plausible true effect proposed before testing. It affects admission only. |
| `MDE` | Smallest tested true effect, counted from zero and not from `E_min`, for which the whole procedure, through selection and confirmation, promotes with the required power under the declared scenarios. The judge estimates it without opening confirmation data. |

**Admit only if** data rights, coverage and causal execution checks pass, the judge release is qualified and `E_expected ≥ MDE > E_min`. Promotion must show an effect above `E_min`, so an `MDE` at or below `E_min` reveals a faulty procedure, not a more sensitive one. For multiple criteria, qualify the joint decision. Verify power at the proposed effect if power may be non-monotone. If a prerequisite fails, record `INFEASIBLE`, the reason and a remedy without charging a trial. Log screening attempts and cap their compute. Screening must reveal no candidate performance.

## 3. Decision lifecycle

1. **Register.** Freeze the charter, eligible candidates, selection rule, data partitions, strategy and judge versions. Commit the charter hash to the public repository before the first trial. Block equivalent rejected proposals unless a recorded reopening condition holds. Reserve the error allocation and debit the trial atomically before evaluation. Exhausted budgets block execution. A duplicate request returns the recorded state without re-execution.
2. **Evaluate.** The judge simulates execution of the target positions. It applies the registered tests and accounts for selection, multiple comparisons and any planned second look. It alone writes the private, append-only registry.
3. **Confirm.** Only candidates promoted in research may enter the predeclared confirmation batch. Freeze its members before one authorised opening, and fetch the confirmation data only then. Previously inspected dates cannot become fresh evidence by changing venue, strategy or campaign name. Release only the approved result.
4. **Close.** Record the verdict, scope, uncertainty, costs, budget and evidence identifiers. An integrity failure invalidates the run and blocks promotion. Keep the audit trail and any data exposure recorded.

| Verdict | Evidence and consequence |
|---|---|
| `INFEASIBLE` | A prerequisite is missing. Resolve it before applying again. |
| `KILL` | The registered rejection rule excludes a required effect. Close only the claim tested. |
| `INCONCLUSIVE` | Neither boundary is met. Close unless one research extension on additional data was funded and statistically accounted for in advance. No second confirmation look. |
| `PROMOTE` | Evidence clears every required threshold. Research permits confirmation only. Confirmation supports a claim only within its tested scope. |

This Need explicitly allows `INCONCLUSIVE`. An extension adds observations only. Any change to the strategy, benchmark or decision rule requires a new registration and fresh evidence.

## 4. Acceptance criteria

| ID | Release requirement | Evidence |
|---|---|---|
| K1 | The probability of any false promotion per campaign is at most 5% in each declared null or mixed scenario. At the declared MDE, end-to-end power reaches at least 80%. | Validate on fresh simulation draws preserving time and asset dependence. Freeze precision and sample sizes. Use simultaneous 95% upper bounds for error and lower bounds for power. |
| K2 | Every charged trial has a prior passing admission record. Every refusal has a reason and zero statistical debit. | Reconcile all proposals, admissions, launches and debits, including duplicates and concurrent requests. |
| K3 | Every replay preserves the verdict exactly and metrics within registered tolerances. Independently recompute the first campaign's decisive statistics during the authorised run. | Pin data, code, environment, seeds and policy. Compare before rounding. Replay every release fixture and a fixed research sample. Keep confirmation sealed after use. |
| K4 | Zero excess trials, unauthorised reads or unlogged openings. | Reconcile the reader's access log with the registry. Test denial, concurrent launches, interruption after opening and retry. A missing log blocks execution. |
| K5 | An agent translates a brief into an admissible hypothesis. After approval, the campaign reaches a verdict unattended. | Preserve the proposal, human modifications, authorisation and execution trace. Report operator time, cost per valid verdict and protocol violations beside the scripted baseline: the same charter run from a fixed, human-written hypothesis list. The comparison is descriptive. |

## 5. Boundaries

- **Authority.** One operator holds every human role, so independence is mechanical. The owner approves judge releases and campaign locks. The judge starts only from a charter whose hash is already committed to the public repository; no manual launch path exists. Run only reviewed strategy versions. The committee can challenge a protocol and reviews the reconstruction of the first campaign. It cannot change a verdict.
- **Causality.** A strategy receives only information available at decision time and returns target positions. The judge owns fills, fees, turnover, benchmark and returns. Vectorised code must match a causal reference on fixtures and pass truncation tests.
- **Data.** Start with free spot archives: Binance for research and Kraken as cross-venue control, within the periods qualified by the dated inventory of the data audit (2026-12-26). Its yearly counts are upper bounds: an asset listed for one month counts for the year. Qualify each venue and period using dated membership, delistings, symbol changes, gaps, publication delays and usage rights. Document survivorship risk. Resolve missing licences before registration. A purchase requires an approved feasibility case and verified retention and replay rights.
- **Fresh evidence.** Dates before 2026-05-01 were inspected by the pilot or by the historical system. They may serve research, never confirmation. Confirmation data is absent from the machine until its authorised opening.
- **Isolation.** Keep market data, the live registry and access logs private and outside agent workspaces. A data reader separate from the judge performs the single opening authorised by the charter and writes its own access log. Run approved strategies without general file or network access. Restrict outputs to validated positions. Agents see only approved summaries. CI rejects private files. Publish only permitted aggregates, schemas, code, synthetic fixtures and hash anchors.
- **Scope.** Run locally with Python and Parquet. Exclude live orders, real capital, derivatives and clusters. Introduce orchestration only for a demonstrated need. Keep the historical trading system read-only.

## 6. Delivery and founding decisions

The seven Epics are permanent: every Story belongs to one Epic and to one milestone. Milestones drive delivery and cut across the Epics.

| Milestone | Purpose | Stories | Exit evidence |
|---|---|---|---|
| **M0 — Agentic MVP** | Show, at the lowest cost, whether an agent adds value when it prepares and checks a hypothesis | `EA-S01` (governance layer), `EA-S02`, `EF-S01`, `EF-S02`, `EG-S01` | On synthetic and hidden reference files only: an agent turns a brief into a refutable hypothesis file, its checks are measured against cases with and without a defect, and three methods are compared at fixed resources: a deterministic script (A), a single model call (B) and the agent with its verification loop (C). C against B isolates the loop, B against A the model. The owner records the decision: continue with agents, or keep the simplest method that does as well. |
| M1 — Minimal laboratory | Show that the judge works, on dummy data | `EA-S03`, `EA-S04`, `EC-S01`, `EC-S02`, `ED-S01`, `ED-S02` | The dry run: a free refusal, one debit for two concurrent requests, an interrupted read without reopening or promotion, the four verdicts on the acceptance cases, and a replay that reproduces the verdict. |
| M1b — Contribution of the agent | Answer the question that M0 left open, on a task where iterating has a reason | `EG-S08` | On synthetic worlds whose true effects are known, three methods with the same total budget: one model call, several independent calls, and an agent that reads why a proposal failed before the next one. The verdicts come from the judge of M1. Measured: true effects found and false ones promoted, with uncertainty; minimum gain fixed before the run. The owner records the decision. |
| M2 — Scientific qualification | Qualify the data, the simulation and the statistics | `EB-S01`, `EB-S02`, `EB-S03`, `EB-S04`, `EC-S03`, `EC-S04`, `ED-S03`, `ED-S04`, `EE-S01`, `EE-S02`, `EE-S03`, `EE-S04`, `EE-S05`, `EF-S03` | Dated universe and disjoint periods, or a documented reason to stop; causal simulation reconciled by hand; the judge qualified on whole campaigns (K1). **Stop here** if no family has an `MDE` at or below its plausibility cap, and record the data or design that would change this. |
| M3 — First campaign | Obtain one independent economic verdict | `ED-S05`, `EF-S04`, `EF-S05`, `EG-S02`, `EG-S03` | K1–K4 evidence checked before the start; one new, authorised campaign; K5 verified; the independent review archived and the conclusions of section 7 recorded. |
| M4 — Enrichment | Extend scientific and agentic capabilities, one comparison at a time | The twenty comparative Stories listed in the Epics | Each variant is kept only if its measured contribution justifies its cost and complexity. |

Rules of the sequence:

- M0 runs in this order: `EA-S02`, which also delivers the isolated bench of the three methods; `EF-S01`, developed on visible examples only; `EF-S02`, on a first hidden batch; `EG-S01`, on a second, independent one. The first batch, its answers and its correction grid are prepared independently of the agent and frozen before `EF-S01` starts. Hidden files and answers stay outside the repository and out of reach of the three methods.
- The final comparison of M0 uses cases disjoint from those that tested the agent in `EF-S02`. Cases, budgets, protocol and the three methods are frozen before any of them is run on those cases.
- M0 touches no market data, no registry and no economic trial. It proves one precise capability of the agent and does **not** establish K5, which is assessed at M3.
- **M0 ended on 2026-12-30 without the comparison of the three methods**, under the stop rule of the plan of `CVN-N018-EG-S01`: a single model call was right on almost every visible example, even made harder. The added value of the agent is not demonstrated; the single call is the provisional reference, without comparative validation.
- M1 follows M0 whatever M0 concludes: the judge is needed with or without agents. The data work of Epic B may start in parallel with M0.
- M1b follows M1 and precedes M2. **No new agent Story starts before `EG-S08` is closed and the owner has written what the agent must do better than a single call, and how it is measured.** Without a demonstrated gain, inconclusive result included, the single call is kept, and the later agent Stories are restated with it. The result holds for synthetic worlds only and does not establish K5.
- The difficulty of `EG-S08` is tried at low cost before its run, with a stop rule, as in `EG-S01`.
- No new economic trial runs before M2 is complete and the K1–K4 evidence is in place.
- Trading, brokers, derivatives and order execution are outside this Need.

The three founding decisions (the governance decisions A0001 and A0006 to A0013 are listed in `documentation/adr/index.md`):

- `A0002` — Agent permissions, judge authority, custody of sealed data and registry integrity.
- `A0003` — Causal target positions, simulation conventions and reference tests.
- `A0004` — Feasibility, calibration, statistical budgets, verdict boundaries and stopping rules.

## 7. Closure

The owner may mark this Need delivered only when K1–K5 pass and an independent reviewer can reconstruct the decision. Record two conclusions separately.

- **Laboratory.** Does the process produce trustworthy decisions? Report how agent assistance compares with the scripted baseline. One autonomous run alone establishes no productivity gain.
- **Economic claim.** Which effect, if any, survived independent confirmation under the specified costs and capacity? Without confirmation, close the campaign without an economic endorsement.

Neither decision authorises trading.
