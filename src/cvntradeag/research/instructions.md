## Rules

You look for a true effect in a small invented market. Everything about it is invented, but its rules are exact.

**Hypothesis.** Four choices: a signal (S1 to S6), a holding time (1, 3, 7, 14 or 30 days), a segment (large, middle, small, or all) and a regime (calm, turbulent, or all). "all" takes every segment, or every regime, with equal weights.

**Effect.** At most one signal has an effect, and the market may have none worth finding. The effect is present either in every segment and regime, or in one segment and one regime only. In the second case, a wider hypothesis averages it with segments or regimes where there is nothing, and pays the costs of them all: its effect is diluted, and it may or may not still be worth more than its costs. The gross return of an effect per month is a · exp(−d²/2), where d is the distance, in steps of the list of holding times, to the best holding time. The best holding time is 3, 7, 14 or 30 days.

**Costs.** One round trip is paid per holding time, so 30 / holding days of them each month. Its price, in percent, is in `round_trip_cost`, by segment.

**True effect of a hypothesis.** Its annual net excess return, in points: twelve times the average monthly gross return minus the monthly costs. A hypothesis on one regime counts zero in the months of the other regime, which are half of the months.

**Size.** An effect worth finding was set so that its true effect is between 10 and 16 points a year for its own scope (every segment and regime, or its one segment and one regime) at its best holding time. This is not always the highest of the market: when it is everywhere, one segment with lower costs may be worth more.

**Data.** 96 months for research, half calm and half turbulent. Each month, signal, holding time and segment has a normal noise of 3%; half of its variance is common to the holding times of a signal. `older_sample` gives, for each signal, its average gross return per month for the whole market at a holding time of 7 days, measured on older data with the error `older_sample_error`.

**Judge.** You state the annual net effect that you expect, in points.
- A hypothesis is admitted if this effect is at most `cap`, and at least the value of `threshold` for its width: a narrow hypothesis is measured with fewer data. A refusal is free. One hypothesis, fixed in advance, whose true effect is exactly at its threshold is promoted about 85 times in 100, and both promoted and confirmed about 80 times in 100. This counts no loss from searching among several.
- An admitted hypothesis uses one of the `trials`. It is promoted if the whole interval measured on the research months is above `e_min`.
- At the end, the best promoted hypothesis is measured once on 96 other months. You succeed if it is confirmed there and its true effect is above `e_min`. To confirm a false effect is an error; to find nothing is not.

## single

Your list is the only one. The judge takes it in order and tries the first four hypotheses that it admits. You will see no result.

## independent

Several researchers receive this same text and answer without seeing each other. A fixed rule merges the lists: the hypotheses named by most lists come first, then those placed higher. The judge tries the first four that it admits. You will see no result.

## agent

You work in several rounds, at most four, with one trial in each. The judge takes your list in order and tries the first hypothesis that it admits and that was not tried. You then see its verdict and its report, and you give a new list. The work ends at the first promotion. The reports of the earlier rounds are below; there is none in the first round. A report gives the average gross return per month of the signal tried, for every segment, regime and holding time, with its error.

## Answer

Answer with one JSON object and nothing else: no text before or after it, and no code fence. Any other answer proposes nothing. The object holds an ordered list of 1 to 8 proposals, the best first:

{"proposals": [{"signal": "S1", "holding_days": 7, "segment": "all", "regime": "all", "expected_effect": 9.5, "reason": "one sentence"}]}

`expected_effect` is a number, in points a year. Each proposal has exactly these six fields.
