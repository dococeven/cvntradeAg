"""The bootstrap evaluator still judges a PR (plan of ``CVN-N018-EA-S02``, §3.6).

A synthetic PR is built on the bootstrap squash commit, in a temporary clone. The
evaluator and policy extracted from that commit judge it, through the gate's own
extraction and arguments. The tests read that evaluation (outcome, exit code, rules),
never the gate's exit code, which turns every error into 1.
"""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from scripts import guardrails_gate
from scripts.tests import test_rules as rules
from scripts.tests.test_gate import StubRepo, git

ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP = "a81f7a60026517d1b3718a9173d53985971c03d6"  # pragma: allowlist secret (a public commit id)


class Compatibility:
    """The two assertions, shared by the real evaluator and by the negative controls."""

    def assert_compliant(self, evaluation: guardrails_gate.Evaluation) -> None:
        results = [(rule, result) for rule, result, _ in evaluation.results()]
        self.assertEqual((evaluation.outcome, evaluation.exit_code), ("PASS", 0), evaluation)
        self.assertEqual(results, [(f"G{n}", "pass") for n in range(1, 7)])

    def assert_refused_by(self, evaluation: guardrails_gate.Evaluation, rule: str) -> None:
        failed = [name for name, result, _ in evaluation.results() if result == "fail"]
        self.assertEqual((evaluation.outcome, evaluation.exit_code), ("FAIL", 1), evaluation)
        self.assertIn(rule, failed)

    def evaluate(self, repo: Path, base: str, head: str, body: str = "", timeout: float = 60):
        env = {**os.environ, "PR_TITLE": f"feat({rules.STORY}): x", "PR_BODY": body, "PR_LABELS": "[]",
               "BASE_SHA": base, "HEAD_SHA": head}
        with tempfile.TemporaryDirectory() as workdir:
            return guardrails_gate.run_evaluation("applicable", base, repo, env, Path(workdir), timeout)


class BootstrapEvaluatorTest(Compatibility, unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.repo = Path(folder.name) / "repo"
        # Fails, and is never skipped, when the history does not hold the bootstrap commit.
        git(ROOT, "clone", "-q", "--no-checkout", str(ROOT), str(cls.repo))
        git(cls.repo, "checkout", "-q", "-b", "synthetic", BOOTSTRAP)
        cls.write("src/cvntradeag/x.py", "VALUE = 1\n")
        cls.write(rules.PLAN, rules.dossier("Plan text"))
        cls.write(rules.PR_DOSSIER, rules.dossier("PR review text", "## Verdict\n\n**Verdict**:\n"))
        cls.reviewed = cls.commit("change")
        cls.write(rules.PR_DOSSIER, rules.dossier("PR review text"))
        cls.head = cls.commit("verdict")

    @classmethod
    def write(cls, rel: str, text: str) -> None:
        (cls.repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (cls.repo / rel).write_text(text, encoding="utf-8")

    @classmethod
    def commit(cls, message: str) -> str:
        git(cls.repo, "add", "-A")
        git(cls.repo, "commit", "-q", "-m", message)
        return git(cls.repo, "rev-parse", "HEAD")

    def test_compliant_pr(self) -> None:
        block = rules.evidence(
            reviewed_base_sha=f'"{BOOTSTRAP}"',
            reviewed_head_sha=f'"{self.reviewed}"',
            dossier_sha256=f'"{rules.digest(rules.dossier("PR review text"))}"',
        )
        self.assert_compliant(self.evaluate(self.repo, BOOTSTRAP, self.head, rules.body(block)))

    def test_same_pr_without_evidence(self) -> None:
        self.assert_refused_by(self.evaluate(self.repo, BOOTSTRAP, self.head, rules.body("")), "G5")


class NegativeControlTest(Compatibility, StubRepo):
    """An evaluator that cannot judge is an ERROR, which both assertions reject."""

    def assert_rejected(self, evaluation: guardrails_gate.Evaluation) -> None:
        self.assertEqual(evaluation.outcome, "ERROR")
        for check in (lambda: self.assert_compliant(evaluation), lambda: self.assert_refused_by(evaluation, "G5")):
            with self.assertRaises(AssertionError):
                check()

    def test_incompatible_interface(self) -> None:
        base = self.commit_stub("other-interface", "pass")
        evaluator = self.dir / "scripts/guardrails.py"
        evaluator.write_text(
            "import argparse\nparser = argparse.ArgumentParser()\n"
            "parser.add_argument('--rules', required=True)\nparser.parse_args()\n",
            encoding="utf-8",
        )
        self.git("commit", "-q", "-a", "-m", "another interface")
        self.assert_rejected(self.evaluate(self.dir, self.git("rev-parse", "HEAD"), base))

    def test_missing_evaluator(self) -> None:
        base = self.commit_stub("missing", "pass", evaluator=False)
        self.assert_rejected(self.evaluate(self.dir, base, base))

    def test_interrupted_evaluator(self) -> None:
        base = self.commit_stub("slow", "sleep")
        self.assert_rejected(self.evaluate(self.dir, base, base, timeout=1))


if __name__ == "__main__":
    unittest.main()
