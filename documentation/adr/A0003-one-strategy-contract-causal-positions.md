# A0003 — One strategy contract: a hypothesis yields target positions, causally

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Revised the same day after review: causal reference implementation, absolute-return statement.

## Context

Momentum, mean reversion, factor allocation, lead-lag, supervised models and event rules must be comparable. They are comparable only if all of them are reduced to the same object and evaluated with the same conventions for execution, costs, universe and benchmark. Look-ahead is the most common silent error in this reduction.

## Decision

A strategy is a function from a hypothesis specification and point-in-time market data to target positions at a decision time. The judge's simulation engine turns target positions into trades, costs, exposures and returns. Strategies never compute returns, costs or performance.

```python
class Strategy(Protocol):
    def generate_positions(
        self, hypothesis: Hypothesis, market: PointInTimeMarketData, as_of: datetime
    ) -> TargetPositions: ...
```

## Invariants

1. Positions at `as_of` depend only on data available at `as_of`. Every strategy passes the truncation test: positions computed on data truncated at `t` equal positions computed on the full data, up to `t`. Checked by a contract test run on every registered family.
2. A vectorised implementation is allowed only if it matches a causal reference implementation on fixtures and passes the truncation test.
3. The engine applies one execution convention to all strategies: decision at the close of a bar, execution at the close of the next bar. The convention is a protocol constant, not a strategy parameter.
4. The engine computes turnover and costs from position changes with a versioned cost table per venue. Costs are a declared assumption; every verdict reports the maximum cost the hypothesis can bear.
5. The tradable universe is point-in-time: an instrument is eligible at `as_of` only if listed and liquid at `as_of`, by a rule fixed in the protocol. Instruments are identified by a permanent identifier from the instrument reference, never by symbol alone.
6. The engine, not the strategy, values a position when its instrument stops trading, by the delisting rule of the protocol.
7. The benchmark follows the same rebalancing calendar and execution lag as the strategy it is compared with. Checked by the negative control: random strategies show no systematic excess return.
8. A hypothesis specification is declarative and validated against a schema; unknown fields are rejected.
9. Excess return over the benchmark and absolute return are reported separately. A smaller loss than the benchmark is never reported as a profit.

## Alternatives rejected

- One evaluation harness per strategy family — verdicts stop being comparable.
- Strategies returning trades or returns — moves cost and execution conventions into agent-written code.
- An `as_of` loop as the only implementation — too slow on intraday bars; the truncation test gives the same guarantee.

## Consequences

Any idea expressible as positions can be tested, including earlier machine-learning signals. Strategies that need intrabar order logic do not fit and require an extension of the engine, decided by ADR. Residual risk: a look-ahead the truncation test cannot see, such as a data vendor's revised history.

## Rollback

Supersede; registry entries record the contract version they were judged under.

## References

- [ADR index](index.md)
- `documentation/needs/CVN-N018-agentic-quantitative-research-laboratory.md` (Causality boundary)
- Pilot report, 2026-12-26: benchmark and start-of-sample artefacts found by the negative control (amendments 1 and 2)
