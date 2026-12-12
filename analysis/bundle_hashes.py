#!/usr/bin/env python3
"""Create a SHA-256 inventory of this checkout, including known missing inputs.

Run from a checkout with Git on PATH: python analysis/bundle_hashes.py
Only Python's standard library is used.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

# Resolve the two preregistration commits by the prefixes fixed in their records.
PREREG_COMMITS = {
    "prereg/threshold-94.md": "ccb964e7",
    "prereg/threshold-88.md": "3c8771d3",
}
SKIP_DIRS = {".git", ".hg", ".svn", "__pycache__", ".pytest_cache", ".mypy_cache"}

# These inputs/artifacts are named in the repo's analysis/pre-registration sources
# and in the paper's availability description, but are not committed in this tree.
KNOWN_MISSING = [
    ("ledger_stageA.jsonl", "Run ledger expected by the analysis scripts"),
    ("ledger_stageB.jsonl", "Run ledger expected by the analysis scripts"),
    ("trace.npz (per-run files)", "Local trace inputs used to extract threshold crossings"),
    ("analysis generator for manuscript Tables 2 to 4", "Claimed by section 10; no generator is present in this checkout"),
    ("standalone manuscript table data", "No separate table data files are present in this checkout"),
    ("paper LaTeX source (path not specified in this checkout)", "Manuscript source referenced by the paper's availability statement"),
    ("Stage A environment record (path not specified in this checkout)", "Environment record referenced by the paper's availability statement"),
]


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def sha256_and_size(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(block)
            digest.update(block)
    return size, digest.hexdigest()


def all_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for current, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        base = Path(current)
        for name in names:
            path = base / name
            if path.is_file():
                found.append(path)
    return sorted(found, key=lambda p: p.relative_to(root).as_posix().casefold())


def introduced_by(root: Path, relpath: str) -> str:
    expected = PREREG_COMMITS.get(relpath)
    if expected:
        history = git(root, "log", "--all", "--format=%H").splitlines()
        matches = [commit for commit in history if commit.startswith(expected)]
        if len(matches) != 1:
            raise RuntimeError(
                f"Expected exactly one git commit beginning {expected} for {relpath}; found {len(matches)}"
            )
        return matches[0]

    # The manifest script itself may be run before it has been committed.
    if relpath == "analysis/bundle_hashes.py":
        return "UNCOMMITTED (this manifest script)"

    history = git(
        root,
        "log",
        "--all",
        "--diff-filter=A",
        "--format=%H",
        "--",
        relpath,
    ).splitlines()
    if not history:
        raise RuntimeError(f"No introducing git commit found for {relpath} (untracked or missing history)")
    return history[-1]


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    try:
        git(root, "rev-parse", "--show-toplevel")
        records = []
        for path in all_files(root):
            relpath = path.relative_to(root).as_posix()
            size, digest = sha256_and_size(path)
            commit = introduced_by(root, relpath)
            records.append((relpath, size, digest, commit))
    except (OSError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print("# SHA-256 artifact manifest")
    print()
    print("| Path | Bytes | SHA-256 | Introduced by commit |")
    print("|---|---:|---|---|")
    for relpath, size, digest, commit in records:
        print(f"| `{relpath}` | {size} | `{digest}` | `{commit}` |")

    print()
    print("## Referenced but absent from this checkout")
    print()
    print("| Expected artifact/input | Status | Context |")
    print("|---|---|---|")
    for name, context in KNOWN_MISSING:
        print(f"| `{name}` | MISSING | {context} |")

    print()
    print("## Repository cleanup")
    print()
    print("| Path | Status | Note |")
    print("|---|---|---|")
    stray = root / "CORRECTIONS.md"
    if stray.is_dir():
        print("| `CORRECTIONS.md/` | PRESENT (directory) | Stray root directory; preserve and review separately. |")
    elif stray.exists():
        print("| `CORRECTIONS.md` | PRESENT (file) | Root item exists. |")
    else:
        print("| `CORRECTIONS.md` | ABSENT | No root item exists. |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
