# Plan — `CVN-N018-EF-S01` — A refutable hypothesis from a brief

**Story**: `CVN-N018-EF-S01` (Epic F — Research agents, Story F1) · **wp**: `wp#309` · **Issue**: #11 · **Date**: 2026-12-30 · **Revision**: 2

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Examples use `example.invalid`. Every departure is marked **[DEPARTURE Dn]** and listed in §10.
>
> **History.** Revision 1: first version, without a recorded review. Revision 2 (same day): records the owner's decisions (§9, §10) and the model of the blind reader (§3.6); the approach is unchanged.
>
> **Size.** About 5,600 estimated tokens for a budget of 5,000: the Story brings the first real model calls, a key and a budget, and records the freeze of the hidden batch.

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
- [ ] O3. The fixed input overhead per call is measured, and the bound "one token is at least one byte" is checked on the chosen model, before any real call counts (§3.5).
- [ ] O4. The client respects `ModelRequest.timeout`, raises `ModelError` only, and reports no usage as `None`, never as zero (§3.4).
- [ ] O5. If the client is a library, an ADR change in the same PR (§5: it is not).
- [ ] O6. Synthetic files only: no market data, no registry, no economic trial.
- [ ] O7. First hidden batch, answers and grid prepared independently and frozen before this Story starts; their SHA-256 recorded here; visible examples only (§3.6).
- [ ] O8. Every attempt recorded before launch and kept, failures included; no telemetry export (A0013 invariant 8).
- [ ] O9. From the review of `CVN-N018-EA-S02`: the size of the whole request and the time left are checked with the real client (§3.4, §3.5).

## 2. Verified facts

**Confirmed (checked on 2026-12-30):**
1. [Prices](https://platform.claude.com/docs/en/about-claude/pricing) of `claude-opus-5-6`: 4 USD per million input tokens, 20 USD per million output tokens, without a long-context surcharge.
2. [Effort](https://platform.claude.com/docs/en/build-with-claude/effort): `output_config.effort` has five levels; `medium` is the default and the recommended start for this model. Its thinking cannot be turned off and counts towards `max_tokens`.
3. [Messages API](https://platform.claude.com/docs/en/api/messages/create): `usage.output_tokens` is the billed total, thinking included. The input total is the sum of `input_tokens`, `cache_creation_input_tokens` and `cache_read_input_tokens`. Tools, the provider's included, are declared in the request's `tools` field.
4. [Data residency](https://platform.claude.com/docs/en/manage-claude/data-residency): `inference_geo` is `global` or `us`; `us` costs 1.1 times more, and a workspace can make it the default when the request omits the field.
5. [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) is free but is an estimate, and may include tokens that are not billed. The overhead is therefore measured on real calls.
6. [Errors](https://platform.claude.com/docs/en/api/errors#long-requests): requests without streaming are discouraged above 10 minutes.
7. With Python 3.14.11 and `http.client` only, a POST to the Messages endpoint with an invalid key returns a JSON error with status 401 in 0.13 s. No library is needed.

**Assumed (not re-verified):**
- The response names the model exactly as the request does. The bench refuses any other name, so the first call of §3.5 settles it.
- The typical cost per attempt in §3.7, an estimate from text lengths.

**Could not verify:**
- Overhead and byte bound: they need a key. **Owner Story**: this one, step 3 of §3.1. **Stop rule**: if one text of §3.5 breaks the bound, no attempt is launched and a revised plan goes back to the committee.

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
- **Stop**: two successive valid answers that agree on the graded parts, or four calls, or a refusal of the bench. The result is the last valid answer; without one, the last text, which scores 0 as invalid.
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
| Time | The whole call, reading included, is bounded by `ModelRequest.timeout`: the time left is set again before each read |
| Failure | Connection error, timeout, status other than 200, unreadable answer or a content block that is neither text nor thinking: `ModelError`, without the provider's text |
| Retry | None: a hidden second call would escape the ceilings and the record |
| Usage | A missing count, or any cached token, gives `None`: the price of the batch would not apply |
| Truncated or refused answer | Returned with its usage. The text is then usually invalid: the agent may repair it, and its cost stays known |

A schema imposed by the provider would guarantee the form. It is not used: it adds input that the prompt's length does not bound, and the validity of the answer is part of what M0 measures.

### 3.5 Measurement before any real call counts

`make m0 ARGS="measure …"` sends 12 short texts chosen to be hard on the bound: one character, digits, punctuation, spaces, JSON, accents, non-Latin scripts, emoji, random characters, and the longest prompt that the agent can build on a visible example. For each it stores the bytes sent, the input tokens billed and the model named.

- **Bound**: billed input ≤ bytes of the prompt + overhead, for every text. The overhead is the billed input of the one-character text, plus a margin of 10 tokens.
- The overhead covers what the request adds around the prompt, so the whole request is bounded, not only the prompt (O9).
- The value is committed as a constant with its date. `run` refuses to start without it (`overhead_not_measured`).

These calls are not attempts. Their output is limited to 16 tokens each; their total cost is below 0.10 USD.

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

**[DEPARTURE D2]** The validated instructions asked for a separate device or a closed encrypted volume. The owner chose a simpler rule: the batch lies in a folder that the settings of this repository deny to the developing assistant. This is a rule of access, not a technical barrier. The preparer's tool also ran on the same machine and may keep a local history; the assistant does not open it. If a leak is suspected, the batch is replaced.

**Visible examples**: eight briefs written for this Story from the public conventions: three sound, three correctable, two unusable. They cover the three grounds of defect. They live in `tests/examples/` with their answers, outside the agent's folder, so no container receives an answer.

### 3.7 Runs, score and budget

`make m0 ARGS="run …"` runs the agent on a folder of cases through the bench of `CVN-N018-EA-S02`. The score applies sections A5 and A6 of the conventions in `answers.py`, on the host. The agent has its own form check and the host does not trust it: a test compares both on the same table of valid and invalid answers.

| Ceiling per attempt | Value |
|---|---|
| Model, effort | `claude-opus-5-6`, `medium` |
| Calls | 4 |
| Output tokens | 32,000 in total, 8,000 per call, thinking included |
| Input tokens | 40,000 |
| Time | 600 s |
| Cost that follows | 0.80 USD at most; about 0.25 USD expected |

- **Before a batch**, `run` computes its worst case, attempts × 0.80 USD, and refuses to start above the amount given on the command line (`budget_exceeded`).
- **For the Story: 40 USD.** This pays the measurement, about three development runs (8 examples × 1 repetition, 6.40 USD at worst each) and one final run (8 × 3 repetitions, 19.20 USD at worst). A dedicated workspace with a spend limit at the provider is the second barrier.
- Every run stays in its own private folder. The PR reports all of them, the final one apart, as aggregates.

**Success is measured, not required.** The success rate on visible examples only shows that the agent works: it was tuned on them. The Story requires that at least 22 of the 24 final attempts end with a valid answer. Below that, work stops and the results go to the owner.

### 3.8 Brief, first output and human corrections

All files are in the private folder of the batch, created exclusively and flushed to disk, as in `CVN-N018-EA-S02`.

| Element | Where |
|---|---|
| Brief | Its text is added to `batch.json`, next to its SHA-256, before any launch |
| First output | The `.end.json` file of the attempt, never rewritten |
| Correction *n* | `<attempt>.correction-<n>.json`: the complete corrected answer, the reason, the date, and the SHA-256 of the version it corrects |

`make m0 ARGS="correct …"` writes the next correction from a file that the operator prepared. It refuses an invalid answer, an empty reason and an attempt without a valid first output. The chain of hashes shows any later change of an earlier version. The score reads the first output only, so a human correction never improves a measured result. `policy.toml` gains the pattern of these files, so that they cannot be committed.

### 3.9 File list

| File | Content |
|---|---|
| `src/cvntradeag/agent/main.py`, `instructions.md`, `conventions.md` | §3.2, §3.3 |
| `src/cvntradeag/answers.py` | Check and score of an answer |
| `src/cvntradeag/client.py` | §3.4 |
| `src/cvntradeag/m0.py` | Commands `measure`, `run`, `correct`; model, ceilings and prices as constants |
| `src/cvntradeag/bench.py`, `attempts.py` | Brief text in `batch.json`; corrections |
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
| R3 | A rate limit or an outage ends an attempt with an unknown cost, and A0013 invariant 8 then forbids a positive conclusion | Sequential calls. No retry in this Story. The rate of such failures is reported, so that `CVN-N018-EF-S02` can plan for it |
| R4 | The key leaks | Rules of §3.4, sentinel test, spend limit, a dedicated key that can be revoked |
| R5 | The provider keeps the prompts, up to 30 days for this model | Synthetic content only |
| R6 | The model changes behind its name | The returned name is checked; dates are recorded; a comparison runs its methods in the same batch |
| R7 | A call outlives its attempt | The call has its own deadline (§3.4); the bench records the attempt as `timeout` |

**Rollback.** Revert the squash commit and revoke the key: nothing is deployed.

## 7. Test plan

No test calls a model, reads market data or needs a real key.

1. **Answers**: each rule of A5 has one invalid answer; each row of the A6 table has one success and one failure; bounds of the tolerance of 0.05, included and just above; "always abstain" scores 0 on every sound and correctable example, "always propose" without an issue scores 0 on every defective one. The key of every visible example scores 1.
2. **Agent**, with scripted replies: agreement stops it at two calls; a disagreement leads to a third; an invalid draft is repaired; four calls at most; a refusal of the bench returns the last valid answer; an added admission key is invalid. One end-to-end run in the real container with a stub model.
3. **Agent's folder**: `conventions.md` has the hash of §3.6; the folder holds no example and no answer.
4. **Client**, against a local stub server: nominal answer; each failure of §3.4 gives `ModelError`; a slow body stops at the deadline; missing or cached usage gives `None`; the request holds exactly the fields of §3.4, and no `tools`.
5. **Key**: a sentinel key appears in no log, record, container command or error, on success and on each failure; a key file in a git tree or readable by others is refused.
6. **Commands**: `run` refuses without a measured overhead and above the budget, before any container starts; `measure` fails when one text breaks the bound.
7. **Preservation**: brief, first output and two corrections are read back and linked; a second write, an empty reason and an invalid correction are refused; the score is the same before and after a correction; a changed version is detected.
8. **Hygiene**: a committed correction file is refused.
9. **One-shot proofs, in the PR**: the measurement; the final run in aggregates; the total cost, compared with the provider's console by the owner.

## 8. Success criteria

- O1 to O9 each have a named test or proof in the PR.
- The bound holds on the 12 texts and the overhead is committed.
- At least 22 of the 24 final attempts end with a valid answer, and the total cost stays within the budget.
- `guardrails`, `repo-hygiene` and `qa` pass; `src/` has no runtime dependency.

**Sensitive paths**: yes. The PR needs a committee `pr_review` and the `committee_review` evidence block (G5).

## 9. Questions for the owner

| # | Question | Decision of the owner, 2026-12-30 |
|---|---|---|
| Q1 | Which model for methods B and C? | `claude-opus-5-6` accepted; it neither wrote nor solved the hidden cases. Effort `medium` is this plan's choice |
| Q2 | Accept a ceiling of 40 USD for this Story? | Accepted. The key is needed at step 3 only; the dedicated workspace and its spend limit are set before that step |
| Q3 | Accept D1 for this Story, and D2? | Both accepted |

## 10. Departures

| # | Departure | Where |
|---|---|---|
| D1 | For M0 only, the agent is a loop driven by the bench, not a skill of a coding agent. C against B measures what the loop adds; it shows neither the autonomy of a coding-agent session nor K5. Accepted by the owner on 2026-12-29 for M0, and on 2026-12-30 for this Story | §3.3 |
| D2 | The hidden batch is protected by a denied folder, not by a separate device or a closed encrypted volume. Accepted by the owner on 2026-12-30 | §3.6 |

## 11. Question for the committee

1. Do §3.6 and D2 give enough evidence that the batch was frozen beforehand and is unknown to the developer of the agent?
2. Does the loop of §3.3 leave C against B interpretable as the effect of verification alone?
3. Are the key, the destination and the cost under control (§3.4, §3.5, §3.7)?
4. Do the brief, the first output and the corrections stay distinguishable and out of the score (§3.8)?
5. May the plan be implemented?

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
