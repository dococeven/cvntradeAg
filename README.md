# cvntradeAg

cvntradeAg is an agentic quantitative research laboratory for crypto spot markets. Agents propose hypotheses, write strategy code and challenge protocols; a deterministic, versioned judge alone admits trials, simulates execution and records the verdict (`INFEASIBLE`, `KILL`, `INCONCLUSIVE` or `PROMOTE`). Before any trial, the judge estimates the smallest effect the data can detect, and refuses a hypothesis that cannot be measured. A defensible rejection is a successful research outcome. The laboratory runs locally, places no order and holds no venue credential.

**Status: first code.** The repository holds its Need, Epics, ADRs, process, guardrails and CI, the isolated bench that will compare three ways of preparing a hypothesis (a script, a single model call and an agent), and the agent. The judge and the data arrive in later Stories. It contains no market data, no registry content and no result: only code, schemas, synthetic fixtures, permitted aggregates and hash anchors are ever published here.

- [Need `CVN-N018`](documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md) — what the laboratory must prove, and how it is accepted
- [Epics](documentation/epics/) — the seven Epics, `CVN-N018-EA` to `CVN-N018-EG`
- [Architecture decision records](documentation/adr/index.md)
- [CLAUDE.md](CLAUDE.md) — environment, commands, architecture and rules
- [SECURITY.md](SECURITY.md) — reporting a vulnerability, threat model, accepted risks
- [Story workflow](documentation/process/STORY_WORKFLOW.md)
- [Hash anchors](anchors/README.md) — public proof that a campaign's charter predates its results

Nothing in this repository is investment advice, and no result recorded here authorises trading.

## License

[MIT](LICENSE)
