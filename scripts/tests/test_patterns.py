"""Path categories of policy.toml: the case table of the plan of ``CVN-N018-EA-S01``, §3.3."""

from __future__ import annotations

import unittest

from scripts import guardrails

POLICY = guardrails.load_policy()

# (path, code, sensitive)
CASES = [
    ("src/cvntradeag/judge/verdict.py", True, True),
    ("src/cvntradeag/__init__.py", True, True),
    ("src/cvntradeag/newpkg/x.py", True, True),
    ("src2/x.py", False, False),
    ("tests/contract/test_x.py", False, True),
    ("tests/controls/test_x.py", False, True),
    ("tests/security/test_x.py", False, False),
    ("tests/unit/test_x.py", False, False),
    ("api/openapi.yaml", False, False),
    ("deploy/chart/values.yaml", False, False),
    ("Dockerfile", True, True),
    ("deploy/Dockerfile.dev", True, True),
    ("dockerfile", True, True),
    ("Containerfile", True, True),
    ("deploy/api.Dockerfile", True, True),
    ("compose.yaml", True, True),
    ("docker-compose.yml", True, True),
    ("deploy/compose.dev.yaml", True, True),
    (".github/workflows/ci.yml", True, True),
    (".github/actions/x/action.yml", True, True),
    (".github/guardrails/policy.toml", False, True),
    (".devcontainer/devcontainer.json", False, True),
    ("scripts/guardrails.py", False, True),
    ("pyproject.toml", False, True),
    ("uv.lock", False, True),
    (".python-version", False, True),
    (".gitignore", False, True),
    ("CLAUDE.md", False, True),
    ("Makefile", False, True),
    (".claude/settings.json", False, True),
    (".claude/hooks/save-plan.sh", False, True),
    (".pre-commit-config.yaml", False, True),
    (".coderabbit.yaml", False, True),
    (".secrets.baseline", False, True),
    (".dockerignore", False, True),
    ("documentation/process/COMMITTEE_CONTEXT.md", False, True),
    ("documentation/adr/A0004-feasibility.md", True, False),
    ("documentation/needs/CVN-N018-x.md", False, False),
    ("documentation/epics/CVN-N018-EA-x.md", False, False),
    ("anchors/anchors.txt", False, False),
    ("documentation/x.md", False, False),
    ("tests/fixtures/synthetic/bars.csv", False, False),
    (".claude/skills/x/SKILL.md", False, False),
    ("xDockerfile", False, False),
    ("docs/compose.md", False, False),
    (".claude/settings.local.json", False, False),
    ("CLAUDE.md.bak", False, False),
    ("documentation/process/STORY_WORKFLOW.md", False, False),
]


class PathCategoryTest(unittest.TestCase):
    def test_case_table(self) -> None:
        for path, code, sensitive in CASES:
            with self.subTest(path=path):
                self.assertEqual(guardrails.in_category(POLICY, "code", path), code, "code")
                self.assertEqual(guardrails.in_category(POLICY, "sensitive", path), sensitive, "sensitive")

    def test_table_covers_every_prefix_and_file(self) -> None:
        paths = [case[0] for case in CASES]
        for name in ("code", "sensitive"):
            category = POLICY["paths"][name]
            for prefix in category["prefixes"]:
                with self.subTest(category=name, prefix=prefix):
                    self.assertTrue(any(p.startswith(prefix) for p in paths))
            for file in category["files"]:
                with self.subTest(category=name, file=file):
                    self.assertIn(file, paths)


if __name__ == "__main__":
    unittest.main()
