"""repo-hygiene checks (plan of ``CVN-N018-EA-S01``, §3.2 and §7): a failing and a passing fixture
for each rule. Fixtures are built in temporary folders; secrets are assembled at
run time so that none is committed."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts import hygiene

ROOT = Path(__file__).resolve().parents[2]
POLICY = hygiene.load_policy(ROOT)
SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"


class TempTree(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.root)

    def write(self, rel: str, text: str) -> str:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return rel

    def files(self) -> list[str]:
        return sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file())


class AnchorsTest(TempTree):
    FIRST = f"2026-12-31 dry-run charter sha256:{'a' * 64}\n"
    SECOND = f"2027-01-01 dry-run registry sha256:{'b' * 64}\n"

    def git(self, *arguments: str) -> None:
        identity = ("-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false")
        # Background maintenance would race the removal of the folder.
        identity += ("-c", "maintenance.auto=false", "-c", "gc.auto=0")
        subprocess.run(["git", *identity, *arguments], cwd=self.root, check=True, capture_output=True)

    def problems(self, before: str, after: str | None) -> list[str]:
        """On the merge commit of a PR whose branch has two commits: the first parent is the base."""
        self.tearDown()
        self.root.mkdir()
        self.git("init", "-q", "-b", "main")
        self.write(hygiene.ANCHORS_REL, before)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        self.git("switch", "-q", "-c", "branch")
        if after is None:
            (self.root / hygiene.ANCHORS_REL).unlink()
        else:
            self.write(hygiene.ANCHORS_REL, after)
        for message in ("change", "another commit"):
            self.git("add", "-A")
            self.git("commit", "-q", "--allow-empty", "-m", message)
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "merge", "branch")
        return hygiene.check_anchors_append_only(self.root, [], POLICY)

    def test_lines_may_only_be_added(self) -> None:
        both = "# comment\n" + self.FIRST + self.SECOND
        self.assertEqual(self.problems(both, both), [])
        self.assertEqual(self.problems("# comment\n", both), [])
        for after in (
            both.replace("a" * 64, "c" * 64),
            both.replace("# comment", "# other"),
            "# comment\n" + self.SECOND + self.FIRST,
            "# comment\n" + self.FIRST,
            self.FIRST + both,
            "",
            None,
        ):
            with self.subTest(after=after):
                self.assertEqual(self.problems(both, after), ["an existing line was edited, moved or removed"])

    def test_an_added_line_is_an_anchor(self) -> None:
        for line in ("free text\n", "# comment\n", "\n", self.SECOND.replace("2027-01-01", "2027-02-30"), self.SECOND.upper()):
            with self.subTest(line=line):
                self.assertEqual(self.problems(self.FIRST, self.FIRST + line), ["added line 1 is not an anchor"])
        self.assertEqual(self.problems(self.FIRST, self.FIRST + self.SECOND[:-1]), ["the last line has no end"])

    def test_nothing_to_compare_with_is_a_failure(self) -> None:
        self.git("init", "-q")
        self.assertEqual(len(hygiene.check_anchors_append_only(self.root, [], POLICY)), 1)


class ActionsAndPublishTest(TempTree):
    def test_actions_unpinned(self) -> None:
        self.write(".github/workflows/a.yml", f"steps:\n  - uses: actions/checkout@{SHA} # v7\n  - uses: ./.github/actions/x\n")
        self.assertEqual(hygiene.check_actions_unpinned(self.root, self.files(), POLICY), [])
        self.write(".github/workflows/b.yml", "steps:\n  - uses: actions/checkout@v7\n")
        self.assertEqual(len(hygiene.check_actions_unpinned(self.root, self.files(), POLICY)), 1)

    def test_actions_unpinned_in_composite_action(self) -> None:
        self.write(".github/actions/x/action.yml", "runs:\n  steps:\n    - uses: actions/setup-python@main\n")
        self.assertEqual(len(hygiene.check_actions_unpinned(self.root, self.files(), POLICY)), 1)

    def test_publish_permission(self) -> None:
        self.write(".github/workflows/a.yml", "permissions:\n  contents: read\n# packages: write is never used\n")
        self.assertEqual(hygiene.check_publish_permission(self.root, self.files(), POLICY), [])
        for text in ("permissions:\n  packages: write\n", "permissions:\n  id-token: write\n", "run: docker push x\n", "run: git push origin HEAD\n"):
            with self.subTest(text=text):
                self.write(".github/workflows/b.yml", text)
                self.assertEqual(len(hygiene.check_publish_permission(self.root, self.files(), POLICY)), 1)

    def test_repository_workflows_pass(self) -> None:
        files = [str(p.relative_to(ROOT)) for p in (ROOT / ".github").rglob("*.yml")]
        self.assertEqual(hygiene.check_actions_unpinned(ROOT, files, POLICY), [])
        self.assertEqual(hygiene.check_publish_permission(ROOT, files, POLICY), [])


class AdrIndexTest(TempTree):
    STATUS = "not one status, the same in the file and in one row of the index: A0002-two.md"

    def setUp(self) -> None:
        super().setUp()
        self.adrs = ("A0001-one.md", "A0002-two.md", "A0003-three.md", "A0004-four.md")
        for name in self.adrs:
            self.adr(name)
        self.index(*self.adrs)

    def adr(self, name: str, status: str = "draft") -> None:
        self.write(f"documentation/adr/{name}", f"# {name[:5]}\n\n**Status**: {status}\n")

    def index(self, *names: str, status: str = "draft") -> None:
        rows = "\n".join(f"| [{n[:5]}]({n}) | t | {status} |" for n in names)
        self.write("documentation/adr/index.md", f"| ADR | Title | Status |\n|---|---|---|\n{rows}\n")

    def problems(self) -> list[str]:
        return hygiene.check_adr_index(self.root, self.files(), POLICY)

    def test_complete_index_passes(self) -> None:
        self.assertEqual(self.problems(), [])

    def test_addition_not_indexed(self) -> None:
        self.adr("A0006-six.md")
        self.assertEqual(self.problems(), ["not in index: A0006-six.md"])

    def test_rename_not_indexed(self) -> None:
        (self.root / "documentation/adr/A0002-two.md").rename(self.root / "documentation/adr/A0002-renamed.md")
        self.assertEqual(len(self.problems()), 2)

    def test_deletion_still_indexed(self) -> None:
        (self.root / "documentation/adr/A0001-one.md").unlink()
        self.assertEqual(self.problems(), ["listed but missing: A0001-one.md"])

    def test_every_adr_deleted_with_the_index(self) -> None:
        shutil.rmtree(self.root / "documentation")
        self.assertEqual(self.problems(), ["documentation/adr/index.md missing"])

    def test_founding_adr_deleted_with_its_index_line(self) -> None:
        for founding in self.adrs[1:]:
            with self.subTest(founding=founding):
                (self.root / "documentation/adr" / founding).unlink()
                self.index(*(name for name in self.adrs if name != founding))
                self.assertEqual(self.problems(), [f"founding ADR missing: {founding[:5]}"])
                self.adr(founding)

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

    def test_repository_index_passes(self) -> None:
        files = [str(p.relative_to(ROOT)) for p in (ROOT / "documentation/adr").iterdir()]
        self.assertEqual(hygiene.check_adr_index(ROOT, files, POLICY), [])


class PolicyRenderTest(TempTree):
    def test_fresh_render_passes_and_stale_fails(self) -> None:
        self.write(".coderabbit.yaml", "reviews:\n  path_instructions:\n    # BEGIN policy-render\n    # END policy-render\n")
        self.assertEqual(len(hygiene.check_policy_render(self.root, [], POLICY)), 1)
        hygiene.write_policy_render(self.root, POLICY)
        self.assertEqual(hygiene.check_policy_render(self.root, [], POLICY), [])
        stale = dict(POLICY)
        stale["paths"] = {**POLICY["paths"], "code": {**POLICY["paths"]["code"], "prefixes": ["src/"]}}
        self.assertEqual(len(hygiene.check_policy_render(self.root, [], stale)), 1)

    def test_missing_markers_fail(self) -> None:
        self.write(".coderabbit.yaml", "reviews: {}\n")
        self.assertEqual(len(hygiene.check_policy_render(self.root, [], POLICY)), 1)

    def test_repository_render_is_current(self) -> None:
        self.assertEqual(hygiene.check_policy_render(ROOT, [], POLICY), [])


class PrivateFilesTest(TempTree):
    def test_private_files(self) -> None:
        # Every .env.* is private, the example file is env.example.
        bad = ["local/data/bars.parquet", "x/local/registry.jsonl", ".env", "config/.env.prod",
               ".env.example", ".env.local", "data/cvntradeag.sqlite", "cvntradeag.db", "a.sqlite-wal",
               ".governance.mk", "x/.governance.mk", ".forbidden-strings", "x/.forbidden-strings"]
        good = ["env.example", "documentation/local-files.md", "src/cvntradeag/registry.py", "localdir/x", "README.md",
                "scripts/check_forbidden_strings.sh"]
        self.assertEqual(hygiene.check_private_files(ROOT, bad, POLICY), bad)
        self.assertEqual(hygiene.check_private_files(ROOT, good, POLICY), [])

    def test_data_logs_and_registries(self) -> None:
        extensions = (
            "parquet feather arrow orc avro csv tsv xls xlsx npy npz pkl pickle h5 hdf5 duckdb "
            "zip gz zst 7z tar log jsonl ndjson"
        ).split()
        bad = [f"tests/fixtures/bars.{extension}" for extension in extensions]
        bad += ["tests/BARS.CSV", "data/notes.md", "x/batch.json", "case-1.agent.1.start.json", "x/case-1.agent.1.end.json",
                "x/case-1.agent.1.correction-2.json"]
        good = ["tests/fixtures/case.json", "src/cvntradeag/registry.py", "src/cvntradeag/data/reader.py",
                "documentation/catalog.md", "uv.lock"]
        self.assertEqual(hygiene.check_private_files(ROOT, bad, POLICY), bad)
        self.assertEqual(hygiene.check_private_files(ROOT, good, POLICY), [])

    def test_a_force_added_file_is_seen(self) -> None:
        self.write(".gitignore", "*.parquet\n")
        self.write("bars.parquet", "synthetic")
        self.write("case.json", "synthetic")
        for command in (["init", "-q"], ["add", "-A"], ["add", "-f", "bars.parquet"]):
            subprocess.run(["git", *command], cwd=self.root, check=True)
        files = hygiene.tracked_files(self.root)
        self.assertIn("case.json", files)
        self.assertEqual(hygiene.check_private_files(self.root, files, POLICY), ["bars.parquet"])


def _runs(*command: str) -> bool:
    try:
        return subprocess.run(command, capture_output=True).returncode == 0
    except OSError:
        return False


@unittest.skipUnless(_runs("detect-secrets", "--version") and shutil.which("detect-secrets-hook"), "detect-secrets not installed")
class SecretsScanTest(TempTree):
    def baseline(self) -> None:
        out = subprocess.run(["detect-secrets", "scan"], cwd=self.root, capture_output=True, text=True, check=True).stdout
        (self.root / ".secrets.baseline").write_text(out, encoding="utf-8")

    def test_clean_tree_passes_and_new_secret_fails(self) -> None:
        self.write("README.md", "Nothing secret here.\n")
        self.baseline()
        self.assertEqual(hygiene.check_secrets_scan(self.root, self.files(), POLICY), [])
        fake_key = "AKIA" + "Q" * 4 + "R" * 4 + "S" * 4 + "T" * 4  # synthetic, assembled at run time
        self.write("config.txt", f"aws_access_key_id = {fake_key}\n")
        self.assertEqual(len(hygiene.check_secrets_scan(self.root, self.files(), POLICY)), 1)


if __name__ == "__main__":
    unittest.main()
