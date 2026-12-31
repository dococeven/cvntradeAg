# PR review — `CVN-N018-EA-S03` — PR #22 — Charter and reference verdicts frozen before the judge

**Story**: `CVN-N018-EA-S03` · **PR**: #22 · **Plan**: `documentation/reviews/2026-12-31-CVN-N018-EA-S03-charter-baseline-plan.md` · **Date**: 2026-12-31 · **Revision**: 3 (differential) · **Size**: 177 lines, ~3,100 tokens
**Reviewed base**: `92119997751046bbf8b1b34bb96713aa334bd7be` · **Reviewed content**: commit `b3a5e209093d8bfed3b5c98ddff599be8d91f941`. The next commit changes this dossier only; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change.

**Previous reviews**: revision 1, session `03608e27`, `meeting#305`, `REJECTED`; revision 2, session `9bb15c6e`, `meeting#306`, `REJECTED`, with dossier digest `00cd992c090ed7dee5676bf53e4243b5a234e2fb66c5f49d9ded7eeb03badfa6` and reviewed head `c9b6e6d8ff420e005512d604add27fd701579f31`. The two blockers of revision 1 were closed for their five counterexamples; revision 2 left these two:

| Finding of `9bb15c6e` | Treatment |
|---|---|
| **B1** Two files can share an ADR number, with two statuses | Closed. A number used by two files is refused, whatever the rows and the statuses say (E1, `numbers`) |
| **B2** A missing file is not seen when its link has a fragment | Closed, by a change of principle: **every ADR file name written anywhere in the page must exist**, whatever the link around it (E1, `ADR_NAME`). The check no longer depends on the form of a link |
| Recommendation: limit the review to the check, and give the former link rule if a comparison is kept | Done: §2, "Comparison with the check before this PR" |

In the same spirit, a second status is now seen whatever its form (`**Status:** active`, `Status: active`, a list item, a heading), not only in the form of the template.

## 1. What changed since revision 2

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `documentation/stories/CVN-N018-EA-S03.md` | +1/−1 | low | Record of revision 2 |
| `scripts/hygiene.py` | +7/−4 | control | E1 |
| `scripts/tests/test_hygiene.py` | +33/−3 | control | E2; the test of a link outside the table becomes a wider one; no assertion lost |

**Maintenance delta** since revision 2: `production +7/−4 | tests +33/−3 | docs +1/−1 | files +0/−0 | dependencies +0/−0`. The whole PR, this dossier excluded: 15 files changed, 835 insertions(+), 25 deletions(-).

**Unchanged since revision 1**: `charter.py`, its tests, the dummy charter, the eleven verdicts and their hashes. The sentences on M0 and the pilot, accepted by revision 2, have not changed either. The accepted findings on all of them are inherited.

## 2. Tests and evidence

**The cases of both reviews, replayed on the three versions of the check.** Synthetic index and files, three founding ADRs, rows in the format of the repository (`| [A0002](A0002-x.md) | title | status |`):

| Case | Revision 1 | Revision 2 | Revision 3 |
|---|---|---|---|
| one matching row | accepted | accepted | accepted |
| one mismatched row | refused | refused | refused |
| rows active, draft | accepted | refused | refused |
| rows draft, active | refused | refused | refused |
| file draft, active | accepted | refused | refused |
| file active, draft | refused | refused | refused |
| absent, whole row | refused | refused | refused |
| absent, no last bar | accepted | refused | refused |
| absent, no status cell | accepted | refused | refused |
| absent, title only | accepted | refused | refused |
| founder deleted with its row | refused | refused | refused |
| one number, two files, draft then active | accepted | accepted | refused |
| the same, active then draft | accepted | accepted | refused |
| one number, two files, equal statuses | accepted | accepted | refused |
| two distinct numbers | accepted | accepted | accepted |
| absent, with a fragment, in a title | accepted | accepted | refused |
| absent, without it, in a title | accepted | refused | refused |
| absent, with a fragment, in prose | accepted | accepted | refused |
| existing, with a fragment, in a title | accepted | accepted | accepted |
| existing, with a fragment, in prose | accepted | accepted | accepted |

