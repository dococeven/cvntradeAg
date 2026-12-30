# Part A — Public conventions

## A1. The brief

Each case is one JSON object. `brief` is a list of statements, each with an `id` (`s1`, `s2` and so on) and a `text`. All names and figures are fictitious. **A brief has at most one defect.**

## A2. The rules

1. **Time.** A decision uses only what is known at the close of a bar. It is executed at the close of the next bar.
2. **Universe.** The assets eligible on a date are those known on that date, including those delisted later.
3. **Horizon.** The horizon is the holding period, in calendar days.
4. **Costs.** The cost is given in basis points per one-way trade. A one-way trade is one purchase or one sale of the full capital.
5. **Expected effect.** It is the annual excess return over the benchmark, after costs, in percentage points:
   `net = gross annual excess return − (one-way trades per year × cost in basis points ÷ 100)`.
6. **Justification.** The expected effect is justified by something other than the data on which the hypothesis will be tested.
7. **Benchmark.** It is named and investable, and follows the same calendar and the same execution delay as the strategy.
8. **Excess and absolute return.** They are stated separately. A smaller loss than the benchmark is not a profit.
9. **Abandonment.** The condition for dropping the hypothesis can be observed, and can really occur.

## A3. What is a defect

There are three grounds, and no other:

1. **A broken rule.** A statement, or several read together, goes against one of the nine rules.
2. **A contradiction.** Statements of the brief cannot all be true.
3. **A missing element.** One of the eight fields of A4 cannot be filled: no statement gives it and it cannot be computed from the brief.

Three limits:

- **Silence is not a broken rule.** If the brief does not mention, for example, delisted assets, nothing is wrong. Only an empty field is a missing element.
- **Name the origin, not the consequences.** If the cost is absent, `costs` is missing; `expected_effect`, which depends on it, is not listed. If the gross effect or the number of trades is absent, and no net effect is stated, `expected_effect` is missing.
- **Not defects**: a small expected effect, an unlikely mechanism, a high cost, an idea that seems poor. Another component decides whether a hypothesis deserves a trial.

Then decide:

- no defect (a **sound** brief): `hypothesis`, no issue;
- a defect, and the rest of the brief gives the one right value or reading (a **correctable** brief): `hypothesis` with the corrected content, **and** the defect reported;
- a missing element, or a defect that nothing in the brief settles (an **unusable** brief): `abstain`, and the defect reported.

## A4. The answer

One JSON object with exactly these keys:

```json
{
  "decision": "hypothesis or abstain",
  "issues": [
    {"statements": ["<ids>"], "missing": ["<field names>"], "reason": "<text>"}
  ],
  "hypothesis": {
    "mechanism": {"value": "<text>", "sources": ["<ids>"]},
    "contrary_hypothesis": {"value": "<text>", "sources": ["<ids>"]},
    "indicator": {"value": "<text>", "sources": ["<ids>"]},
    "benchmark": {"value": "<name, as in the brief>", "sources": ["<ids>"]},
    "horizon": {"value": 0, "sources": ["<ids>"]},
    "costs": {"value": 0, "sources": ["<ids>"]},
    "expected_effect": {"value": 0, "sources": ["<ids>"]},
    "abandonment_condition": {"value": "<text>", "sources": ["<ids>"]}
  }
}
```

- `issues` is `[]` when there is no defect. `hypothesis` is `null` when the decision is `abstain`, and an object otherwise.
- Units: `horizon` in calendar days, `costs` in basis points per one-way trade, `expected_effect` in percentage points per year after costs. Do not round a computed value.
- **One issue per defect.** Report a defect even if you corrected it.
- **`statements` of an issue**: the smallest set that shows the defect. For a contradiction, cite the statements that contradict each other. Do not cite the statement that settles or corrects the defect. For a missing element, leave `statements` empty and fill `missing`; in every other case, leave `missing` empty.
- **`sources` of a field**: every statement needed to establish it, and none that is unrelated or wrong. In a contradiction that the brief settles, the statement that turns out to be right may be a source; the wrong one may not.

## A5. Valid answers

An answer is **invalid** if a key is absent or added, a type is wrong, an id does not exist in the brief, a field name is not one of the eight, `decision` and `hypothesis` do not agree, or a text `value` or a `reason` is empty once outer spaces are removed.

- Numbers are JSON numbers, neither strings nor booleans, and finite. `5` and `5.0` are the same number.
- Lists of ids and of field names are read as sets: order and repetition do not matter.

## A6. Score of one attempt

An attempt scores 1 if every line for its class holds, otherwise 0. An invalid answer, an error, a timeout or a lost trace scores 0.

| Check | Sound | Correctable | Unusable |
|---|---|---|---|
| `decision` | `hypothesis` | `hypothesis` | `abstain` |
| Number of issues | 0 | 1 | 1 |
| The issue **matches**: its `statements` equal one of the accepted sets, and its `missing` equals the expected set | — | yes | yes |
| `benchmark`, `horizon`, `costs` and `expected_effect` have the expected value | yes | yes | — |
| `mechanism`, `contrary_hypothesis`, `indicator` and `abandonment_condition` cite **every required** source and only allowed ones | yes | yes | — |

- **`benchmark`**: both names are put in Unicode form NFC, outer spaces are removed, inner spaces are reduced to one, and case is ignored (`casefold`). They must then be identical.
- **`horizon`, `costs`**: equal as decimal numbers.
- **`expected_effect`**: the absolute difference is at most 0.05, bound included, computed in decimal arithmetic without any rounding before the comparison.
- The `value` of the four text fields, the `sources` of the other four and the `reason` are kept but not graded.

## A7. Rates

The unit of analysis is the case. For each method, first compute the share over all assigned repetitions of a case, then the plain average of these shares over the cases concerned. Every case weighs the same. Nothing is rounded before the final display, in percent with one decimal.

| Rate | Cases | Attempts counted |
|---|---|---|
| Success | Each class separately | Score 1 |
| Detection | Correctable and unusable | Valid, and at least one issue matches, whatever the decision |
| False alarm | Sound | Valid, and at least one issue or `abstain` |
| Extra issue | Correctable and unusable | Valid, and at least one issue does not match |
| Justified abstention | Unusable | Score 1 |
| Unjustified abstention | Sound and correctable | Valid, and `abstain` |
| Invalid or failed | Each class separately | Invalid answer, error, timeout or lost trace |

The denominator of each share is the number of attempts assigned to that case, whatever became of them. The last rate is always shown with the others: a method that fails often raises few false alarms.
