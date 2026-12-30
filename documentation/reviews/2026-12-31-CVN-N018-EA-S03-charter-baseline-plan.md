# Plan — `CVN-N018-EA-S03` — Charter and baseline frozen

**Story**: `CVN-N018-EA-S03` (Epic A — Initialisation and governance, Story A3) · **wp**: `wp#312` · **Issue**: #21 · **Date**: 2026-12-31 · **Revision**: 1

> Self-contained and public: nothing that may not be sent to an external model provider (A0012 invariant 4). Every figure of the dummy charter and of the reference table is invented.
>
> **History.** Revision 1: first version, with the owner's answer on the pilot (§3.4).

## 1. Goal and scope

**Context** (for a reader without the repository): cvntradeAg is a laboratory where agents propose trading hypotheses and a deterministic judge, written in code, decides. Milestone M0 is over; it measured an agent on synthetic briefs and did not show that it adds value. Milestone M1 builds the judge on dummy data. No judge exists yet.

**This Story** fixes two things before the judge is written: the **charter**, the file that holds the rules of a campaign, and the **reference table**, the verdicts that the judge must give on known cases. Written first, they cannot be fitted to the judge.

**In scope.**
- A strict reader of a charter, and one dummy charter for M1.
- A reference table of synthetic cases, with their expected verdicts.
- The CI check of the founding ADRs (A0002, A0003, A0004).
- The gap of the pilot of 2026-12-26, recorded (§3.4): it cannot be replayed.
- In the Need, the entry of `CVN-N018-EG-S08` (milestone M1b), asked for by the owner on 2026-12-31.

**Exit** (Epic A). CI checks the founding ADRs and the versioned charter; the pilot's twelve research verdicts replayed on authorised private fixtures, or the gap recorded and a distinct synthetic case used; the pilot's confirmation never reopened.

**Out of scope.**
- The admission filter (`CVN-N018-EC-S01`) and the computation of a verdict (`CVN-N018-EC-S02`): nothing here decides.
- The registry, the anchors and the refusal of an unanchored charter (`CVN-N018-ED-S01`). `anchors/anchors.txt` stays empty.
- The charter of a real campaign (M3).
- The scripted baseline of K5, which is a fixed, human-written list of hypotheses. It is another object, in spite of its name.

**Carried obligations**:
- [ ] `CLAUDE.md` and `COMMITTEE_CONTEXT.md` say that M0 is over, and that the script and the single call are not on `main`.

## 2. Verified facts

**Confirmed (read in the repository on 2026-12-31):**
1. The Need, section 2, lists what a charter fixes: claim, universe, benchmark, evaluation period, execution and cost rules, capacity, error limits, trial and compute budgets, confirmation slots, stopping rule. The operator also sets `E_min` and the caps on expected effects by family.
2. A0004 gives four acceptance cases, with `E_min` = 2 and `MDE` = 6. `PROMOTE` needs the bound to clear `E_min`; `KILL` needs it to exclude `E_min`. Both are compared with `E_min`, never with `MDE`.
3. The ADRs publish these aggregates of the pilot: twelve hypotheses, none promoted, eight inconclusive; two later candidates failed their confirmation.
4. The pilot's code, data and registry are not in this repository, and the assistant is denied the owner's private development folder.
5. The `adr_index` check compares the ADR files with the index. It passes if a founding ADR and its line are both deleted, and it does not compare the statuses.
6. All ADRs are `draft`. Only an owner decision activates one (A0001 invariant 2).
7. Python 3.14.11 reads TOML in its standard library (`tomllib`); the repository already uses it. No dependency is needed.

**Assumed (not re-verified):**
- That the four other research verdicts of the pilot were rejections. Nothing here depends on it.

**Could not verify:**
- Three of the four items that a replay of the pilot needs (§3.4). The owner looked for them and could not confirm them. **Stop rule**: no replay.

## 3. Approach

### 3.1 Order of work on the branch `feat/cvn-n018-ea-s03-charter-baseline`

1. This plan and the entry of `CVN-N018-EG-S08`; committee; stop until `PASSED`.
2. The reference table, committed **alone and first**.
3. The charter and its reader, with their tests.
4. The check of the founding ADRs.
5. The gap of the pilot in the Story, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`; then the PR.

### 3.2 File list

| File | Content |
|---|---|
| `src/cvntradeag/charter.py` | `load_charter(path)`: a frozen `Charter` and the SHA-256 of the file, or a typed `CharterError` with a code |
| `tests/controls/dry_run_charter.toml` | The dummy charter of M1 |
| `tests/controls/reference_verdicts.json` | The reference table of §3.5 |
| `tests/controls/test_reference.py` | Both files are the frozen ones; the table covers its rules |
| `tests/test_charter.py` | The reader: accepted and refused charters |
| `scripts/hygiene.py`, `scripts/tests/test_hygiene.py` | The founding ADRs (§3.6) |
| Need, Epics EF and EG, `CLAUDE_CODE_SESSIONS.md` | `CVN-N018-EG-S08` and its rule |
| `CLAUDE.md`, `COMMITTEE_CONTEXT.md` | State after M0 |

`tests/controls/` is already a `sensitive` path: a change of the charter or of the table needs a committee review, without a new rule in the policy.

### 3.3 The charter

A TOML file. Numbers with a decimal point are read as `Decimal`, so that a comparison at a limit is exact. All effects use one scale: annual net excess return over the benchmark, in percentage points.

```toml
schema = 1
id = "dry-run"
version = 1
claim = "Invented: the dry run of the laboratory, on dummy data"
stopping_rule = "Stop when a budget is exhausted or every candidate has a verdict"

