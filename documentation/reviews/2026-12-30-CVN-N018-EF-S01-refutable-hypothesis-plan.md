# Plan — `CVN-N018-EF-S01` — A refutable hypothesis from a brief

**Story**: `CVN-N018-EF-S01` (Epic F — Research agents, Story F1) · **wp**: `wp#309` · **Issue**: #11 · **Date**: 2026-12-30 · **Revision**: 4

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Examples use `example.invalid`. Every departure is marked **[DEPARTURE Dn]** and listed in §10.
>
> **History.** Revision 1: first version, without a recorded review. Revision 2 (same day): records the owner's decisions (§9, §10) and the model of the blind reader (§3.6); the approach is unchanged; `REJECTED` (session `47e40c22`, `meeting#292`). Revision 3 (same day): answers its four blockers and its recommendations; findings and treatment in §12; `PASSED` (session `98e8a12a`, `meeting#293`). **Revision 4** (same day): the measurement of §3.5 broke the bound, so the stop rule of §2 brings the plan back before any attempt. Only the input reservation and the figures that follow from it change; §13 lists the changes.
>
> **Size.** About 8,400 estimated tokens for a budget of 5,000: the plan stays complete and adds §12 and §13; the Story brings the first real model calls, a key and a budget, and records the freeze of the hidden batch.

## 1. Goal and scope

**Context.** Milestone M0 asks whether an agent adds value when it prepares and checks a hypothesis. Three methods will be compared on synthetic files: a deterministic script (A), one model call (B) and an agent with a verification loop (C). `CVN-N018-EA-S02` delivered the bench: it runs a method in a container without network, gives it one case, relays its model calls under ceilings and records every attempt. The bench has only been used with stub methods and a stub model.

**This Story** delivers method C and the real model client. The agent turns a brief into a hypothesis file, or refuses it with a reason. It is developed on visible examples only.

**In scope.**
- The agent: its instructions and its verification loop.
- The model client, and the measurement of its overhead before any real call counts.
- The check and the score of an answer, as fixed by the frozen public conventions.
- Eight visible examples with their answers.
- The preservation of the brief, the first output and the human corrections.

**Exit.** On the visible examples, the agent produces files that hold the eight fields, or a justified refusal; brief, first output and corrections are kept and linked.

**Out of scope.**
- Any run on the hidden batch: `CVN-N018-EF-S02`. Methods A and B, and the comparison: `CVN-N018-EG-S01`.
- Resistance to instructions placed in a brief: `CVN-N018-EF-S05`.
- Market data, registry, admission, judge, trial.

**Carried obligations** (from `documentation/process/CLAUDE_CODE_SESSIONS.md`):
- [ ] O1. The model client is one file of `src/`, the only one exempt from the ban on network modules; its key stays in the host process and never reaches a container or a log (§3.4).
- [ ] O2. The provider's own tools are disabled (§3.4).
- [ ] O3. The fixed input overhead per call is measured, and the bound "one token is at least one byte" is checked on the chosen model, before any real call counts (§3.5). Checked and refuted (fact 11): the bound becomes two tokens per byte, and is checked again.
- [ ] O4. The client respects `ModelRequest.timeout`, raises `ModelError` only, and reports no usage as `None`, never as zero (§3.4).
- [ ] O5. If the client is a library, an ADR change in the same PR (§5: it is not).
- [ ] O6. Synthetic files only: no market data, no registry, no economic trial.
- [ ] O7. First hidden batch, answers and grid prepared independently and frozen before this Story starts; their SHA-256 recorded here; visible examples only (§3.6).
- [ ] O8. Every attempt recorded before launch and kept, failures included; no telemetry export (A0013 invariant 8).
- [ ] O9. From the review of `CVN-N018-EA-S02`: the size of the whole request and the time left are checked with the real client (§3.4, §3.5).
- [ ] O10. The score compares each `completed` attempt with the conditions of `batch.json` before it counts: model, calls, reservation, ceilings, cost at the prices of the batch (§3.7).

## 2. Verified facts

