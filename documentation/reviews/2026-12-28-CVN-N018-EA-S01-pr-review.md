# PR review — `CVN-N018-EA-S01` — PR #14 — Governance layer and founding documents of the cvntradeAg repository

**Story**: `CVN-N018-EA-S01` · **PR**: #14 · **Plan**: `documentation/reviews/2026-12-26-CVN-N018-EA-S01-bootstrap-plan.md` · **Date**: 2026-12-28 · **Revision**: 2 (differential) · **Size**: 261 lines, ~4,200 tokens
**Reviewed base**: `9ef43629b6bcb6e9f1e8acdfeca25315f47b7bb7` · **Reviewed content**: commit `b6b7f2b9bb796ae0479b3ec05a80985807e7c8a5`. The next commit replaces this dossier with no other change; it is the evidence block's `reviewed_head_sha` (the PR head commit, not the synthetic merge commit)

> Self-contained and public (A0012 invariant 4). The text above `## Verdict` is digested into the `committee_review` evidence block (`dossier_sha256`): after the review, only the verdict block may change. Any other change, a new commit, a merge from the base branch or a rebase invalidates the evidence and needs a new review. Contents and sizes follow "Size and evidence" in `documentation/process/STORY_WORKFLOW.md`.

**Previous reviews**

- **Plan**: `6f3ac4d4` (`meeting#283`, revision 2.1, `REJECTED`), then `77dae0b9` (`meeting#284`, revision 2.2, `PASSED`).
- **PR, revision 1**: `ed3af253` (`meeting#285`, 2026-12-27), `REJECTED`, two governance blockers. Reviewed head `04293318baa8d8ce37d8f3fdbb8ea74f159d296e`, reviewed content `df1313737960f888937442f7974648643e7081e5`, dossier digest `34bc7d5fc0aac41d036f259b9f5384395ab8a4f68930e25bc383684abdaeef16`. Revision 1 is this file at the reviewed head; it holds the inventory of the 110 files and the excerpts E1 to E10, called `r1-E1` to `r1-E10` here.

| Finding of `ed3af253` | Treatment |
|---|---|
| **B1** — G5 does not compare the Story of the evidence dossier with the PR's | **Corrected** (E1, E3). A dossier of another Story, or without a Story, is refused, even with a correct digest and a complete waiver |
| **B2** — a loading error can disable the masking of private strings | **Corrected** (E2, E4). Without a usable list the private command is not run; a filter failure is an error. §2 gives what was reproduced |
| Missing evidence: the unchanged `tests/contract/` line of the policy | **Added**: E5 |
| Limit L2 — G5 accepts a dossier whose verdict line is unfilled | Unchanged: accepted for this PR under the owner's explicit check. Not corrected here, to keep this revision to the blockers |
| Recommendation on A0004 (power measured at the `MDE`; ceiling also under the pure null) | For the qualification of the judge (Epics C and D); no change here |

## 1. What changed since revision 1

Six files, without this dossier. No file is added or deleted. All other content, and every assumption, is the content reviewed by `ed3af253`.

| File | +/− | Risk | Evidence |
|---|---|---|---|
| `scripts/guardrails.py` | +2/−0 | critical | E1; `test_g5_dossier_of_another_story`; closes `ed3af253`-B1 |
| `scripts/gov.sh` | +9/−6 | control | E2; three tests of `GovShTest`; closes `ed3af253`-B2. **Removed**: the temporary pattern file, replaced by a variable |
| `scripts/tests/test_rules.py` | +15/−0 | control | E3; one test added, two cases; none removed |
| `scripts/tests/test_obs_check.py` | +40/−0 | control | E4; three tests added; none removed |
| `documentation/process/GOVERNANCE_TOOLING.md` | +2/−2 | low | The two new refusal reasons and the fail-closed rule |
| `documentation/stories/CVN-N018-EA-S01.md` | +1/−1 | low | Record of session `ed3af253` |

**Maintenance delta**: `production +11/−6 | tests +55/−0 | docs +3/−3 | files +0/−0 | dependencies +0/−0`

**Whole PR**, without this dossier: 110 files, +7169/−1; 66 are `sensitive`.

## 2. Sensitive paths touched

All four files under `scripts/`.

