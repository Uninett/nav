#!/usr/bin/env python3
"""Check that new test names follow NAV's test naming convention.

The convention is documented in the Hacker's guide:

    test_given_<state>_when_<event>_then_<subject>_should_<outcome>

Either the ``given`` or the ``when`` part may be left out, but not both.

Scans git diff for newly added tests and warns about names that do not
have this structure.

Usage:
    # Check staged changes (pre-commit)
    python checks/check_test_names.py

    # Check branch diff against master
    python checks/check_test_names.py --base master

    # Check specific files
    python checks/check_test_names.py --files tests/test_foo.py tests/test_bar.py

    # Read unified diff from stdin
    git diff HEAD --unified=0 -- tests/test_foo.py | \
        python checks/check_test_names.py --stdin
"""

import argparse
import re
import subprocess
import sys

NAMING_PATTERN = "test_given_<state>_when_<event>_then_<subject>_should_<outcome>"
OPTIONAL_PARTS_RULE = (
    "You can leave out either the given or the when part, but not both."
)
EXAMPLES = (
    "test_when_queue_is_empty_then_it_should_return_false",
    "test_given_cached_entry_when_ttl_has_passed_then_get_should_return_none",
)
# Words of a name part, each with its trailing underscore. A given or when part
# ends where ``then`` begins, and the subject ends where ``should`` begins.
# Other keywords may appear inside a part, as in ``when_value_is_given``.
_CONDITION_WORD = r"(?!then_)[a-z0-9]+_"
_SUBJECT_WORD = r"(?!should_)[a-z0-9]+_"
NAME_RE = re.compile(
    rf"^test_(?P<given>given_(?:{_CONDITION_WORD})+)?"
    rf"(?P<when>when_(?:{_CONDITION_WORD})+)?"
    rf"then_(?:{_SUBJECT_WORD})+should_[a-z0-9_]*[a-z0-9]$"
)
DOCS_URL = "https://nav.readthedocs.io/en/latest/hacking/hacking.html#test-naming"
_TEST_DEF = r"\s*(?:async\s+)?def (test_\w+)\("
TEST_DEF_RE = re.compile(r"^\+" + _TEST_DEF)
FILE_TEST_DEF_RE = re.compile(_TEST_DEF)
TEST_FILE_RE = re.compile(r"^tests/.*\.py$")

# Matches: +++ b/tests/some/path.py
DIFF_FILE_RE = re.compile(r"^\+\+\+ b/(.+)$")


def get_new_test_names_from_diff(diff: str) -> list[tuple[str, str]]:
    """Extract (filename, test_name) pairs from added lines in a diff."""
    results = []
    current_file = None

    for line in diff.splitlines():
        file_match = DIFF_FILE_RE.match(line)
        if file_match:
            path = file_match.group(1)
            current_file = path if TEST_FILE_RE.match(path) else None
            continue

        if current_file is None:
            continue

        test_match = TEST_DEF_RE.match(line)
        if test_match:
            results.append((current_file, test_match.group(1)))

    return results


def check_name(name: str) -> bool:
    """Return True if the test name follows the naming convention.

    The name must have the structure of ``NAMING_PATTERN``, with at least one of
    the ``given`` and ``when`` parts. Letter case is ignored.
    """
    match = NAME_RE.match(name.lower())
    return bool(match and (match["given"] or match["when"]))


def get_diff_staged() -> str:
    result = subprocess.run(
        ["git", "diff", "--cached", "--unified=0"],
        capture_output=True,
        text=True,
    )
    return result.stdout


def get_diff_base(base: str) -> str:
    merge_base = subprocess.run(
        ["git", "merge-base", base, "HEAD"],
        capture_output=True,
        text=True,
    )
    base_ref = merge_base.stdout.strip()
    if not base_ref:
        print(f"Could not find merge base with {base}", file=sys.stderr)
        sys.exit(2)

    result = subprocess.run(
        ["git", "diff", base_ref, "HEAD", "--unified=0"],
        capture_output=True,
        text=True,
    )
    return result.stdout


def get_diff_files(files: list[str]) -> str:
    """Read files and pretend all test defs are new (for checking specific files)."""
    lines = []
    for path in files:
        if not TEST_FILE_RE.match(path):
            continue
        lines.append(f"+++ b/{path}")
        try:
            with open(path) as f:
                for line in f:
                    stripped = line.rstrip()
                    if FILE_TEST_DEF_RE.match(stripped):
                        lines.append(f"+{stripped}")
        except FileNotFoundError:
            print(f"File not found: {path}", file=sys.stderr)
    return "\n".join(lines)


def format_plain(violations, total):
    lines = [
        f"{len(violations)} of {total} new test name(s) do not follow"
        " the naming convention:\n"
    ]
    for filepath, name in violations:
        lines.append(f"  {filepath}: {name}")
    lines.append(f"\nTest names should follow the pattern {NAMING_PATTERN}.")
    lines.append(f"{OPTIONAL_PARTS_RULE} Examples:")
    lines.extend(f"  {example}" for example in EXAMPLES)
    lines.append(f"\nSee {DOCS_URL}")
    return "\n".join(lines)


def format_markdown(violations, total):
    lines = [
        "> [!WARNING]",
        f"> **{len(violations)}** of **{total}** new test names do not follow"
        f" our [test naming convention]({DOCS_URL})",
        "",
        "| File | Test name |",
        "|------|-----------|",
    ]
    for filepath, name in violations:
        lines.append(f"| `{filepath}` | `{name}` |")
    lines.extend(
        [
            "",
            "<details>",
            "<summary>Why am I seeing this?</summary>",
            "",
            f"Test names should follow the pattern `{NAMING_PATTERN}`."
            f" {OPTIONAL_PARTS_RULE}"
            " This is a suggestion, not a blocker."
            " The check runs on new tests added in this PR.",
            "",
            "Examples:",
            *(f"- `{example}`" for example in EXAMPLES),
            "</details>",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read unified diff from stdin instead of running git.",
    )
    parser.add_argument(
        "--base",
        help="Base branch to diff against (e.g. master)."
        " If omitted, checks staged changes.",
    )
    parser.add_argument(
        "--files",
        nargs="+",
        help="Check all test names in specific files (ignores git diff).",
    )
    parser.add_argument(
        "--format",
        choices=["plain", "markdown"],
        default="plain",
        dest="output_format",
        help="Output format (default: plain).",
    )
    args = parser.parse_args()

    if args.stdin:
        diff = sys.stdin.read()
    elif args.files:
        diff = get_diff_files(args.files)
    elif args.base:
        diff = get_diff_base(args.base)
    else:
        diff = get_diff_staged()

    new_tests = get_new_test_names_from_diff(diff)

    if not new_tests:
        return

    violations = [(f, name) for f, name in new_tests if not check_name(name)]

    if not violations:
        print(f"All {len(new_tests)} new test name(s) follow the naming convention.")
        return

    formatter = format_markdown if args.output_format == "markdown" else format_plain
    print(formatter(violations, len(new_tests)))
    sys.exit(1)


if __name__ == "__main__":
    main()