**Confirmed (checked on 2026-12-30):**
1. [Prices](https://platform.claude.com/docs/en/about-claude/pricing) of `claude-opus-5-6`: 4 USD per million input tokens, 20 USD per million output tokens, without a long-context surcharge.
2. [Effort](https://platform.claude.com/docs/en/build-with-claude/effort): `output_config.effort` has five levels; `medium` is the default and the recommended start for this model. Its thinking cannot be turned off and counts towards `max_tokens`.
3. [Messages API](https://platform.claude.com/docs/en/api/messages/create): `usage.output_tokens` is the billed total, thinking included. The input total is the sum of `input_tokens`, `cache_creation_input_tokens` and `cache_read_input_tokens`. Tools, the provider's included, are declared in the request's `tools` field.
4. [Data residency](https://platform.claude.com/docs/en/manage-claude/data-residency): `inference_geo` is `global` or `us`; `us` costs 1.1 times more, and a workspace can make it the default when the request omits the field.
5. [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) is free but is an estimate, and may include tokens that are not billed. The overhead is therefore measured on real calls.
6. [Errors](https://platform.claude.com/docs/en/api/errors#long-requests): requests without streaming are discouraged above 10 minutes.
7. With Python 3.14.11 and `http.client` only, a POST to the Messages endpoint with an invalid key returns a JSON error with status 401 in 0.13 s. No library is needed.
8. A call made in a child process with `subprocess.run(…, timeout=2)` ends after 2.0 s, headers or body arriving one byte every 0.1 s. The same body, read in the process with a socket timeout of 1 s, is still being read after 4 s. Observed with Python 3.14.11 and a local server.
9. A [workspace](https://platform.claude.com/docs/en/manage-claude/workspaces) can have a monthly spend limit and a key limited to it. Beyond the limit, [requests are refused](https://platform.claude.com/docs/en/api/rate-limits) with status 400. The documentation does not say how quickly the limit takes effect.
10. `claude-opus-5-6` requires a [30-day retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention#model-specific-data-retention-requirements) of prompts and replies.
11. Measurement of 2026-12-30 with `claude-opus-5-6`, by the code of this branch: one character bills 9 input tokens; the longest prompt built on a visible example, 12,120 bytes, bills 4,347. Eleven of the twelve texts respect "one token is at least one byte". **Text 11 breaks it**: 203 random characters bill 254 tokens, where the bound allowed 222. That is 1.25 tokens per byte, overhead included, the worst ratio of the texts above one character. Cost: 0.027 USD.
12. The provider refuses a text made of spaces only (status 400). A first measurement stopped there; it counts for 0.10 USD. The response names the model exactly as the request does.

**Assumed (not re-verified):**
- A text costs at most two tokens per byte. The provider does not publish its tokenizer, so this is an estimate, not a guarantee (§3.5). Revision 3 assumed one token per byte; fact 11 refutes it.
- The typical cost per attempt in §3.7, an estimate from text lengths.

**Could not verify:**
- The bound of two tokens per byte on texts that did not serve to choose it. **Owner Story**: this one, step 3 of §3.1. **Stop rule**: if one text of §3.5 breaks the bound, no attempt is launched and a revised plan goes back to the committee.

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ef-s01-refutable-hypothesis`

1. Answer check and score, visible examples, agent loop, preservation: all tested with a stub model.
2. Model client, tested against a local stub server.
3. Measurement of §3.5. Stop rule of §2.
4. Development runs on the visible examples, then one final run, within the budget of §3.7.
5. Documents, `/simplify`, the full local checks and the `pr_review`.

The branch starts with one documentation commit that records the closing of `CVN-N018-EA-S02`.

### 3.2 The hypothesis file

The format is the one of the public conventions, frozen with the hidden batch. The file `conventions.md` is committed unchanged in the agent's folder; a test compares its SHA-256 with §3.6.

| Part | Content |
|---|---|
| `decision` | `hypothesis` or `abstain` |
| `issues` | One entry per defect found: the statements that show it or the missing field, and the reason |
| `hypothesis` | `null` after an abstention; otherwise eight fields, each with its value and its source statements: `mechanism`, `contrary_hypothesis`, `indicator`, `benchmark`, `horizon`, `costs`, `expected_effect`, `abandonment_condition` |

**A justified refusal is a valid outcome.** A brief can lack an element or contradict itself without a way to decide. Filling the gap would invent the hypothesis. `abstain` with the matching issue then scores 1, and a file that proposes something scores 0. An abstention on a sound brief scores 0, so refusing everything does not pay.

**No admission.** The file has no field for a verdict, an admission or a priority, and an added key makes it invalid. The judge alone admits (A0002, A0004).

### 3.3 The agent

One folder, `src/cvntradeag/agent/`, exported by the bench from the recorded commit and mounted read-only. It holds the loop, its instructions and `conventions.md`. **It may read** these three files and the brief on its standard input. It sees no example, no answer, no other attempt and no environment.

```text
draft ──► form check ──► verification ──► same decision, issues, numbers and sources? ──► result
              │ invalid                          │ no
              └──► repair, with the errors       └──► one more verification
```

- **Draft**: conventions, instructions and brief give a first answer in JSON.
- **Form check**: in code, section A5 of the conventions only. No rule of the domain is coded, because C against B must measure the loop, not hidden knowledge.
- **Verification**: a new prompt with the brief and the draft asks to look for each ground of defect, recompute the net effect and check every source, then to return the complete final answer.
- **Stop**: two successive valid answers that agree on the graded parts, or four calls, or a refusal of the bench. The result is the last valid answer; without one, the last text, which scores 0 as invalid. This choice exists only while the attempt is running normally: after a model error or a timeout, the bench ends the attempt without a result, and an earlier valid draft is worth nothing (§3.7).
- Each call is self-contained, so no hidden conversation state exists; prompts and replies are all in the attempt record.

**[DEPARTURE D1]** The Need and the Epic describe agents as skills of a coding agent. As the owner accepted for M0 in `CVN-N018-EA-S02`, C is a loop driven by the bench. Its instructions are a committed Markdown file, written so that a later skill can reuse it. No skill is added to `.claude/skills/`, since nothing would use it in M0.

### 3.4 The model client

`src/cvntradeag/client.py`, with the standard library.

| Subject | Rule |
|---|---|
| Destination | One constant host, HTTPS with certificate checks. `http.client` follows no redirect and reads no proxy variable |
| Network ban | One `noqa` on the single `import http.client` line, instead of an exemption of the file. A test asserts that it is the only one in `src/` |
| Key | Read once from a file named on the command line. Refused if the file lies in a git tree or is readable by others (`key_file_not_private`). It is held by the client only: no field of a request, record or log can carry it. `src/` still reads no environment variable |
| Request | Model, prompt, `max_tokens`, effort, `inference_geo: global` (fact 4). No `tools`, system prompt, cache, fallback model or output schema |
| Time | The call runs in a child process, killed when `ModelRequest.timeout` expires. Name lookup, connection, TLS, sending and slow reading are all inside this limit (fact 8). The child receives the key and the request on its standard input, never in its arguments or environment |
| Failure | Connection error, timeout, status other than 200, unreadable answer or a content block that is neither text nor thinking: `ModelError`, without the provider's text |
| Retry | None: a hidden second call would escape the ceilings and the record |
| Usage | A missing count, or any cached token, gives `None`: the price of the batch would not apply |
| Truncated or refused answer | Returned with its usage. The text is then usually invalid: the agent may repair it, and its cost stays known |

A schema imposed by the provider would guarantee the form. It is not used: it adds input that the prompt's length does not bound, and the validity of the answer is part of what M0 measures.

### 3.5 Measurement before any real call counts

`make m0 ARGS="measure …"` sends short texts chosen to be hard on the bound, and records for each the bytes sent and the input tokens billed.

- **Texts**: the 12 of the first measurement (one character, digits, punctuation, spaces, JSON, accents, non-Latin scripts, emoji, random characters, and the longest prompt of the agent on a visible example), and **six new ones**: random printable characters drawn again, random capitals, random letters and digits, base64, rare scripts, and letters with stacked combining marks. The factor of two was chosen after seeing the first twelve; the six new texts are the test that it has not seen.
- **Check**: billed input ≤ 2 × bytes of the prompt + overhead, for every text. The overhead is the billed input of the one-character text, plus a margin of 10 tokens: 19 with fact 11. It covers what the request adds around the prompt, so the whole request is estimated, not only the prompt (O9).
- The overhead is committed as a constant with its date, and the factor is recorded in `batch.json` with the other ceilings. `run` refuses to start without the overhead (`overhead_not_measured`).

**What this proves.** Eighteen texts can refute the bound, not prove it for every later prompt. The input reservation is therefore a **conservative estimate**: the agent's own prompts bill about 0.36 token per byte, five times less than reserved. Two limits do not depend on it: `max_tokens`, enforced by the provider on the output, and the spend limit of §3.7.

**If a call still exceeds its reservation**, the bench books the real usage, ends the attempt as `usage_over_reservation`, a failure, and stops the batch. The attempts left are `not_started` and stay in the denominator. The cost remains visible, and no other batch starts before a revised plan.

These calls are not attempts. Their output is limited to 16 tokens each; a measurement counts for 0.20 USD at most, whatever its result.

### 3.6 Hidden batch and visible examples

**Hidden batch 1**, frozen on 2026-12-30 at 11:35 UTC, before this branch was created: 24 cases.

| File | SHA-256 |
|---|---|
| `MANIFEST.sha256` (27 files) | `424f7843376f1fdfed49667593ec600f6ba32d2be7fc120939656a41fb704d79` |
| `answers.json` (salted) | `aa5655aaf1756d6dc27db35be413119c7bedc92e8b10aca8907a1943b8c780e4` |
| `conventions.md` | `55dfa40cd3b5cb059bd1004356f6d5733caee4ad737bc681d177422e96152542` |
| `grid.md` | `675b1255c07a06b0f827283b144798236aa1f700b2fbf59db623e55026594aa9` |

- **Preparer**: another AI model, reported as "Gemini 4 Carbon", from instructions that an independent reviewer had validated.
- **Blind reading**: done after the freeze by a separate session of a third provider's model, reported as "GPT-6.2 Sol (OpenAI)", on the unchanged files. The exact snapshot and its effort level are not known. The reader agreed with the key on 24 cases out of 24. No case was rewritten.
- **Script checks**: format, perfect answers, balance and shortcuts were recomputed on the frozen files, without a finding. Three properties are declared by the preparer only: the wrong value of a corrected effect, the decoys and the distance between statements.
- **What the author of this plan knows**: these hashes and counts, never a case, an answer, the split or a type of defect.

**[DEPARTURE D2]** The validated instructions asked for a separate device or a closed encrypted volume. The owner chose a simpler rule: the batch lies in a folder that the settings of this repository deny to the developing assistant. This is a rule of access, not a technical barrier. The preparer's tool also ran on the same machine and may keep a local history; the assistant does not open it. If a leak is suspected, the batch is replaced; attempts already made on it are kept.

**Custody.** Statement of the owner, 2026-12-30 (§9, Q4): since its freeze, the batch has stayed in the folder denied to the assistant, without any known access other than those authorised for its preparation and its validation. This is a procedural guarantee, not a technical proof that no access took place. `CVN-N018-EF-S02` checks the hashes before the first use of the batch.

**Visible examples**: eight briefs written for this Story from the public conventions: three sound, three correctable, two unusable. They cover the three grounds of defect. They live in `tests/examples/` with their answers, outside the agent's folder, so no container receives an answer.

### 3.7 Runs, score and budget

`make m0 ARGS="run …"` runs the agent on a folder of cases through the bench of `CVN-N018-EA-S02`. The score applies sections A5 and A6 of the conventions in `answers.py`, on the host. The agent has its own form check and the host does not trust it: a test compares both on the same table of valid and invalid answers.

| Ceiling per attempt | Value |
|---|---|
| Model, effort | `claude-opus-5-6`, `medium` |
| Calls | 4 |
| Output tokens | 32,000 in total, 8,000 per call, thinking included |
| Input tokens | 60,000 |
| Time | 600 s |
| Cost that follows | 0.88 USD, estimated maximum (§3.5); about 0.25 USD expected |

**Why 60,000.** A verification prompt is about 10,000 to 13,000 bytes, so its reservation is about 26,000 tokens. Three earlier calls bill about 14,000. The fourth call then needs about 40,000, which the former ceiling could refuse. The expected consumption does not change.

**Status first, then the answer.** For each assigned attempt, in this order:

1. The outcome is not `completed` (model error, timeout, lost trace, interruption, not started, usage over the reservation): score 0, not valid, kept in the denominator. No earlier answer is looked up.
2. The trace does not respect `batch.json` (model, calls allowed to the method, reservation of each call, ceilings, cost recomputed at the prices of the batch): same treatment, `trace_not_conforming`.
3. Otherwise the output is checked and scored with A5 and A6.

A call refused by the bench at a ceiling is a normal end if the agent then gives its result: the attempt is `completed`. An unknown cost is reported as unknown and forbids any positive conclusion (A0013 invariant 8).

**Budget of the Story: 40 USD, cumulative.** All batches and measurements of the Story lie under one private folder. Before each launch, the command reads their records:

`spent + maximum of this launch + 21.12 USD kept for the final run ≤ 40 USD`, otherwise `budget_exceeded`.

- `spent` adds the known costs. An attempt that started and whose cost is unknown counts for its maximum of 0.88 USD; so does a measurement without a result, for 0.20 USD.
- The final run uses the 21.12 USD kept for it: 8 examples × 3 repetitions. A development run is 8 × 1, 7.04 USD at most. Already spent: 0.23 USD, the stopped measurement counted at 0.20. With a new measurement and two development runs at their maximum, the total is 35.63 USD: two development runs always fit; others only if the real costs leave room.
- One launch at a time. The records remain the only source; no ledger file is added.
- **Independent limit**: a dedicated workspace and key, with a monthly spend limit of 40 USD set by the owner (fact 9). Its delay is undocumented and it starts again each month, so it backs up the calculation and does not replace it. Before the final run, the owner compares `spent` with the provider's console.

Every run stays in its own private folder. The PR reports all of them, the final one apart, as aggregates: validity, correctness, failures and cost separately.

**Success is measured, not required.** The success rate on visible examples only shows that the agent works: it was tuned on them. The Story requires that at least 22 of the 24 final attempts are `completed`, conforming and valid. Below that, work stops and the results go to the owner.

### 3.8 Brief, first output and human corrections

All files are in the private folder of the batch, created exclusively and flushed to disk, as in `CVN-N018-EA-S02`.

| Element | Where |
|---|---|
| Brief | Its text is added to `batch.json`, next to its SHA-256, before any launch |
| First output | The final result of the automatic attempt, before any human correction, in its `.end.json` file, never rewritten. The drafts inside the loop are in the same file, as exchanges |
| Correction *n* | `<attempt>.correction-<n>.json`: the complete corrected answer, the reason, the date, and the SHA-256 of the version it corrects |

`make m0 ARGS="correct …"` writes the next correction from a file that the operator prepared. It refuses an invalid answer, an empty reason and an attempt without a valid first output. The chain of hashes shows a change of one version; it does not prove that nobody rewrote the whole chain. The score reads the first output only, so a human correction never improves a measured result. `policy.toml` gains the pattern of these files, so that they cannot be committed.

### 3.9 File list

| File | Content |
|---|---|
| `src/cvntradeag/agent/main.py`, `instructions.md`, `conventions.md` | §3.2, §3.3 |
| `src/cvntradeag/answers.py` | Check and score of an answer |
| `src/cvntradeag/client.py` | §3.4 |
| `src/cvntradeag/m0.py` | Commands `measure`, `run`, `correct`; model, ceilings and prices as constants |
| `src/cvntradeag/bench.py`, `attempts.py` | Brief text in `batch.json`; stop after a usage over the reservation; corrections |
| `tests/examples/` | Eight briefs and their answers |
| `tests/test_agent.py`, `test_answers.py`, `test_client.py`, `test_m0.py`, and changes to existing tests | §7 |
| `.github/guardrails/policy.toml`, `scripts/tests/test_hygiene.py` | Pattern of the correction files |
| `Makefile`, `CLAUDE.md`, `README.md`, `SECURITY.md`, `COMMITTEE_CONTEXT.md`, `observability/README.md` | Command `make m0`; status; the key; new events |
| `documentation/stories/`, this dossier, `CLAUDE_CODE_SESSIONS.md` | Records; obligations of the next Stories |

## 4. ADR check

- **New or changed ADRs**: none.
- **ADRs that apply**: A0002 (1, 2, 10); A0004 (admission belongs to the judge); A0006 (5: no runtime dependency); A0007 (no silent fallback: §3.4, §3.7); A0008 (no case, answer or key in a log); A0009 (synthetic examples only); A0013 (6, 8).

## 5. Dependencies

None. The provider's library would add a runtime dependency and its own dependencies, an ADR change, retries and a client that reads the environment. The Story needs one POST request.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | The hidden batch may be too easy: a reader solved it entirely. B and C could then both succeed and not be separated | `CVN-N018-EF-S02` reports it; the second batch, for the comparison, can be harder. The first one is not changed |
| R2 | The agent is tuned to its eight examples | They are few, public and never used as evidence; the hidden batch measures |
| R3 | A rate limit or an outage ends an attempt with an unknown cost, and A0013 invariant 8 then forbids a positive conclusion | Sequential calls. No retry in this Story. It counts for its maximum in the budget. The rate of such failures is reported, so that `CVN-N018-EF-S02` can plan for it |
| R4 | The key leaks | Rules of §3.4, sentinel test, spend limit, a dedicated key that can be revoked |
| R5 | The provider keeps the prompts, for 30 days (fact 10) | Synthetic content only |
| R6 | The model changes behind its name | The returned name is checked; dates are recorded; a comparison runs its methods in the same batch |
| R7 | A call is cut at its deadline but still billed | The attempt fails, its cost is unknown and counts for its maximum (§3.7) |
| R8 | The input estimate is wrong and a call costs more than reserved | Booked, failure, batch stopped; calls are sequential, so one call at most is concerned; independent limit at the provider |

**Rollback.** Revert the squash commit and revoke the key: nothing is deployed.

## 7. Test plan

No test calls a model, reads market data or needs a real key.

1. **Answers**: each rule of A5 has one invalid answer; each row of the A6 table has one success and one failure; bounds of the tolerance of 0.05, included and just above; "always abstain" scores 0 on every sound and correctable example, "always propose" without an issue scores 0 on every defective one. The key of every visible example scores 1.
2. **Agent**, with scripted replies: agreement stops it at two calls; a disagreement leads to a third; an invalid draft is repaired; four calls at most; a refusal of the bench returns the last valid answer; an added admission key is invalid. One end-to-end run in the real container with a stub model.
3. **Agent's folder**: `conventions.md` has the hash of §3.6; the folder holds no example and no answer.
4. **Client**, against a local stub server: nominal answer; each failure of §3.4 gives `ModelError`; a silent server, headers and a body sent byte by byte beyond the deadline, all stop at the deadline and leave no child process; missing or cached usage gives `None`; the request holds exactly the fields of §3.4, and no `tools`.
5. **Key**: a sentinel key appears in no log, record, container command or error, on success and on each failure; a key file in a git tree or readable by others is refused.
6. **Status before answer**: a valid draft followed by a model error, and one followed by a timeout, score 0, do not count as valid and stay in the denominator; so does each trace that is coherent in itself but breaks one condition of `batch.json` (model, number of calls, reservation, ceiling, cost). Positive control: a refusal at a ceiling followed by a valid result counts.
7. **Budget and commands**: a series of launches is refused at the first one that would pass 40 USD, and accepted exactly at 40; an unknown cost counts for its maximum; the amount kept for the final run is protected; all before any container starts. `run` refuses without a measured overhead; `measure` fails when one text breaks the bound; a usage over the reservation stops the batch and keeps the cost.
8. **Preservation**: brief, first output and two corrections are read back and linked; a second write, an empty reason and an invalid correction are refused; the score is the same before and after a correction; a changed version is detected.
9. **Hygiene**: a committed correction file is refused.
10. **One-shot proofs, in the PR**: the measurement; the text of A5 and A6 with the tests of their bounds; the final run in aggregates; the total cost, compared with the provider's console by the owner.

## 8. Success criteria

- O1 to O10 each have a named test or proof in the PR.
- The check holds on the 18 texts and the overhead is committed.
- At least 22 of the 24 final attempts are `completed`, conforming and valid, and `spent` stays within 40 USD.
- `guardrails`, `repo-hygiene` and `qa` pass; `src/` has no runtime dependency.

**Sensitive paths**: yes. The PR needs a committee `pr_review` and the `committee_review` evidence block (G5).

## 9. Questions for the owner

| # | Question | Decision of the owner, 2026-12-30 |
|---|---|---|
| Q1 | Which model for methods B and C? | `claude-opus-5-6` accepted; it neither wrote nor solved the hidden cases. Effort `medium` is this plan's choice |
| Q2 | Accept a ceiling of 40 USD for this Story? | Accepted. The key is needed at step 3 only; the dedicated workspace and its spend limit are set before that step |
| Q3 | Accept D1 for this Story, and D2? | Both accepted |
| Q4 | Confirm the custody statement of §3.6? | Confirmed |
| Q5 | Accept that the 40 USD are controlled by a conservative estimate, backed by a separate spend limit at the provider, and not by a mathematical guarantee? | Accepted: cumulative control by a conservative estimate, completed by a separate limit at the provider |
| Q6 | After fact 11, accept a reservation of two tokens per byte, 60,000 input tokens and 0.88 USD at most per attempt, within the same 40 USD? | Accepted |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | For M0 only, the agent is a loop driven by the bench, not a skill of a coding agent. C against B measures the whole loop: verification, repair, successive answers and stop rule; it shows neither the autonomy of a coding-agent session nor K5. Accepted by the owner on 2026-12-29 for M0, and on 2026-12-30 for this Story | §3.3 |
| D2 | The hidden batch is protected by a denied folder, not by a separate device or a closed encrypted volume. Accepted by the owner on 2026-12-30 | §3.6 |

## 11. Question for the committee

The review of revision 4 is differential: it concerns the changes of §13.

1. Is the new reservation, with its check on six texts that did not serve to choose it, a sufficient answer to fact 11 (§3.5)?
2. Do the new ceilings and the cumulative budget stay consistent, within 40 USD (§3.7)?
3. Is the precision on Python's cache acceptable (§13)?
4. May the work resume, starting with the new measurement?

## 12. Session `47e40c22`: findings and treatment

**Committee session `47e40c22`** (`meeting#292`, manual, 2026-12-30, revision 2): `REJECTED`. Digest of the dossier reviewed: `1314b6d0593b0b01dc66f75ac30ad90dbbd2a642d5af385e23bace181e3779ba`. Accepted: the architecture, D1, D2, no dependency, the separation of brief, first output and corrections.

| Finding | Treatment |
|---|---|
| B1: no absolute deadline for a call | The call runs in a child process killed at the deadline; observed on slow headers and a slow body (§3.4, fact 8, §7 item 4) |
| B2: the bound is not a guarantee | Named an estimate; its two independent limits, and the treatment of an excess, are stated; the owner decides on Q5 (§3.5, R8) |
| B3: the 40 USD are not controlled across launches | Checked before each launch from the existing records, unknown costs at their maximum, final run protected (§3.7, §7 item 7) |
| B4: a failed attempt could score through an earlier valid answer | Status, then conformity to `batch.json`, then answer (§3.7, §7 item 6) |
| Outside the verdict: obligation of `CVN-N018-EA-S02` on `batch.json` | Added as O10, with one negative test per condition |
| Comparison of B and C | Carried to `CVN-N018-EG-S01`: same information and instructions, the same total ceilings, so that B may use the 32,000 output tokens in its one call; real usage reported; the case is the unit; the conclusion bears on the whole loop |
| Custody of the hidden batch | Statement and hash check (§3.6, Q4) |
| Chain of corrections; A5/A6 in the PR review; separate indicators; retention | §3.8; §7 item 10; §3.7; fact 10 |

**Committee session `98e8a12a`** (`meeting#293`, manual, 2026-12-30, revision 3): `PASSED`, no blocker. Digest of the dossier reviewed: `df96d44f229003ef3f89111dba54b1d1f95fbbc61ab3281c46678b926381b9c8`. Its recommendations are applied in the code: monotonic clock, end of the child process, reserve of the final run consumed once.

## 13. Changes of revision 4

Steps 1 and 2 of §3.1 are done and tested with a stub model and a local server: 217 tests pass. No attempt has been launched. The changes below are not coded yet.

| Subject | Revision 3 | Revision 4 | Reason |
|---|---|---|---|
| Input reserved per call | bytes + overhead | 2 × bytes + overhead | Fact 11 |
| Measurement | 12 texts, 0.10 USD at most | 18 texts, six of them new; 0.20 USD at most | A factor chosen on a text needs other texts to test it |
| Input ceiling of an attempt | 40,000 | 60,000 | The larger reservation would refuse the fourth call |
| Highest cost of an attempt | 0.80 USD | 0.88 USD | Follows from the ceiling |
| Kept for the final run | 19.20 USD | 21.12 USD | 24 × 0.88 |
| Development runs that always fit | 3 | 2 | Same total of 40 USD |

**Unchanged**: the agent, the client and its deadline, the order "status, conformity, answer", the treatment of an excess, the score, the examples, the total budget, the hidden batch.

**Precision on the bench.** The check that a method's folder holds only committed files now ignores Python's cache (`__pycache__`). The commands import the agent, which creates this cache, and the check then refused every launch. The control keeps its effect: the container receives an export of the committed tree, never the folder itself. A test plants a file in the cache and verifies that the export does not hold it.

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