- **G5** (`guardrails.py`): one condition is added; none is changed or removed. The evaluator's interface is unchanged.
- **Masking** (`gov.sh`). Reproduced on the previous version with a synthetic string: when the list is **missing**, the command ran and the string came out in clear, with exit 0. When the list was **unreadable**, `set -e` already stopped the script on the test machine, but only as a side effect. A failure of `awk` was never reported. The new version refuses a missing, unreadable or empty list with `event=gov_refused reason=forbidden_strings_unavailable` before the command starts, and reports `reason=output_filter_failed` if the filter fails.
- **An empty list is refused too.** The review asked to distinguish a list left empty on purpose from a loading error. No use needs an empty list, and `check_forbidden_strings.sh` already refuses one: the same rule applies in both places.
- **Limit.** A filter failure is known only after the command has run: the rest of the output is lost and the exit code is 2, but an effect of the command on the tracker remains.

## 3. Conformance to the plan

| Plan item (revision 2.2) | Status |
|---|---|
| Items of revision 1, §3 | Unchanged, except the row below |
| Cloned controls keep their code (plan §3.2, risk R1) | Departed: D5 (§5) |

## 4. Tests and evidence

**Local run on the reviewed content** (2026-12-28, Python 3.11.13, detect-secrets 1.5.0): 115 tests pass, none skipped (111 before, four added); the seven hygiene checks pass; the pin check is skipped (no `pyproject.toml`); all pre-commit hooks pass; the private forbidden-strings check finds nothing in the tracked files.

**The new tests prove the defects.** Run against the scripts of revision 1, the refusal tests fail: `test_g5_dossier_of_another_story` (both cases), `test_unusable_list_refused_before_the_command` and `test_filter_failure_is_an_error`. The normal masking case, `test_output_masked_and_exit_code_kept`, passes on both versions: it is the positive control.

**CI on revision 1** (`0429331`): `repo-hygiene` and `qa` pass; `guardrails` fails as expected: `no_applicable_policy` on the base, and only G3 and G5 on the candidate, for lack of an evidence block. CI on this revision runs when its head is pushed; the owner checks it before the merge.

**Rehearsal of the end state**, with the corrected gate, in a temporary clone, with a draft of this dossier and a made-up session id:

| Case | Applicable | Candidate | Failing rules |
|---|---|---|---|
| Verdict filled, evidence block present | `ERROR`, `no_applicable_policy` | `PASS` | none |
| No evidence block | `ERROR`, `no_applicable_policy` | `FAIL` | G3, G5 |
| Another file changed after the review | `ERROR`, `no_applicable_policy` | `FAIL` | G5 |
| Plan changed above its verdict after the review | `ERROR`, `no_applicable_policy` | `FAIL` | G3, G5 |
| This dossier changed above its verdict after the review | `ERROR`, `no_applicable_policy` | `FAIL` | G5 |
| This dossier names another Story (`ed3af253`-B1) | `ERROR`, `no_applicable_policy` | `FAIL` | G5 |
| Verdict line of this dossier left unfilled (limit L2) | `ERROR`, `no_applicable_policy` | `PASS` | none |

The gate itself ends in `FAIL` in every case, because the base holds no policy: that is the bootstrap exception.

**Known limits**: L1, L2 and L4 to L7 of revision 1 are unchanged. **L3 is closed** by B1.

**Still to be done before the merge** (owner): the evidence block of this review on the final head; a candidate evaluation that passes G1–G6; `repo-hygiene` on that head; `git ls-tree` on the base; the exception recorded on issue #9 with the PR number and both SHAs.

No test reads real market data or sealed data, calls the network or needs a real key.

## 5. Departures from the plan

- **[DEPARTURE D5]** The plan says that the code of the cloned controls is unchanged. `guardrails.py` and `gov.sh` now differ from their source, by the corrections that session `ed3af253` required. The four other Python control scripts are still the source's code.

  > **D5 accepted by the owner on 2026-12-28.** Limited to the corrections of findings `ed3af253-B1` and `ed3af253-B2` in `guardrails.py` and `gov.sh`, including their regression tests. An unusable, missing or empty forbidden-strings list must prevent execution. These changes strengthen the inherited controls. All other provisions of the approved plan remain unchanged.

D1 to D4 are unchanged.

## 6. Critical excerpts

**E1** — `scripts/guardrails.py`, `check_evidence`:

```diff
@@ -347,10 +347,12 @@ def check_evidence(policy: Policy, pr: PullRequest, repo: Repo, story: str | Non
     elif split_dossier(policy, reviewed)[0] != split_dossier(policy, text)[0]:
         errors.append("evidence dossier changed above its verdict heading after the review")
     if dossier_digest(policy, text) != fields["dossier_sha256"]:
         errors.append("dossier_sha256 does not match the dossier text above its verdict heading")
     info = parse_dossier(policy, text)
+    if info.story != story:
+        errors.append("evidence dossier Story id differs from the PR's")
     if info.verdict is not None and info.verdict != fields["verdict"]:
         errors.append("evidence verdict differs from the dossier's verdict line")
     if fields["verdict"] != "PASSED" and not info.waiver_complete:
         errors.append(f"evidence verdict {fields['verdict']} without a complete waiver in the dossier")
     return errors
```