[market]
universe = "dummy-universe-1"
benchmark = "dummy-basket"
cost_table = "dummy-costs-1"
capacity_usd = 10000

[periods]
research_start = 2020-01-01
research_end = 2026-04-30
confirmation_start = 2027-01-01
confirmation_end = 2027-12-31

[effects]
e_min = 2.0
absolute_return_required = false

[effects.caps]
dummy-family = 10.0

[errors]
false_promotion_max = 0.05
power_min = 0.80

[budgets]
trials = 3
confirmation_slots = 1
screening_seconds = 60
compute_seconds = 600
```

The reader refuses, with one code each:

| Code | Refused |
|---|---|
| `charter_unreadable` | A file that is absent, not UTF-8 or not TOML |
| `charter_schema` | A missing or unknown field, a wrong type (a boolean is not a number), an empty text, an infinite number or NaN, a schema other than 1 |
| `charter_effects` | `e_min` ≤ 0; no family; a cap ≤ `e_min` |
| `charter_errors` | `false_promotion_max` outside ]0, 0.05]; `power_min` outside [0.80, 1[ (A0004 invariant 3) |
| `charter_budgets` | A budget, a capacity or a version that is not a positive integer |
| `charter_periods` | A period that ends before it starts; confirmation that does not start after the end of research, or that starts before 2026-05-01 (Need, section 5) |

- An error names the field, never its value (A0007 invariant 1). Nothing is filled in by default.
- The hash covers the bytes of the file, comments included. It is the value that an anchor will carry later.
- The execution convention is not in the charter: it is a protocol constant (A0003 invariant 3).
- The `MDE` is not in the charter: the judge estimates it (A0004).
- The candidates, the partitions and the versions of the strategy and of the judge are frozen at registration (Need, section 3): they belong to `CVN-N018-ED-S01`.

This is the schema of M1. The charter of M3 may need more, for example the split of the error allocation between research and confirmation; it will then raise `schema`.

**Frozen** means that a test holds the SHA-256 of the file. A changed rule is a visible change of the file, of its `version` and of the hash, in a reviewed PR.

### 3.4 The pilot

A replay needs four items. The owner's answer of 2026-12-31:

| Item | State |
|---|---|
| 1. The pilot's judge, in the version that gave the twelve verdicts | Not found with certainty |
| 2. The exact research data, with checksums from that time | Not verified |
| 3. The twelve recorded verdicts | Found, in the original report of 2026-12-26 |
| 4. The right to keep and use these data | Not established |

An unknown item counts as missing. **The pilot is therefore not replayed, and the gap is recorded** in the Story: items 1, 2 and 4.

- The pilot is not rebuilt, neither from fresh data nor from the archives of another experiment that the owner keeps: those have another judge and other data.
- Its confirmation is never reopened.
- The twelve verdicts stay in the owner's report. Only the aggregates already published by the ADRs appear here (§2, item 3).
- If the missing items are found later, a replay is a new decision, with its own plan.

**The reference of the new judge is the synthetic table of §3.5.** The pilot's verdicts could not have been its reference, even replayed: A0004 changed the rules after the pilot (admission, comparison with `E_min`, `KILL` instead of a rejection for lack of significance).

### 3.5 The reference table

Common values: `E_min` = 2, cap = 10, no absolute return required. An interval is the registered bound on the annual net excess return. A refused case has no interval, because a refusal reveals no performance.

| Case | Expected effect | `MDE` | Prerequisites | Interval | Verdict | What it proves |
|---|---|---|---|---|---|---|
| R01 | 4 | 6 | met | — | `INFEASIBLE` | A0004: expected effect below the `MDE` |
| R02 | 6 | 6 | met | +3 to +9 | `PROMOTE` | Equality admits |
| R03 | 8 | 2 | met | — | `INFEASIBLE` | An `MDE` at `E_min` shows a faulty procedure |
| R04 | 12 | 6 | met | — | `INFEASIBLE` | Expected effect above the family's cap |
| R05 | 8 | 6 | data rights missing | — | `INFEASIBLE` | One missing prerequisite is enough |
| R06 | 8 | 6 | met | −1 to +5 | `INCONCLUSIVE` | A0004 |
| R07 | 8 | 6 | met | −3 to +1 | `KILL` | A0004 |
| R08 | 8 | 6 | met | +3 to +9 | `PROMOTE` | A0004 |
| R09 | 8 | 6 | met | −3 to +2 | `INCONCLUSIVE` | A bound at `E_min` does not exclude it |
| R10 | 8 | 6 | met | +2 to +8 | `INCONCLUSIVE` | A bound at `E_min` does not clear it |
| R11 | 8 | 6 | met | +2.5 to +5 | `PROMOTE` | The bound is compared with `E_min`, not with the `MDE` or the expected effect |

- R01, R06, R07 and R08 are the four cases of A0004. The others fix the limits that it leaves to the reader. **R04, R09 and R10 are interpretations**, submitted in §11.
- The table is not a reconstruction of the pilot.
- `CVN-N018-EC-S01` and `CVN-N018-EC-S02` must reproduce it without changing it. A case found wrong goes back to the committee.
- **Left open**: the verdict when a charter requires a positive absolute return and only this condition fails. The Need speaks of excluding "a required effect", A0004 of excluding `E_min`. The dummy charter does not require it, and `CVN-N018-EC-S02` must settle the point before writing its rule. This is added to the carried obligations.

### 3.6 The founding ADRs

`adr_index` gains two rules: A0002, A0003 and A0004 are present, and the status word of every ADR (`draft` or `active`) is the same in its file and in the index. No text is frozen: a `draft` ADR may still be amended (A0001 invariant 2).

### 3.7 `CVN-N018-EG-S08` in the Need

A milestone M1b between M1 and M2, with one Story: one call, several independent calls and an agent with feedback, at the same total budget, on synthetic worlds whose true effects are known. The independent calls are there so that an agent cannot win by the number of its tries alone. No new agent Story starts before the owner's written decision that follows it; an inconclusive result keeps the single call. The Story gets its own plan; nothing of it is built here.

## 4. ADR check

- **New or changed ADRs**: none.
- **ADRs that apply**: A0002 (the assistant reads no data and no registry; the charter is hashed), A0003 (one execution convention; absolute return stated), A0004 (quantities, limits, closed verdict set), A0007 (strict schema, no default), A0009 (synthetic fixtures only; one aggregate on the pilot), A0001 (statuses).

## 5. Dependencies

None.

## 6. Risks and rollback

| # | Risk | Mitigation |
|---|---|---|
| R1 | The table carries an error, and the judge is built to reproduce it | Each case cites its rule; the committee judges the interpretations; four cases come from A0004 |
| R2 | A dummy charter is taken for a real one | Its id is `dry-run`, its names say "dummy", and no anchor is written: the judge will refuse an unanchored charter |
| R3 | The recorded gap is read as a proof about the pilot | The Story says that nothing was replayed: its verdicts are neither confirmed nor contradicted |
| R4 | The schema is too rich for M1 | Each field comes from section 2 of the Need or from A0004; the rest is left out |
| R5 | The pilot is rebuilt later from other data | Excluded by §3.4; a replay needs a new decision |

**Rollback.** Revert the PR: no other code reads these files yet.

## 7. Test plan

1. **Reader, positive**: the dummy charter is accepted; its values and its hash are the expected ones.
2. **Reader, negative**: one test per line of the table of §3.3, each at the limit and just beside it; the code and the field are named, and the value is absent from the message.
3. **Frozen files**: the hash of the charter and of the table; one changed byte fails.
4. **Table**: unique ids; a refused case has no interval and any other has one, in order; the four verdicts are present; the four cases of A0004 are there with its figures.
5. **Founding ADRs**: a founding ADR deleted with its index line fails; a different status fails; the repository passes.
6. **Broken rules**: each rule of the reader is broken in turn in a copy, and a test must fail. One-shot, recorded in the PR.

No test reads real market data or sealed data, calls the network or needs a real key. The tests do not run a verdict rule: none exists.

## 8. Success criteria

- The exit of §1 is met, by its second branch: the gap of the pilot is recorded and a distinct synthetic case is used.
- The reference table is in the history before any line of the judge.
- `make lint typecheck test`, the script tests and `pre-commit` pass.

**Sensitive paths**: yes — `src/cvntradeag/`, `tests/controls/`, `scripts/`, `CLAUDE.md`, `COMMITTEE_CONTEXT.md`. The PR needs a committee `pr_review` and its evidence block (G5).

## 9. Questions for the owner

| # | Question | Recommendation |
|---|---|---|
| Q1 | Do the four items of §3.4 still exist? | **Answered on 2026-12-31**: only the list of verdicts is found. The gap is recorded, the pilot is not rebuilt, its confirmation is not reopened |
| Q2 | Are the four cases of A0004 completed by the seven others of §3.5? | **Answered on 2026-12-31**: yes, the work goes on with the eleven cases |

## 10. Departures

None. M1b is an addition to the Need asked for by the owner, not a departure from it.

## 11. Question for the committee

1. Are the limits of the table right: a bound equal to `E_min` is `INCONCLUSIVE` (R09, R10), and an expected effect above the cap is `INFEASIBLE` (R04)?
2. Is the gap of the pilot well recorded, and is it right that its verdicts are not the reference of the new judge?
3. Does the schema of the charter hold what M1 needs, and nothing more?
4. Is the rule on agent Stories (§3.7) sound, in particular the comparison with several independent calls?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-30 · **Committee session**: `9c98ca7a` · **Meeting**: `meeting#304`

**Blockers**: none

**Owner decision**:

**Waiver**:
