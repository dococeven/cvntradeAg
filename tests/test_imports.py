"""What `src/` may import (A0006 invariant 5) and must not use (A0008 invariant 1, A0002 invariant 10)."""

import ast
import re
import subprocess
import sys
import tomllib
from importlib.metadata import packages_distributions
from pathlib import Path

import pytest

from cvntradeag import MODULES

ROOT = Path(__file__).resolve().parents[1]


def undeclared(source: Path, dependencies: list[str]) -> set[str]:
    """Imported modules that are neither standard, nor ours, nor provided by a declared distribution."""
    modules: set[str] = set()
    for path in source.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                modules |= {alias.name.partition(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                modules.add(node.module.partition(".")[0])
    declared = {re.split(r"[=\[]", requirement)[0].lower() for requirement in dependencies}
    providers = packages_distributions()
    foreign = modules - sys.stdlib_module_names - {"cvntradeag"}
    return {m for m in foreign if not declared & {d.lower() for d in providers.get(m, [])}}


def test_src_imports_only_declared_distributions(tmp_path: Path) -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert undeclared(ROOT / "src", project["dependencies"]) == set()
    (tmp_path / "x.py").write_text("import json\nimport pytest\nfrom cvntradeag import log\n", encoding="utf-8")
    assert undeclared(tmp_path, []) == {"pytest"}
    assert undeclared(tmp_path, ["pytest==9.2.0"]) == set()


@pytest.mark.parametrize(
    ("code", "rule"),
    [
        ("print()", "T201"),
        ("import logging", "TID251"),
        ("import os\n\nos.environ", "TID251"),
        ("import os\n\nos.getenv", "TID251"),
        *((f"import {module}", "TID251") for module in ("asyncio", "ftplib", "smtplib", "socket", "ssl")),
        ("import http.client", "TID251"),
        ("from urllib.request import urlopen", "TID251"),
    ],
)
def test_lint_refuses_in_src(code: str, rule: str) -> None:
    command = ["ruff", "check", "--output-format", "concise", "--stdin-filename", "src/cvntradeag/x.py", "-"]
    result = subprocess.run(command, cwd=ROOT, input=code + "\n", capture_output=True, text=True)
    assert result.returncode == 1 and rule in result.stdout


def test_each_exception_to_the_lint_rules_is_known() -> None:
    """One to the network ban, one for `logging`, and three so that no error about the data keeps its message."""
    lines = [
        (path.name, line.partition("  # noqa")[0].strip())
        for path in (ROOT / "src").rglob("*.py")
        for line in path.read_text(encoding="utf-8").splitlines()
        if "noqa" in line
    ]
    assert sorted(lines) == [
        ("client.py", "import http.client"),
        ("dry_run.py", "except Exception as error:"),
        ("log.py", "import logging"),
        ("reader.py", "except Exception:"),
        ("replay.py", "except Exception:"),
    ]


def test_agents_and_judge_do_not_meet() -> None:
    """The methods import no part of the judge; the judge imports no model client, and no method (A0002)."""

    def modules(path: Path) -> set[str]:
        nodes = list(ast.walk(ast.parse(path.read_text(encoding="utf-8"))))
        names = {alias.name for node in nodes if isinstance(node, ast.Import) for alias in node.names}
        for node in nodes:
            if isinstance(node, ast.ImportFrom):
                assert node.level == 0 and node.module, "a relative import would pass unseen"
                names |= {node.module, *(f"{node.module}.{alias.name}" for alias in node.names)}
        return {name.split(".")[1] for name in names if name.startswith("cvntradeag.")}

    source = ROOT / "src" / "cvntradeag"
    command = source / "dry_run.py"  # it runs the judge and logs its own trace: it meets no agent, and no one uses it
    outside = [path for path in source.rglob("*.py") if path.parent != source or path.stem not in MODULES]
    outside.remove(command)
    # The one exception of M1b: its invented worlds call the two pure functions of the judge, and no campaign.
    benchmark = source / "worlds.py"
    outside.remove(benchmark)
    assert modules(benchmark) == {"admission", "charter", "verdict"}
    readers = {path.relative_to(source).as_posix() for path in outside if "worlds" in modules(path)}
    assert readers == {"references.py", "contribution.py", "m1b.py"}  # neither the bench, nor a method, nor the client
    assert not any(modules(path) for folder in ("agent", "research") for path in (source / folder).rglob("*.py"))
    assert outside and not any(modules(path) & {*MODULES, "dry_run"} for path in outside)
    assert modules(command) <= {*MODULES, "log"}
    assert all(modules(source / f"{name}.py") <= set(MODULES) for name in MODULES)