`story` is the PR's Story id (from its title, else its `Story:` line); `info.story` is read above the dossier's verdict heading. If the PR has no Story id, the condition that precedes this one already refuses the evidence.

**E2** — `scripts/gov.sh`:

```diff
@@ -42,18 +42,21 @@ cd "$GOV_DIR"
 # spaces on purpose (a program and its fixed arguments).
 if [ "$capability" = obs-check ]; then
   # The probe id is generated here, not by the tooling, and the answer must
   # echo it within an outer timeout.
   # shellcheck disable=SC2086
   exec python3 "$CVNTRADEAG_ROOT/scripts/gov_probe.py" -- $command "$@"
 fi
 # Lines containing a string of the git-ignored .forbidden-strings are masked,
 # and the tooling's location is shown as <governance>, so neither can be copied
-# into a commit, a PR or an issue (A0009, A0011).
-patterns="$(mktemp)"; trap 'rm -f "$patterns"' EXIT
-{ [ -f "$CVNTRADEAG_ROOT/.forbidden-strings" ] && grep -vE '^\s*(#|$)' "$CVNTRADEAG_ROOT/.forbidden-strings"; true; } > "$patterns"
+# into a commit, a PR or an issue (A0009, A0011). Fails closed: without a usable
+# list (missing, unreadable or empty) the command is not run, and a failure of
+# the filter is an error (A0007).
+patterns="$(grep -vE '^[[:space:]]*(#|$)' "$CVNTRADEAG_ROOT/.forbidden-strings" 2>/dev/null)" || refuse forbidden_strings_unavailable
 set +e
 # shellcheck disable=SC2086
-$command "$@" 2>&1 | awk -v pf="$patterns" -v home="$GOV_DIR" '
-  BEGIN { while ((getline p < pf) > 0) if (length(p)) pat[++n] = tolower(p) }
+$command "$@" 2>&1 | GOV_PATTERNS="$patterns" awk -v home="$GOV_DIR" '
+  BEGIN { n = split(tolower(ENVIRON["GOV_PATTERNS"]), pat, "\n") }
   { while ((k = index($0, home)) > 0) $0 = substr($0, 1, k - 1) "<governance>" substr($0, k + length(home)); l = tolower($0); for (i = 1; i <= n; i++) if (index(l, pat[i])) { print "[line masked: contained a forbidden string]"; next } print }'
-exit "${PIPESTATUS[0]}"
+status=("${PIPESTATUS[@]}")
+[ "${status[1]}" -eq 0 ] || refuse output_filter_failed
+exit "${status[0]}"
```

`refuse` prints `event=gov_refused capability=<name> reason=<code>` on stderr and exits 2. `grep` returns a non-zero code for a missing or unreadable file and when no pattern remains.

**E3** — `scripts/tests/test_rules.py`:

```diff
@@ -368,0 +369,15 @@ class RulesTest(unittest.TestCase):
+    def test_g5_dossier_of_another_story(self) -> None:
+        own = dossier("PR review text", VERDICT_REJECTED_WAIVED)
+        for name, text in {
+            "another story": dossier("PR review text", VERDICT_REJECTED_WAIVED, story="CVN-N018-EA-S02"),
+            "no story": own.replace(f"**Story**: `{STORY}`", "No Story line"),
+        }.items():
+            with self.subTest(dossier=name):
+                self.assertNotEqual(text, own)
+                scenario = Scenario(
+                    pr_dossier_head=text,
+                    pr_dossier_reviewed=text,
+                    body=body(evidence(verdict="REJECTED", dossier_sha256=f'"{digest(text)}"')),
+                )
+                self.assertOnlyFails(scenario, "G5", "evidence dossier Story id")
+
```

The passing case is `test_g5_rejected_with_waiver_passes`, unchanged: the same dossier with the PR's own Story.

**E4** — `scripts/tests/test_obs_check.py`:

