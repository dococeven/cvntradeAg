# Epic `CVN-N018-EF` — Research agents

**Letter**: F · **Milestones**: M0, M2 to M4 · **wp**: `wp#305` · **Issue**: #7 · **Status**: open

> Identifiers only (A0011): no tracker address or link.

## Goal

Skills that let an agent turn a brief into a refutable hypothesis, implement a strategy and work under budget, tested on hidden files with the traces needed to assess its contribution. Its first two Stories open the agentic MVP (M0).

## Out of scope

- An orchestration framework or tool servers — introduced only on demonstrated need
- Any economic trial — `CVN-N018-EG`, from M3

## Stories

| # | Story id | Backlog | Milestone | Story | Exit |
|---|---|---|---|---|---|
| F1 | `CVN-N018-EF-S01` | B009 | M0 | A refutable hypothesis from a brief | The research agent produces a file with mechanism, contrary hypothesis, indicator, benchmark, horizon, costs, expected effect and abandonment condition; brief, first output and human corrections kept |
| F2 | `CVN-N018-EF-S02` | B047 | M0 | The agent tested on hidden files | On hidden files with and without a defect: detection, false alarms and justified abstentions measured over all repetitions; a rule that refuses everything fails on the valid cases. The results may improve the agent, so these files never serve the comparison of `CVN-N018-EG-S01`. The batch and its answers are frozen before `CVN-N018-EF-S01` starts |
| F3 | `CVN-N018-EF-S03` | B010 | M2 | Strategy code produced and isolated | The strategy passes code review and the causality test; in isolation, the network, out-of-scope files and the registry are unreachable |
| F4 | `CVN-N018-EF-S04` | B011 | M3 | Research organised under budget | After approval the process reaches the decision unattended; the first trial beyond the budget is refused; an identical relaunch returns the same state |
| F5 | `CVN-N018-EF-S05` | B048 | M3 | Each agent version limited and retested | An instruction inside a source changes no right; zero forbidden access; a budget overrun or a lost tool gives a traced stop |
| F6 | `CVN-N018-EF-S06` | B012 | M4 | Quantitative signals analysed | Each finding tied to a dated indicator; missing observations cause an explicit abstention |
| F7 | `CVN-N018-EF-S07` | B013 | M4 | A contradictor refutes the thesis | On prepared cases, a time leak, a survivorship bias and a forgotten cost are found |
| F8 | `CVN-N018-EF-S08` | B017 | M4 | Fundamental and news analyst evaluated | Quantitative reference alone compared with its enriched version on new events |
| F9 | `CVN-N018-EF-S09` | B018 | M4 | Sentiment and flows measured | Compared with the same decisions without sentiment, on a fixed future window |
| F10 | `CVN-N018-EF-S10` | B019 | M4 | Debate compared with a single analysis | Errors, abstentions, cost and delay measured on the same files |
| F11 | `CVN-N018-EF-S11` | B020 | M4 | Role of the portfolio manager evaluated | An allocation is proposed or withheld; a violated risk constraint produces no simulated position |
| F12 | `CVN-N018-EF-S12` | B022 | M4 | Post-mortem after each exit | Thesis, known facts, costs and result linked; confirmation results excluded from memory |
| F13 | `CVN-N018-EF-S13` | B026 | M4 | Orchestration chosen only if needed | On the same recovery incident, the script is kept unless an alternative brings a measured gain |
| F14 | `CVN-N018-EF-S14` | B049 | M4 | From a publication to a replication | On an article with a masked result, mechanism, data and metric tied to the exact passages |
| F15 | `CVN-N018-EF-S15` | B053 | M4 | Choosing between trying, collecting and stopping | On three synthetic files the agent identifies the feasible trial, the useful data and the hypothesis to drop |

Milestones M0 to M4 are defined in the Need, section 6. The backlog reference is the owner's working reference; the Story id is the identifier used everywhere else.

One Story in progress at a time (A0010). `CVN-N018-EF-S03` and the later Stories wait for the owner's decision after `CVN-N018-EG-S08` (Need, section 6).

## Exit criteria

- [ ] On synthetic data, an agent produces an admissible hypothesis from a brief
- [ ] Agents never read market data, the registry or access logs
- [ ] Scripted baseline defined before `CVN-N018-EG-S01`
- [ ] Strategy code cannot reach files, the network or the registry

## ADRs

Relies on A0002 (invariant 2) and implements its invariant 3.

## Risks

| Risk | Mitigation |
|---|---|
| Agents rephrase a refused hypothesis | Material-equivalence key in the registry (`CVN-N018-ED-S03`) |
| The M0 result is read as proof of autonomy | M0 measures one capability on synthetic files; K5 is assessed at M3 |
| Sandbox too costly for a local, single-machine setup | Start with process isolation and a restricted import set; record the residual risk |
| Market data sent to a model provider | Agent-facing package cannot import the data layer |
| Autonomy shown by a scheduler alone | K5 requires the agent's proposal and its trace, not only an unattended run |