**Comparison with the check before this PR.** That check only compared the set of files with the links found by `\]\((?:\./)?(A[0-9]{4}[^)/\s]*\.md)\)`, over the whole page. Both versions were run on the same 56,169 synthetic pages, the first ones of a seeded random draw stopped after 40 seconds: files present or absent, eight forms of link, whole and broken rows, one or two statuses, odd file names. The former check refused 24,718 of them; **the new one accepts none of these**. It accepts 6,146 pages in all. This is evidence on drawn cases, not a proof.

- **Committed tests** (E2): a missing file is seen in eight forms, in a title and in prose, and the same forms pass when the file exists; two files for one number, in both orders and with equal statuses; a second status in four other forms. The tests of revision 2 stay.
- **Broken rules**: 23 changes that weaken the check were made one at a time in a copy; the tests detect all 23, and the unbroken copy passes.
- **The repository itself passes**: its twelve ADRs have one row and one status each.
- **CI** on the reviewed content: `qa` and `repo-hygiene` pass (run 52872031154). `guardrails` fails on G3 and G5 alone, both for the missing evidence block.
- **CodeRabbit**: three comments on this check over the three heads. The first is B1 of revision 1, the second is B2 of `9bb15c6e`; both are closed. The third, on the reviewed content, asks to accept a link such as `[x](A0001-one.md#history.md)`, now refused although the file exists. Not applied: it is a refusal in excess, with a clear message, on a form that the index does not use; stopping at `#` would hide a cited name that holds this character, which the check before this PR saw.
- **Whole suite, locally**: 381 tests and 133 tests of the scripts.

**Limits.** The check reads text, not rendered Markdown. This errs on the side of refusal: a name or a row inside a comment counts, so does the name of an ADR file of another repository, and a link whose section itself ends in `.md` is refused although its file exists. Two things are not seen: the name of a section after `#`, and a cited name that holds a space, a slash or a closing parenthesis, or that does not end in `.md`. No ADR file has such a name, and the check before this PR did not see them either. The index has none of these cases.

No test reads real market data or sealed data, calls the network or needs a real key.

## 3. Departures from the plan

None. `adr_index` still refuses a repository without an index in every case, as in revision 1.

## 4. Critical excerpts

**E1** — the check. `scripts/hygiene.py`, lines 92–98:

```text
ADR_FILE = re.compile(r"^A[0-9]{4}[^/]*\.md$")
# A file name anywhere in the page, whatever the link around it; `](` ends the label of a link.
ADR_NAME = re.compile(r"A[0-9]{4}(?:(?!\]\()[^)/\s])*\.md")
ADR_ID = re.compile(r"A[0-9]{4}")
ADR_ROW = re.compile(r"\| \[(A[0-9]{4})\]\((\1[^)/\s]*\.md)\) \| [^|]+ \| (draft|active)(?:, amended [^|]*)? \|")
ADR_STATUS = re.compile(r"^[^\w\n]*Status[^\w\n]*:.*$", re.MULTILINE)
FOUNDING_ADRS = ("A0002", "A0003", "A0004")  # plan of CVN-N018-EA-S03, §3.6
```

`scripts/hygiene.py`, lines 101–126:

```text
def check_adr_index(root: Path, files: list[str], policy: Policy) -> list[str]:
    prefix = ADR_DIR_REL + "/"
    adrs = {f[len(prefix) :] for f in files if f.startswith(prefix) and ADR_FILE.match(f[len(prefix) :])}
    index_path = root / ADR_DIR_REL / "index.md"
    if not index_path.exists():
        return ["documentation/adr/index.md missing"]
    index = index_path.read_text(encoding="utf-8")
    listed = set(ADR_NAME.findall(index))
    problems = [f"not in index: {a}" for a in sorted(adrs - listed)]
    problems += [f"listed but missing: {a}" for a in sorted(listed - adrs)]
    problems += [f"founding ADR missing: {f}" for f in FOUNDING_ADRS if not any(a.startswith(f + "-") for a in adrs)]
    numbers = [a[:5] for a in sorted(adrs)]
    problems += [f"number used by two files: {n}" for n in sorted({n for n in numbers if numbers.count(n) > 1})]
    statuses: dict[str, list[str]] = {}
    for n, line in enumerate(index.splitlines(), 1):
        if "|" in line and ADR_ID.search(line):  # never skipped: an unread row would hide what it says
            row = ADR_ROW.fullmatch(line)
            if row is None:
                problems.append(f"index.md:{n}: not a row `| [A0000](A0000-file.md) | title | draft or active |`")
            else:
                statuses.setdefault(row[2], []).append(f"**Status**: {row[3]}")
    for adr in sorted(adrs & listed):
        declared = ADR_STATUS.findall((root / prefix / adr).read_text(encoding="utf-8"))
        if len(declared) != 1 or declared != statuses.get(adr):
            problems.append(f"not one status, the same in the file and in one row of the index: {adr}")
    return problems
```

**E2** — its new tests. `scripts/tests/test_hygiene.py`, lines 171–205:

```text
    def test_a_missing_file_is_seen_in_every_form(self) -> None:
        forms = ("[x]({})", "[x]({}#history)", "[x](./{})", "[x](../adr/{}#a)", '[x]({} "t")', "[x](<{}>)", "[x]: {}", "`{}`")
        for form in forms:
            for place in ("\nSee {}\n", "| [A0006](A0006-six.md) | See {} | draft |\n"):
                with self.subTest(form=form, place=place):
                    self.adr("A0006-six.md")
                    self.index(*self.adrs)
                    row = place if place.startswith("|") else "| [A0006](A0006-six.md) | t | draft |\n" + place
                    self.append_to("index.md", row.format(form.format("A0001-one.md")))
                    self.assertEqual(self.problems(), [])
                    self.index(*self.adrs)
                    self.append_to("index.md", row.format(form.format("A0099-absent.md")))
                    self.assertEqual(self.problems(), ["listed but missing: A0099-absent.md"])

    def test_a_number_has_one_file(self) -> None:
        """Each file agrees with its own row, in both orders and when the statuses are equal."""
        for status in ("active", "draft"):
            for first in (True, False):
                with self.subTest(status=status, first=first):
                    self.adr("A0002-other.md", status)
                    row = f"| [A0002](A0002-other.md) | t | {status} |\n"
                    self.index(*(() if first else self.adrs))
                    self.append_to("index.md", row)
                    for name in self.adrs if first else ():
                        self.append_to("index.md", f"| [{name[:5]}]({name}) | t | draft |\n")
                    self.assertEqual(self.problems(), ["number used by two files: A0002"])

    def test_a_status_written_in_another_way(self) -> None:
        for line in ("**Status:** active", "Status: active", "- **Status**: active", "## Status: active"):
            with self.subTest(line=line):
                self.adr("A0002-two.md")
                self.append_to("A0002-two.md", f"\n{line}\n")
                self.assertEqual(self.problems(), [self.STATUS])
```

Differential diff: `git diff --no-ext-diff --no-color --full-index c9b6e6d8ff420e005512d604add27fd701579f31 b3a5e209093d8bfed3b5c98ddff599be8d91f941 -- . ':(exclude)documentation/reviews/2026-12-31-CVN-N018-EA-S03-pr-review.md'`, SHA-256 of its output `daa63f840812052957565afc56c6875a03f9377846509da973af478fcda1014f`.

Full diff: the same command from `92119997751046bbf8b1b34bb96713aa334bd7be`, SHA-256 `208ce39c87a39cc65caed6a865c111cf7b184a958d69efccebd76e436147ce70`.

## 5. Question for the committee

1. Is B1 closed: can one ADR number still carry two statuses in the current files and index?
2. Is B2 closed: can the name of a missing ADR file still go unseen in the index?
3. Is the check at least as strong as before this PR, on the evidence of §2?

---

## Verdict

**Verdict**: `PASSED` · **Date**: 2026-12-31 · **Committee session**: `a55b3787` · **Meeting**: `meeting#307`

**Blockers**: none

**Owner decision**:

**Waiver**:
