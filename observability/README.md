# Observability — cvntradeAg

Status: **no code yet.** This file is the reference that the first code Stories implement. Decisions: A0008 (structured logging, no market data or result in logs) and A0013 (governance probe, fail-closed; run telemetry decided with the judge).

## What exists today

Only the governance probe. `make obs-check` sends one synthetic `governance_probe` event, with the service name `cvntradeag-governance`, through the owner's observability chain and reads it back; every governance skill starts with it (A0013 invariant 1). Contract and wiring: `documentation/process/GOVERNANCE_TOOLING.md`. The collector's address and credentials stay on the owner's machine (A0013 invariant 4).

## Audit trail and logs

The audit trail of the laboratory is not telemetry: it is the private, append-only registry written by the judge and the data reader's access log, reconciled before any verdict is released (A0002 invariants 4, 7 and 8). Logs are for operation.

Every log line goes through the single `log_event(name, **fields)` helper and has the form `event=<name> key=value` (A0008).

## Events

No event is defined yet. Each Story that adds one lists it here, with its fields and the invariant it serves, in the same PR (A0008 invariant 4).

| Event | When | Notable fields | Source |
|---|---|---|---|
| `governance_probe` | `make obs-check`, emitted by the owner's tooling, never by the laboratory | `probe_id`, `result` | A0013 |

## Never in a log field

Never in any field or log line (A0008 invariant 2):

- a price, a return, a position, a metric or a verdict of a candidate;
- a row of market data;
- registry content or an access-log entry;
- a key or a token.

Also never: exception messages or tracebacks (A0008 invariant 3). Identifiers, counts, durations, versions, hashes and codes are allowed.

## Open decision

Whether the laboratory's runs export telemetry to the owner's chain, and with which fail-closed rule, is decided by the first Story of `CVN-N018-ED` by amending A0013. No run exports telemetry before that (A0013 invariant 7).

## Dashboards

JSON under `observability/dashboards/`, with no address (A0013 invariant 5). None yet. `observability/dev/` is reserved for a local development chain, if a Story needs one.
