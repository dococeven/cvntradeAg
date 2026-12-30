# Observability — cvntradeAg

Status: **first code**, the bench and the agent of M0. Decisions: A0008 (structured logging, no market data or result in logs) and A0013 (governance probe, fail-closed; run telemetry decided with the judge).

## What exists today

The governance probe, and the local logs of the bench. `make obs-check` sends one synthetic `governance_probe` event, with the service name `cvntradeag-governance`, through the owner's observability chain and reads it back; every governance skill starts with it (A0013 invariant 1). Contract and wiring: `documentation/process/GOVERNANCE_TOOLING.md`. The collector's address and credentials stay on the owner's machine (A0013 invariant 4).

## Audit trail and logs

The audit trail of the laboratory is not telemetry: it is the private, append-only registry written by the judge and the data reader's access log, reconciled before any verdict is released (A0002 invariants 4, 7 and 8). Logs are for operation.

Every log line goes through the single `log_event(name, **fields)` helper and has the form `event=<name> key=value` (A0008).

## Events

Each Story that adds an event lists it here, with its fields and the invariant it serves, in the same PR (A0008 invariant 4).

| Event | When | Notable fields | Source |
|---|---|---|---|
| `attempt_started` | A bench attempt is recorded, before its container starts | `attempt` | A0013 invariant 8 |
| `attempt_refused` | A method asked for something it may not have | `attempt`, `code` (`limit_exceeded`, `order_refused`, `type_refused`) | A0002 invariant 10 |
| `attempt_ended` | The attempt's end is recorded | `attempt`, `outcome`, `seconds`, `calls` | A0013 invariant 8 |
| `batch_stopped` | A call used more tokens than its reservation, or the next attempt does not fit in the budget; the attempts left are not started | `code` (`usage_over_reservation`, `budget_exhausted`) | A0013 invariant 8 |
| `model_call_failed` | A call of the real model failed | `code` (`timeout`, `not_started`, `connection`, `http_<status>`, `unreadable`, `key_in_reply`), never the provider's text | A0007 |
| `budget_read` | Before the measurement, then before the batch is assigned | `known`, `imputed` (unknown costs at their maximum), `next`, in USD | A0013 invariant 8 |
| `text_measured`, `measurement_ended` | Real calls on visible texts, just before the hidden run | `text` (its number), `reserved`, `input_tokens`; `cost` | A0013 invariant 8 |
| `class_graded`, `class_outcome`, `rates_computed`, `loop_described`, `result_read` | A batch of synthetic M0 files is scored. By class only: no line says whether one attempt is right | `kind`, counts, rates in percent, `cost_known`, `cost_unknown`; `outcome`; `made_right`, `made_wrong`; `reading` | A0013 invariant 8 |
| `answer_corrected` | A human correction is recorded | `attempt` | A0002 |
| `m0_refused` | A command of M0 is refused, or stops | `code`, or the type of a file error | A0007 |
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
