# Observability — cvntradeAg

Status: **first code**, the bench and the agent of M0, the benchmark of M1b, the registry of the judge, its dry run. Decisions: A0008 (structured logging, no market data or result in logs) and A0013 (governance probe, fail-closed; judge runs export no telemetry).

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
| `attempt_ended` | The attempt's end is recorded | `attempt`, `outcome`; for M0 also `seconds`, `calls`, which in M1b would tell who found something | A0013 invariant 8 |
| `batch_stopped` | A call used more tokens than its reservation, or the next attempt does not fit in the budget; the attempts left are not started | `code` (`usage_over_reservation`, `budget_exhausted`) | A0013 invariant 8 |
| `model_call_failed` | A call of the real model failed | `code` (`timeout`, `not_started`, `connection`, `http_<status>`, `unreadable`, `key_in_reply`), never the provider's text | A0007 |
| `budget_read` | Before the measurement, then before the batch is assigned | `known`, `imputed` (unknown costs at their maximum), `next`, in USD | A0013 invariant 8 |
| `text_measured`, `measurement_ended` | Real calls on visible texts, just before the hidden run | `text` (its number), `reserved`, `input_tokens`; `cost` | A0013 invariant 8 |
| `class_graded`, `class_outcome`, `rates_computed`, `loop_described`, `result_read` | A batch of synthetic M0 files is scored. By class only: no line says whether one attempt is right | `kind`, counts, rates in percent, `cost_known`, `cost_unknown`; `outcome`; `made_right`, `made_wrong`; `reading` | A0013 invariant 8 |
| `answer_corrected` | A human correction is recorded | `attempt` | A0002 |
| `m0_refused` | A command of M0 is refused, or stops | `code`, or the type of a file error | A0007 |
| `sleep_prevented` | M1b: a launch keeps the computer awake, or cannot | `active` | A0013 invariant 8 |
| `costs_computed` | M1b: a trial or a run is scored | `method`, `attempts`, `billed`, `counted` (unknown bills at the full allowance), `unknown_bills` | A0013 invariant 8 |
| `trial_counted`, `trial_others_counted`, `trial_read` | M1b: the trial of the difficulty. The effects found by one call and by the agent are not given | counts by outcome, for the independent calls only; `attempts`, `technical`, `no_evidence`; `reading` | A0013 invariant 8 |
| `run_projected` | M1b: before the run is assigned | `cost`, `limit`, in USD | A0013 invariant 8 |
| `attempts_described`, `outcomes_counted`, `false_promotions_counted`, `script_counted`, `methods_compared`, `run_read` | M1b: the run on invented worlds, by method and kind of world. No line names a world or a hypothesis | counts; `billed`, `counted`; `upper_limit_percent`; `worlds`, `points`, `low`, `high`, `gain`, `added_cost`; `reading` | A0013 invariant 8 |
| `m1b_refused` | A command of M1b is refused, or stops (`stop_requested` included) | `code`, or the type of a file error | A0007 |
| `requests_raced` | Dry run: two processes asked at once for the last trial | `requests`, `debits` | A0002 invariant 6 |
| `reader_stopped` | Dry run: the reader was killed while it read | `openings`, `reads` | A0002 invariant 7 |
| `second_chance_refused` | Dry run: a second opening, then a confirmation, were refused | `code` | A0002 invariant 7 |
| `campaign_recovered` | Dry run: an unfinished campaign was found; what was open is recorded as failed | `trials`, `confirmations` | A0007 invariant 4 |
| `campaign_read` | Report of the dry run: what was read | `campaign`, `charter`, `judge`, `measure` (an id, three hashes) | A0002 invariant 5 |
| `requests_counted`, `trials_counted`, `confirmation_counted` | Report: the lines of the two files, counted | `requests`, `refused`, `reserved`, `exhausted`; `judged`, `failed`, `replayed`; `authorized`, `openings`, `reads`, `confirmed`, `failed`, `planned` | A0002 invariants 6 to 8 |
| `requests_compared`, `verdicts_compared` | Report: the record against the cases that had to run | `expected`, `equal` | A0004 invariant 6 |
| `campaign_closed` | Report: the hash to anchor | `sha256` | A0002 invariant 4 |
| `dry_run_ended`, `dry_run_refused` | The end of the command, or of one of its processes | `result` (`pass`, `fail`); `code`, or the type of an error | A0007 |
| `governance_probe` | `make obs-check`, emitted by the owner's tooling, never by the laboratory | `probe_id`, `result` | A0013 |

## Never in a log field

Never in any field or log line (A0008 invariant 2):

- a price, a return, a position, a metric or a verdict of a candidate;
- a row of market data;
- registry content or an access-log entry;
- a key or a token.

Also never: exception messages or tracebacks (A0008 invariant 3). Identifiers, counts, durations, versions, hashes and codes are allowed.

## Runs of the judge

They export no telemetry (A0013 invariant 7). The judge, its registry and the reader write no log line either: their errors carry a code. Only the command of the dry run writes some, in the terminal.

### How to read the trace of the dry run

The report is written by another process, from the two files of the campaign. `result=pass` needs every count below.

| Question | Answer in the trace |
|---|---|
| Which campaign, which rules, which judge? | `campaign_read`. The charter hash is in `anchors/anchors.txt`; the hash of the judge is `cvntradeag.JUDGE`, that of the measure is the SHA-256 of `src/cvntradeag/dry_run.py`, which pins the reference cases; both at the commit that ran |
| Was a refusal free? | `refused=1`, and `reserved=3`: each reservation is one debit, a refusal is none |
| One debit for two requests at once? | `requests=2 debits=1` in `requests_raced`; `exhausted=1` in the report. That they overlapped is shown by the code and by `tests/test_reader.py`, not by a count; which one won is not shown |
| What did the interrupted read leave? | `openings=1 reads=0`: the sealed data was opened and never wholly read |
| Was there a second chance? | The two `second_chance_refused`, in the trace of the run itself. Later reports only have `planned=1`: the code that the registry receives after these checks |
| Was something promoted? | `confirmed=0 failed=1`: the confirmation failed for good |
| Did the cases that had to run give the expected verdicts? | `requests_compared` and `verdicts_compared`, all equal. The cases are public and invented; the trace names none |
| Was it replayed? | `replayed=3`: the three judged trials were measured and judged again |

This trace is for the dummy campaign only. On a real one, such a comparison would tell a verdict.

## Dashboards

JSON under `observability/dashboards/`, with no address (A0013 invariant 5). None yet. `observability/dev/` is reserved for a local development chain, if a Story needs one.
