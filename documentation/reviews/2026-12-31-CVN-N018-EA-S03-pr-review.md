# PR review — `CVN-N018-EA-S03` — PR #22 — Charter and reference verdicts frozen before the judge

**Story**: `CVN-N018-EA-S03` · **PR**: #22 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-EA-S03-charter-baseline-plan.md` · **Date**: 2026-12-31 · **Revision**: 2 (differential) · **Size**: 212 lines, ~3,300 tokens
**Reviewed base**: `92119997751046bbf8b1b34bb96713aa334bd7be` · **Reviewed content**: commit `eec22270f4cb46bd0ba12cdc704a98ea7b301dc5`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change.

**Previous review**: revision 1, session `03608e27`, `meeting#305`, `REJECTED` with two blockers. Its dossier digest was `d5602c1b112a0c6a93018bee680b2344cf4e0d798bb392ca3efaa6c363a0843c` and its reviewed head `237bb2dffbe27077e07e3574dde2f1324ab29f9e`.

| Finding | Treatment |
|---|---|
| **B1** Contradictory statuses can pass | Closed. A file declares one status, and one row of the index gives the same: all the rows and all the declarations are kept and compared (E1). Two rows or two declarations are refused in both orders, even if they agree |
| **B2** A reference to a missing file can disappear | Closed. Existence is checked again on every link of the page, whatever its row looks like. A line with a bar and an ADR number that is not a whole row is refused by its line number, never skipped (E1) |
| Recommendation: quote the Need and the Story on M0 and the pilot | Done, §3 |
| Recommendation: separate the first objective of M0 from its outcome in the roadmap | Done, §3 |

B2 was a regression of this PR: before it, the check read every link of the page. A simplification made before revision 1 had narrowed it to whole rows. Revision 1 presented the narrower check as a small exception for links outside the table, which was wrong. That exception is withdrawn: such links are checked again.

## 1. What changed since revision 1

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/process/COMMITTEE_CONTEXT.md` | +1/−1 | low | §3 |
| `documentation/stories/CVN-N018-EA-S03.md` | +1/−0 | low | Record of revision 1 |
| `scripts/hygiene.py` | +17/−7 | control | E1 |
| `scripts/tests/test_hygiene.py` | +62/−2 | control | E2; the status test expects the new message and one more status; no assertion removed |

**Maintenance delta** since revision 1: `production +17/−7 | tests +62/−2 | docs +2/−1 | files +0/−0 | dependencies +0/−0`. The whole PR, this dossier excluded: 15 files changed, 801 insertions(+), 24 deletions(-).

**Unchanged since revision 1**: `charter.py`, its tests, the dummy charter, the eleven verdicts and their hashes. The accepted findings on them are inherited.

## 2. Tests and evidence

**The cases of the review, replayed on both versions of the check.** Synthetic index and files, three founding ADRs, rows in the format of the repository (`| [A0002](A0002-x.md) | title | status |`):

| Case | Revision 1 | Revision 2 |
|---|---|---|
| one matching row | accepted | accepted |
| one mismatched row | refused | refused |
| rows active, draft | accepted | refused |
| rows draft, active | refused | refused |
| file draft, active | accepted | refused |
| file active, draft | refused | refused |
| absent, whole row | refused | refused |
| absent, no last bar | accepted | refused |
| absent, no status cell | accepted | refused |
| absent, title only | accepted | refused |
| founder deleted with its row | refused | refused |

- **Committed tests** (E2): each case above, and also an unknown status in a row, a row without its first bar, a number that is not that of its file, an unreadable row for an ADR that exists, a link outside the table, and the same duplicate in the file and in the index.
- **Broken rules**: 18 changes that weaken the check were made one at a time in a copy; the tests detect all 18, and the unbroken copy passes. The last test of the list above comes from there: one change survived without it.
- **The repository itself passes**: its twelve ADRs have one row and one status each.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass (run 52868475485). `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: on the head of revision 1, one comment, the same defect as B1; on the reviewed content, no actionable comment.
- **Whole suite, locally**: 381 tests and 131 tests of the scripts.

**Limits.** The check reads text, not rendered Markdown: a row inside a comment or a code block counts as a row. A line of prose that holds both a bar and an ADR number is refused. The index has neither.

