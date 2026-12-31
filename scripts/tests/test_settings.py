"""Claude Code deny rules and the setup record (plan of ``CVN-N018-EA-S01``, §7).

Claude Code matches rules itself; these static tests model its documented behaviour
(https://code.claude.com/docs/en/permissions, checked 2026-12-23): ``*`` matches any
text including spaces, the rule matches the whole subcommand, and a compound command
is split on ``&&``, ``||``, ``;``, ``|``, ``|&``, ``&`` and newlines, a deny rule
applying when any subcommand matches. The live check in Claude Code is T16.
"""

from __future__ import annotations

import fnmatch
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))
DENY = SETTINGS["permissions"]["deny"]


def rules(tool: str) -> list[str]:
    prefix = f"{tool}("
    return [r[len(prefix):-1] for r in DENY if r.startswith(prefix) and r.endswith(")")]


def read_denied(path: str) -> bool:
    return any(fnmatch.fnmatchcase(f"./{path}", pattern) for pattern in rules("Read"))


SEPARATORS = re.compile(r"\|&|&&|\|\||;|\||&|\n")


def bash_denied(command: str) -> bool:
    subcommands = [part.strip() for part in SEPARATORS.split(command) if part.strip()]
    return any(fnmatch.fnmatchcase(sub, pattern) for sub in subcommands for pattern in rules("Bash"))


class EnvReadRulesTest(unittest.TestCase):
    """T12."""

    def test_rules_present(self) -> None:
        self.assertIn("Read(./.env)", DENY)
        self.assertIn("Read(./.env.*)", DENY)

    def test_env_files_denied(self) -> None:
        for path in (".env", ".env.local", ".env.production", ".env.test.local", ".env.example"):
            with self.subTest(path=path):
                self.assertTrue(read_denied(path))

    def test_example_file_allowed(self) -> None:
        self.assertFalse(read_denied("env.example"))
        self.assertTrue((ROOT / "env.example").is_file())
        self.assertFalse((ROOT / ".env.example").exists())


class HiddenRecordsRulesTest(unittest.TestCase):
    """The records of the hidden run, wherever the owner puts them (plan of ``CVN-N018-EF-S02``, §3.3)."""

    def test_rules(self) -> None:
        self.assertIn("Read(//**/m0-hidden/**)", DENY)  # "//" starts at the root of the file system
        for command in ("ls /example/m0-hidden", "cat /example/m0-hidden/hidden-1/batch.json",
                        "make m0 ARGS=\"run --cases /example/batch --root /example/m0-hidden --key /example/key\""):
            with self.subTest(command=command):
                self.assertTrue(bash_denied(command))
        self.assertFalse(bash_denied("make m0 ARGS=\"score --help\""))


class RegistryRulesTest(unittest.TestCase):
    """The campaigns (A0002 invariants 2 and 4). Their root is a constant of ``src/cvntradeag/registry.py``."""

    def test_rules(self) -> None:
        self.assertIn("Read(~/.cvntradeag/**)", DENY)
        self.assertIn("Edit(~/.cvntradeag/**)", DENY)
        self.assertTrue(bash_denied("cat ~/.cvntradeag/campaigns/dry-run/registry.sqlite"))
        self.assertFalse(bash_denied("uv run --locked mypy --strict src tests"))


class PushRulesTest(unittest.TestCase):
    """T13."""

    def test_pushes_to_main_denied(self) -> None:
        for command in ("git push origin main", "git push -f origin main", "git push origin HEAD:main",
                        "git push origin x:main", "git push --force-with-lease origin main",
                        # any remote, any position, several refspecs
                        "git push upstream main", "git push origin feature main", "git push origin main --force",
                        "git push upstream feature main --tags", "git push origin +main", "git push origin +x:main",
                        "git push origin HEAD:refs/heads/main", "git push -u upstream feature:main",
                        "echo ok && git push upstream main"):
            with self.subTest(command=command):
                self.assertTrue(bash_denied(command))

    def test_branch_push_followed_by_main_allowed(self) -> None:
        for command in ("git push -u origin chore/x && gh pr create --base main",
                        "git push -u origin chore/cvn-n018-ea-s01-bootstrap",
                        "git push origin chore/main-fix", "git push origin main-fix",
                        "git push -u upstream chore/x; gh pr create --base main --title x"):
            with self.subTest(command=command):
                self.assertFalse(bash_denied(command))

    def test_merge_and_ruleset_calls_denied(self) -> None:
        for command in ("gh pr merge 7 --squash", "gh pr merge 7 --admin", "gh api repos/x/y/rulesets",
                        "gh api repos/x/y/branches/main/protection", "gh ruleset list"):
            with self.subTest(command=command):
                self.assertTrue(bash_denied(command))


class SetupRecordTest(unittest.TestCase):
    """T22: the target configuration provides the pre-change capture."""

    def test_capture_table(self) -> None:
        text = (ROOT / "documentation/process/GITHUB_SETUP.md").read_text(encoding="utf-8")
        self.assertIn("| Setting | Before | Target | Observed |", text)
        for row in ("Rulesets on this repository", "Merge methods", "Actions workflow permissions", "Dependabot",
                    "Secret scanning, push protection", "CodeRabbit"):
            with self.subTest(row=row):
                self.assertRegex(text, re.compile(r"^\| " + re.escape(row), re.MULTILINE))
        self.assertIn("**disable** the `main` ruleset", text)
        self.assertIn("Capture before any change", text)


if __name__ == "__main__":
    unittest.main()
