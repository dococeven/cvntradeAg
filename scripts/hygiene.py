#!/usr/bin/env python3
"""Repository hygiene checks of the `repo-hygiene` job. Standard library only.

Each subcommand is one rule and prints `rule=<id> result=pass|fail`:

  actions-unpinned        every third-party `uses:` is a 40-hex commit SHA
  publish-permission      no `packages: write`, `id-token: write` or publish/push step
  adr-index               the ADR files equal the set listed in documentation/adr/index.md, with the same
                          status, and the founding ones (A0002 to A0004) are present
  policy-render           .coderabbit.yaml policy block matches policy.toml (--write regenerates)
  secrets-scan            detect-secrets against .secrets.baseline, on every tracked file
  anchors-append-only     anchors/anchors.txt only grows, by well-formed lines, since the first parent of HEAD: the
                          base branch for the merge commit of a PR, the previous state after a squash merge
  private-files [FILE..]  no private, data, log, registry or database file (tracked, or the given files)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tomllib
from datetime import date
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
POLICY_REL = ".github/guardrails/policy.toml"
CODERABBIT_REL = ".coderabbit.yaml"
ADR_DIR_REL = "documentation/adr"
BEGIN = "# BEGIN policy-render"
END = "# END policy-render"

Policy = dict[str, Any]
Check = Callable[[Path, list[str], Policy], list[str]]


def load_policy(root: Path) -> Policy:
    with (root / POLICY_REL).open("rb") as handle:
        return tomllib.load(handle)


def tracked_files(root: Path) -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, capture_output=True, text=True, check=True
    ).stdout
    return [p for p in out.split("\0") if p]


def _workflow_files(files: list[str]) -> list[str]:
    pattern = re.compile(r"^\.github/(workflows/[^/]+|actions/.+/action)\.ya?ml$")
    return [f for f in files if pattern.match(f)]


def _code_lines(text: str) -> list[tuple[int, str]]:
    return [(n, line) for n, line in enumerate(text.splitlines(), 1) if not line.lstrip().startswith("#")]


# ---------------------------------------------------------------------------
# Checks: each returns a list of problems (empty when the rule passes)
# ---------------------------------------------------------------------------

USES = re.compile(r"^\s*-?\s*uses:\s*['\"]?([^'\"\s#]+)")
SHA_REF = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")
DOCKER_REF = re.compile(r"^docker://[^@\s]+@sha256:[0-9a-f]{64}$")


def check_actions_unpinned(root: Path, files: list[str], policy: Policy) -> list[str]:
    problems = []
    for rel in _workflow_files(files):
        for n, line in _code_lines((root / rel).read_text(encoding="utf-8")):
            match = USES.match(line)
            if not match:
                continue
            ref = match.group(1)
            if ref.startswith("./") or SHA_REF.match(ref) or DOCKER_REF.match(ref):
                continue
            problems.append(f"{rel}:{n}: {ref}")
    return problems


def check_publish_permission(root: Path, files: list[str], policy: Policy) -> list[str]:
    patterns = [re.compile(p) for p in policy["hygiene"]["publish_patterns"]]
    problems = []
    for rel in _workflow_files(files):
        for n, line in _code_lines((root / rel).read_text(encoding="utf-8")):
            if any(p.search(line) for p in patterns):
                problems.append(f"{rel}:{n}: {line.strip()[:80]}")
    return problems


ADR_FILE = re.compile(r"^A[0-9]{4}[^/]*\.md$")
# A file name anywhere in the page, whatever the link around it; `](` ends the label of a link.
ADR_NAME = re.compile(r"A[0-9]{4}(?:(?!\]\()[^)/\s])*\.md")
ADR_ID = re.compile(r"A[0-9]{4}")
ADR_ROW = re.compile(r"\| \[(A[0-9]{4})\]\((\1[^)/\s]*\.md)\) \| [^|]+ \| (draft|active)(?:, amended [^|]*)? \|")
ADR_STATUS = re.compile(r"^[^\w\n]*Status[^\w\n]*:.*$", re.MULTILINE)
FOUNDING_ADRS = ("A0002", "A0003", "A0004")  # plan of CVN-N018-EA-S03, §3.6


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


def render_policy_block(policy: Policy, indent: str = "    ") -> str:
    """The generated path_instructions entries of .coderabbit.yaml."""
    paths = policy["paths"]
    by_glob: dict[str, list[str]] = {}
    for name in ("code", "sensitive"):
        category = paths[name]
        globs = [p + "**" for p in category.get("prefixes", [])] + list(category.get("files", []))
        if category.get("containers", False):
            globs += list(paths["container_globs"])
        for glob in globs:
            by_glob.setdefault(glob, [])
            if name not in by_glob[glob]:
                by_glob[glob].append(name)
    lines = [f"{indent}{BEGIN}: generated from {POLICY_REL} by `make policy-render`; do not edit"]
    for glob, names in by_glob.items():
        text = " ".join(paths[n]["review_instructions"].strip() for n in names)
        text = f"[{', '.join(names)}] " + text
        lines.append(f"{indent}- path: {json.dumps(glob)}")
        lines.append(f"{indent}  instructions: {json.dumps(text, ensure_ascii=False)}")
    lines.append(f"{indent}{END}")
    return "\n".join(lines) + "\n"


def _split_coderabbit(text: str) -> tuple[str, str, str] | None:
    begin = re.search(rf"^[ \t]*{re.escape(BEGIN)}.*\n", text, re.MULTILINE)
    end = re.search(rf"^[ \t]*{re.escape(END)}[^\n]*\n", text, re.MULTILINE)
    if not begin or not end or end.start() < begin.start():
        return None
    return text[: begin.start()], text[begin.start() : end.end()], text[end.end() :]


def check_policy_render(root: Path, files: list[str], policy: Policy) -> list[str]:
    path = root / CODERABBIT_REL
    if not path.exists():
        return [f"{CODERABBIT_REL} missing"]
    parts = _split_coderabbit(path.read_text(encoding="utf-8"))
    if parts is None:
        return [f"{CODERABBIT_REL} has no policy-render markers"]
    if parts[1] != render_policy_block(policy):
        return [f"{CODERABBIT_REL} policy block differs from {POLICY_REL}: run `make policy-render`"]
    return []


def write_policy_render(root: Path, policy: Policy) -> None:
    path = root / CODERABBIT_REL
    parts = _split_coderabbit(path.read_text(encoding="utf-8"))
    if parts is None:
        raise SystemExit(f"{CODERABBIT_REL} has no policy-render markers")
    path.write_text(parts[0] + render_policy_block(policy) + parts[2], encoding="utf-8")


def check_secrets_scan(root: Path, files: list[str], policy: Policy) -> list[str]:
    hook = shutil.which("detect-secrets-hook")
    if hook is None:
        return ["detect-secrets-hook not installed (tool_missing)"]
    candidates = [f for f in files if f != ".secrets.baseline" and (root / f).is_file()]
    if not candidates:
        return []
    result = subprocess.run(
        [hook, "--baseline", ".secrets.baseline", *candidates], cwd=root, capture_output=True, text=True
    )
    if result.returncode != 0:
        return ["detect-secrets reported findings or an outdated baseline:\n" + (result.stdout + result.stderr).strip()]
    return []


def check_private_files(root: Path, files: list[str], policy: Policy) -> list[str]:
    patterns = [re.compile(p) for p in policy["hygiene"]["private_file_patterns"]]
    return [f for f in files if any(p.search(f) for p in patterns)]


ANCHORS_REL = "anchors/anchors.txt"
# The judge has its own copy of this format (src/cvntradeag/anchors.py): scripts import nothing from src/.
ANCHOR = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}) [a-z0-9][a-z0-9-]{0,62} (?:charter|registry) sha256:[0-9a-f]{64}")


def _is_anchor(line: str) -> bool:
    match = ANCHOR.fullmatch(line)
    try:
        return match is not None and bool(date.fromisoformat(match[1]))
    except ValueError:
        return False


def check_anchors_append_only(root: Path, files: list[str], policy: Policy) -> list[str]:
    shown = subprocess.run(["git", "show", f"HEAD^1:{ANCHORS_REL}"], cwd=root, capture_output=True)
    if shown.returncode != 0:
        return ["the previous version cannot be read: nothing was compared"]
    path = root / ANCHORS_REL
    current = path.read_bytes() if path.is_file() else b""
    if not current.startswith(shown.stdout):
        return ["an existing line was edited, moved or removed"]
    added = current[len(shown.stdout) :].decode("utf-8", errors="replace")
    if added and not (added.endswith("\n") and shown.stdout.endswith(b"\n")):
        return ["the last line has no end"]
    return [f"added line {n} is not an anchor" for n, line in enumerate(added.split("\n")[:-1], 1) if not _is_anchor(line)]


CHECKS: dict[str, tuple[str, Check]] = {
    "actions-unpinned": ("actions_unpinned", check_actions_unpinned),
    "publish-permission": ("publish_permission", check_publish_permission),
    "adr-index": ("adr_index", check_adr_index),
    "policy-render": ("policy_render_stale", check_policy_render),
    "secrets-scan": ("secrets_scan", check_secrets_scan),
    "anchors-append-only": ("anchors_append_only", check_anchors_append_only),
    "private-files": ("private_files", check_private_files),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Repository hygiene checks")
    parser.add_argument("check", choices=sorted(CHECKS))
    parser.add_argument("files", nargs="*", help="files to check instead of the tracked files")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--write", action="store_true", help="policy-render: regenerate the block")
    args = parser.parse_intermixed_args(argv)
    policy = load_policy(args.root)
    rule, check = CHECKS[args.check]
    if args.check == "policy-render" and args.write:
        write_policy_render(args.root, policy)
        print(f"rule={rule} result=written")
        return 0
    files = args.files or tracked_files(args.root)
    problems = check(args.root, files, policy)
    for problem in problems:
        print(f"::error title={rule}::{problem}")
    print(f"rule={rule} result={'fail' if problems else 'pass'} problems={len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