No test reads real market data or sealed data, calls the network or needs a real key.

## 3. The sentences on M0 and the pilot

**Need, section 6:**

> **M0 ended on 2026-12-30 without the comparison of the three methods**, under the stop rule of the plan of `CVN-N018-EG-S01`: a single model call was right on almost every visible example, even made harder. The added value of the agent is not demonstrated; the single call is the provisional reference, without comparative validation.

**Story, "Gap of the pilot":**

> The twelve verdicts of the pilot of 2026-12-26 are **not replayed**. The owner confirmed on 2026-12-31 that the recorded verdicts exist, in the original report, but could not confirm the exact version of the judge, the exact data with their checksums, nor the right to keep and use them. The verdicts are therefore neither confirmed nor contradicted here. The pilot is not rebuilt, and its confirmation is not reopened. The eleven synthetic cases of the plan (§3.5) are used instead.

**Context, roadmap, row M0, changed in this revision** (its objective, then its outcome):

> M0 — Agentic MVP — Does an agent add value when it prepares and checks a hypothesis? — Governance layer; no real order, no private data; an isolated bench for the three methods, with cost tracing; a hypothesis from a brief; the agent tested on hidden files, then, as first planned, compared with a script and a single model call on separate hidden files. Synthetic files only. **Outcome**: ended before that comparison (Status, above)

## 4. Departures from the plan

None. `adr_index` still refuses a repository without an index in every case, as in revision 1.

## 5. Critical excerpts

**E1** — the check. `scripts/hygiene.py`, lines 92–97:

```text
ADR_FILE = re.compile(r"^A[0-9]{4}[^/]*\.md$")
ADR_LINK = re.compile(r"\]\((?:\./)?(A[0-9]{4}[^)/\s]*\.md)\)")
ADR_ID = re.compile(r"A[0-9]{4}")
ADR_ROW = re.compile(r"\| \[(A[0-9]{4})\]\((\1[^)/\s]*\.md)\) \| [^|]+ \| (draft|active)(?:, amended [^|]*)? \|")
ADR_STATUS = re.compile(r"^\s*\*\*Status\*\*(.*)$", re.MULTILINE)
FOUNDING_ADRS = ("A0002", "A0003", "A0004")  # plan of CVN-N018-EA-S03, §3.6
```

`scripts/hygiene.py`, lines 100–123:

```text
def check_adr_index(root: Path, files: list[str], policy: Policy) -> list[str]:
    prefix = ADR_DIR_REL + "/"
    adrs = {f[len(prefix) :] for f in files if f.startswith(prefix) and ADR_FILE.match(f[len(prefix) :])}
    index_path = root / ADR_DIR_REL / "index.md"
    if not index_path.exists():
        return ["documentation/adr/index.md missing"]
    index = index_path.read_text(encoding="utf-8")
    listed = set(ADR_LINK.findall(index))
    problems = [f"not in index: {a}" for a in sorted(adrs - listed)]
    problems += [f"listed but missing: {a}" for a in sorted(listed - adrs)]
    problems += [f"founding ADR missing: {f}" for f in FOUNDING_ADRS if not any(a.startswith(f + "-") for a in adrs)]
    statuses: dict[str, list[str]] = {}
    for n, line in enumerate(index.splitlines(), 1):
        if "|" in line and ADR_ID.search(line):  # never skipped: an unread row would hide what it says
            row = ADR_ROW.fullmatch(line)
            if row is None:
                problems.append(f"index.md:{n}: not a row `| [A0000](A0000-file.md) | title | draft or active |`")
            else:
                statuses.setdefault(row[2], []).append(f": {row[3]}")
    for adr in sorted(adrs & listed):
        declared = ADR_STATUS.findall((root / prefix / adr).read_text(encoding="utf-8"))
        if len(declared) != 1 or declared != statuses.get(adr):
            problems.append(f"not one status, the same in the file and in one row of the index: {adr}")
    return problems
```

**E2** — its new tests. `scripts/tests/test_hygiene.py`, lines 109–175:

