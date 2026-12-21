#!/usr/bin/env python3
"""
Portfolio consistency checker.

Validates that README.md and index.html agree on the PR contribution list
(same set of GitHub pull request URLs).

Exits with a non-zero code and prints a report if any conflicts are found.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
README = ROOT / "README.md"
INDEX = ROOT / "index.html"

ERRORS: list[str] = []
WARNINGS: list[str] = []


def err(msg: str) -> None:
    ERRORS.append(f"  ERROR: {msg}")


def warn(msg: str) -> None:
    WARNINGS.append(f"  WARN:  {msg}")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def extract_pr_urls(text: str) -> set[str]:
    """Return all unique github.com/.../pull/N URLs found in text."""
    return set(re.findall(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/\d+", text))


# ---------------------------------------------------------------------------
# 1. PR list consistency
# ---------------------------------------------------------------------------

def check_prs(readme: str, index: str) -> None:
    readme_prs = extract_pr_urls(readme)
    index_prs = extract_pr_urls(index)

    only_readme = readme_prs - index_prs
    only_index = index_prs - readme_prs

    for url in sorted(only_readme):
        err(f"PR in README.md but missing from index.html: {url}")

    for url in sorted(only_index):
        err(f"PR in index.html but missing from README.md: {url}")

    if not only_readme and not only_index:
        print(f"  OK: PR lists match ({len(readme_prs)} PRs in both files)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    if not README.exists():
        print(f"ERROR: {README} not found", file=sys.stderr)
        return 1
    if not INDEX.exists():
        print(f"ERROR: {INDEX} not found", file=sys.stderr)
        return 1

    readme = README.read_text(encoding="utf-8")
    index = INDEX.read_text(encoding="utf-8")

    print("=== PR List ===")
    check_prs(readme, index)

    if WARNINGS:
        print("\n=== Warnings ===")
        for w in WARNINGS:
            print(w)

    if ERRORS:
        print("\n=== Failures ===")
        for e in ERRORS:
            print(e)
        print(f"\nFAILED: {len(ERRORS)} error(s). README.md and index.html are out of sync.")
        return 1

    print("\nPASSED: README.md and index.html are consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
