# A0008 — Structured logging; no market data, candidate result or registry content in logs

**Status**: draft
**Date**: 2026-12-26
**Introduced by**: `CVN-N018-EA-S01`
**Supersedes**: none · **Superseded by**: none
**History**: New. Adapted from the ADR of the same number in the owner's other governed repositories.

## Context

Logs travel further than the data they describe: into terminals read by agents, into issues and pull requests, and into any telemetry export. A candidate's performance in a log line would reach an agent that must not see it (A0002 invariant 2).

## Decision

One `log_event(name, **fields)` helper writes `event=<name> key=value` lines. No `print` and no direct `logging` call in `src/` outside it. The registry and the data reader's access log are the audit trail (A0002); logs are for operation.

## Invariants

1. No `print` and no `logging` call in `src/` outside the helper (lint rule, from the first code Story).
2. The following are never in a field: a price, a return, a position, a metric or a verdict of a candidate; a row of market data; registry content; an access-log entry; a key or a token. Identifiers, counts, durations, versions, hashes and codes are allowed.
3. Error events carry a stable `code` and the exception's type name only, never its message or a traceback, because a data or validation error can quote its input.
4. Event names and their fields are listed in `observability/README.md`, not here (A0001 invariant 5).
5. A sentinel test plants a sentinel value in synthetic market data and in a synthetic candidate's results, forces each failure path, and asserts that the sentinel appears in no log line (from the Story that builds the judge).

## Alternatives rejected

Free-form messages and exception text (leak-prone); logging candidate metrics for convenience (opens the channel that the isolation rule closes).

## Consequences

Debugging a result needs the private registry and the engine, not the logs.

## Rollback

Not applicable.

## References

- [ADR index](index.md)
- `observability/README.md`
- Plan dossier `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md`