```text
    def test_status_is_that_of_the_index(self) -> None:
        self.index(*self.adrs, status="draft, amended 2026-12-30 (`X`)")
        self.assertEqual(self.problems(), [])
        for status in ("active", "unknown", "", "draft, active"):
            with self.subTest(status=status):
                self.adr("A0002-two.md", status)
                self.assertEqual(self.problems(), [self.STATUS])

    def append_to(self, name: str, text: str) -> None:
        with (self.root / "documentation/adr" / name).open("a", encoding="utf-8") as handle:
            handle.write(text)

    def test_two_rows_for_one_adr(self) -> None:
        """In both orders, and when the two rows agree."""
        row = "| [A0002](A0002-two.md) | t | {} |\n"
        others = [name for name in self.adrs if name != "A0002-two.md"]
        for pair in (("active", "draft"), ("draft", "active"), ("draft", "draft")):
            with self.subTest(pair=pair):
                self.index(*others)
                for status in pair:
                    self.append_to("index.md", row.format(status))
                self.assertEqual(self.problems(), [self.STATUS])

    def test_two_statuses_in_one_file(self) -> None:
        for first, second in (("draft", "active"), ("active", "draft"), ("draft", "draft"), ("draft", "unknown")):
            with self.subTest(first=first, second=second):
                self.adr("A0002-two.md", first)
                self.append_to("A0002-two.md", f"\n**Status**: {second}\n")
                self.assertEqual(self.problems(), [self.STATUS])

    def test_the_same_duplicate_in_the_file_and_in_the_index(self) -> None:
        self.append_to("index.md", "| [A0002](A0002-two.md) | t | draft |\n")
        self.append_to("A0002-two.md", "\n**Status**: draft\n")
        self.assertEqual(self.problems(), [self.STATUS])

    def test_a_row_is_never_skipped(self) -> None:
        """A complete row for a missing file gives one problem; an incomplete one gives two."""
        missing = "listed but missing: A0099-absent.md"
        self.append_to("index.md", "| [A0099](A0099-absent.md) | t | draft |\n")
        self.assertEqual(self.problems(), [missing])
        for row in (
            "| [A0099](A0099-absent.md) | t | draft",
            "| [A0099](A0099-absent.md) | t |",
            "| [A0099](A0099-absent.md) | t",
            "[A0099](A0099-absent.md) | t | draft |",
            "| [A0099](A0099-absent.md) | t | unknown |",
            "| [A0098](A0099-absent.md) | t | draft |",
        ):
            with self.subTest(row=row):
                self.index(*self.adrs)
                self.append_to("index.md", row + "\n")
                problems = self.problems()
                self.assertEqual((len(problems), problems[0]), (2, missing))
                self.assertIn("index.md:7: not a row", problems[1])

    def test_an_unreadable_row_for_an_existing_adr(self) -> None:
        for row in ("| [A0002](A0002-two.md) | t | active", "| A0002 | t | active |", "| [A0002](A0002-two.md#x) | t | active |"):
            with self.subTest(row=row):
                self.index(*self.adrs)
                self.append_to("index.md", row + "\n")
                self.assertEqual(len(self.problems()), 1)

    def test_a_link_outside_the_table_is_still_checked(self) -> None:
        self.append_to("index.md", "\nSee [this](A0099-absent.md).\n")
        self.assertEqual(self.problems(), ["listed but missing: A0099-absent.md"])
```

Differential diff: `git diff --no-ext-diff --no-color --full-index 237bb2dffbe27077e07e3574dde2f1324ab29f9e eec22270f4cb46bd0ba12cdc704a98ea7b301dc5 -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-EA-S03-pr-review.md'`, SHA-256 of its output `7d770df1e091d38327c59db301da74da69cd48689a00842ccb980343580f5c31`.

Full diff: the same command from `92119997751046bbf8b1b34bb96713aa334bd7be`, SHA-256 `8496cf6f7acf8ff8bb2bb9326880cc75dfade8274f236a5c1e446d6aa45ef04c`.

## 6. Question for the committee

1. Is B1 closed: can two statuses for one ADR still pass, in the file or in the index?
2. Is B2 closed: can a reference to a missing file, or a row that the check cannot read, still go unseen?
3. Is the check at least as strong as before this PR in every case?
4. Do the sentences of §3 say correctly what M0 did and did not show, and what the pilot leaves unproved?

---

## Verdict

**Verdict**: pending · **Date**: · **Committee session**: · **Meeting**:

**Blockers**:

**Owner decision**:

**Waiver**:
