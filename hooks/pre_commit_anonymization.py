#!/usr/bin/env python3
# Version : v1.1 | 2026-06-12 | 19-05-00
"""Pre-commit hook: blocks any commit whose staged content contains a term
from an EXTERNAL blocklist.

Why external: the blocklist names exactly what must stay private, so the list
itself must never be publishable — it lives outside the repository and the hook
refuses to run blind if it is missing (lesson #1: hooks beat discipline).

Setup (once per clone):
    git config --local anonymization.blocklist /path/to/blocklist.txt
    cp hooks/pre_commit_anonymization.py .git/hooks/  (or call it from a sh wrapper)

Blocklist format: one term per line, '#' comments and blank lines ignored,
matching is case-insensitive and literal.
"""
import os
import subprocess
import sys


def fail(message):
    print("COMMIT BLOCKED — " + message)
    sys.exit(1)


def read_blocklist():
    """Read the external blocklist path from git config, then its terms."""
    try:
        path = subprocess.check_output(
            ["git", "config", "--get", "anonymization.blocklist"],
            text=True).strip()
    except subprocess.CalledProcessError:
        fail("no blocklist configured "
             "(git config --local anonymization.blocklist <path>) — "
             "refusing to commit blind")
    if not os.path.exists(path):
        fail("blocklist file not found: " + path)
    terms = []
    with open(path, encoding="utf-8-sig") as stream:
        for line in stream:
            line = line.strip()
            if line and not line.startswith("#"):
                terms.append(line.lower())
    if not terms:
        fail("blocklist is empty — refusing to commit blind")
    return terms


def staged_files():
    """List staged files (added/copied/modified)."""
    output = subprocess.check_output(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        text=True)
    return [f for f in output.splitlines() if f.strip()]


def main():
    terms = read_blocklist()
    violations = []
    for file_path in staged_files():
        content = subprocess.check_output(
            ["git", "show", ":" + file_path],
            text=True, errors="replace").lower()
        for term in terms:
            if term in content:
                violations.append((file_path, term))
    if violations:
        for file_path, term in violations:
            print("COMMIT BLOCKED — blocklisted term %r found in %s"
                  % (term, file_path))
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
