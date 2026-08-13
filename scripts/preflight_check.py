#!/usr/bin/env python3
"""
preflight_check.py — the R7-B pre-push assertion.

Fails (non-zero exit) the build if any file TRACKED BY GIT (i.e. what would
actually be pushed):
  1. exceeds 1 MB, unless it is one of the 5 explicitly exempted free-tile
     JPGs (they are ~2.4-3.1 MB each and are already public via the Gumroad
     free sampler — see cycles/013-warden.md R7-B), or
  2. matches a banned path pattern: prompts*, *.zip, a "tiles/" directory,
     gen_*, rejected/.

This is deliberately independent of .gitignore: .gitignore only stops future
`git add`, it does nothing about a file that is already tracked. This script
inspects what `git ls-files` actually reports, which is the true "what would
be pushed" answer, and is meant to be run — and shown passing — before every
`git push` on this repo.

Usage:
    python scripts/preflight_check.py
Exit code 0 = clean. Exit code 1 = violation(s) found, printed to stderr.
"""
from __future__ import annotations

import fnmatch
import subprocess
import sys
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MB

# Exempted BY EXPLICIT FILENAME — nothing else gets a size pass.
SIZE_EXEMPT = {
    "assets/free/ditsy-floral-01.jpg",
    "assets/free/ditsy-floral-10.jpg",
    "assets/free/ditsy-floral-20.jpg",
    "assets/free/ditsy-floral-30.jpg",
    "assets/free/ditsy-floral-45.jpg",
}

BANNED_PATTERNS = [
    "prompts*",
    "*.zip",
    "tiles/*",
    "*/tiles/*",
    "gen_*",
    "*/gen_*",
    "rejected/*",
    "*/rejected/*",
]


def tracked_files(repo_root: Path) -> list[str]:
    out = subprocess.run(
        ["git", "-C", str(repo_root), "ls-files"],
        capture_output=True, text=True, check=True,
    )
    return [line for line in out.stdout.splitlines() if line.strip()]


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    violations: list[str] = []

    files = tracked_files(repo_root)
    if not files:
        print("no tracked files yet (nothing staged/committed) — nothing to check")
        return 0

    for rel_path in files:
        posix_path = rel_path.replace("\\", "/")

        for pattern in BANNED_PATTERNS:
            if fnmatch.fnmatch(posix_path, pattern):
                violations.append(f"BANNED PATH: {posix_path} (matches '{pattern}')")
                break

        full = repo_root / rel_path
        if not full.exists():
            continue  # tracked-but-deleted, not our concern here
        size = full.stat().st_size
        if size > MAX_BYTES and posix_path not in SIZE_EXEMPT:
            violations.append(
                f"OVERSIZE: {posix_path} is {size:,} bytes (limit {MAX_BYTES:,}), "
                f"and is not in the 5-file exemption list"
            )

    total = sum((repo_root / f).stat().st_size for f in files if (repo_root / f).exists())

    print(f"checked {len(files)} tracked files, {total:,} bytes total ({total/1_048_576:.2f} MB)")

    if violations:
        print(f"\nFAIL — {len(violations)} violation(s):", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        return 1

    print("PASS — no oversize files, no banned paths in the tracked set.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