```diff
@@ -121,0 +122,40 @@ class GovShTest(unittest.TestCase):
+    def run_capability(self, forbidden: str | None, awk: str | None = None) -> subprocess.CompletedProcess[str]:
+        """Runs a stub capability from a temporary copy of gov.sh, with its own .forbidden-strings."""
+        with tempfile.TemporaryDirectory() as tmp:
+            root = Path(tmp)
+            (root / "scripts").mkdir()
+            shutil.copy(ROOT / "scripts/gov.sh", root / "scripts/gov.sh")
+            if forbidden == "unreadable":
+                (root / ".forbidden-strings").mkdir()  # a read error for every user, root included
+            elif forbidden is not None:
+                (root / ".forbidden-strings").write_text(forbidden, encoding="utf-8")
+            stub = root / "stub.sh"
+            stub.write_text("echo started\necho at PRIVATE.example.invalid\necho in $PWD\nexit 3\n", encoding="utf-8")
+            path = os.environ["PATH"]
+            if awk is not None:
+                (root / "bin").mkdir()
+                (root / "bin/awk").write_text(awk, encoding="utf-8")
+                (root / "bin/awk").chmod(0o755)
+                path = f"{root / 'bin'}:{path}"
+            env = {**os.environ, "PATH": path, "GOV_DIR": tmp, "GOV_COMMITTEE": f"bash {stub}"}
+            return subprocess.run(["bash", str(root / "scripts/gov.sh"), "committee"], env=env,
+                                  capture_output=True, text=True)
+
+    def test_output_masked_and_exit_code_kept(self) -> None:
+        proc = self.run_capability("# hosts\n\nother.example.invalid\nprivate.example.invalid\n")
+        self.assertEqual(proc.returncode, 3, proc.stderr)
+        self.assertEqual(proc.stdout.splitlines()[:2], ["started", "[line masked: contained a forbidden string]"])
+        self.assertIn("<governance>", proc.stdout)
+
+    def test_unusable_list_refused_before_the_command(self) -> None:
+        for name, forbidden in {"missing": None, "unreadable": "unreadable", "empty": "", "comments only": "# hosts\n\n"}.items():
+            with self.subTest(list=name):
+                proc = self.run_capability(forbidden)
+                self.assertEqual((proc.returncode, proc.stdout), (2, ""))
+                self.assertIn("reason=forbidden_strings_unavailable", proc.stderr)
+
+    def test_filter_failure_is_an_error(self) -> None:
+        proc = self.run_capability("private.example.invalid\n", awk="#!/bin/sh\ncat >/dev/null\nexit 1\n")
+        self.assertEqual((proc.returncode, proc.stdout), (2, ""))
+        self.assertIn("reason=output_filter_failed", proc.stderr)
+
```

**E5** — `.github/guardrails/policy.toml`, lines 59 to 73, unchanged since revision 1:

```toml
[paths.sensitive]
# G5: a PR that changes one of these paths carries a valid evidence block.
description = "The whole package, contract and control tests and every control file"
prefixes = [
  "src/cvntradeag/",
  "tests/contract/",
  "tests/controls/",
  ".github/",
  ".devcontainer/",
  "scripts/",
  ".claude/hooks/",
  ".claude/skills/",
]
files = [
  ".claude/settings.json",
```

`test_patterns.py`, line 17, holds the matching case: `("tests/contract/test_x.py", False, True)`, that is, not a `code` path, but a `sensitive` one.

**Identified diffs** (`git diff --no-ext-diff --no-color --full-index <from> <to> -- . ':(exclude)documentation/reviews/2026-12-28-CVN-N018-EA-S01-pr-review.md'`, SHA-256 of the output):

- since revision 1: from `df1313737960f888937442f7974648643e7081e5` to `b6b7f2b9bb796ae0479b3ec05a80985807e7c8a5`: `c9c73ec4d4ca9754414c6ea16b3b2aff533bd6e6414559a2619f965a5720df15`
- whole PR: from `9ef43629b6bcb6e9f1e8acdfeca25315f47b7bb7` to `b6b7f2b9bb796ae0479b3ec05a80985807e7c8a5`: `04e1c177347027524491dfc855b63cc9c4ed3507a6e1dd930e57c7c059c8cc12`

## 7. Question for the committee

1. Does revision 2 close `ed3af253`-B1 and `ed3af253`-B2, by the closing criteria of that session?
2. Is it right to refuse an empty list like a missing one?
3. Is departure D5, accepted by the owner in the terms of §5, sound and limited enough?
4. With E5, does the policy keep every control that applies to this project?
5. May the PR be merged once the conditions of §4 are met, L2 staying under the owner's explicit check?

---

## Verdict

**Verdict**: `PASSED | REJECTED | INCONCLUSIVE` · **Date**: YYYY-MM-DD · **Committee session**: `<8 hex>` · **Meeting**: `meeting#<n>`

**Blockers**:

**Owner decision**:

**Waiver**:
