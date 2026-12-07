#!/usr/bin/env python3
#
# Copyright (C) 2026 Sikt
#
# This file is part of Network Administration Visualized (NAV).
#
# NAV is free software: you can redistribute it and/or modify it under the
# terms of the GNU General Public License version 3 as published by the Free
# Software Foundation.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
# You should have received a copy of the GNU General Public License along with
# NAV. If not, see <http://www.gnu.org/licenses/>.
#
"""
List the screenshots in NAV's documentation, oldest first.

Screenshots go stale whenever the user interface changes, and nothing tells
us when that happens. The guide to writing NAV documentation asks for every
screenshot to be marked with the ``screenshot`` class, which lets this tool
find them. For each page that shows a screenshot, it prints the page and line
number, a date, and the image file. The date is when the image file was last
changed in git, which is roughly when the screenshot was taken.

The output has the "file:line:" format of grep, so that editors can open each
directive directly, e.g. from Emacs' M-x grep.

With --unmarked, it lists the other images instead, to check for screenshots
that lack the class.
"""

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

SCREENSHOT_CLASS = "screenshot"

# Image and figure directives, including image substitutions such as
# ".. |icon| image:: icon.png". Directive names are case-insensitive in rst.
DIRECTIVE_PATTERN = re.compile(
    r"^(?P<indent>\s*)\.\.\s+(?:\|[^|]+\|\s+)?(?i:image|figure)::\s*(?P<path>\S*)"
)
# Anything that looks like an image directive, to warn about any the
# parser can't handle
LOOSE_DIRECTIVE_PATTERN = re.compile(r"(?i)\b(?:image|figure)::")
OPTION_PATTERN = re.compile(r"^\s+:(?P<name>[^:]+):\s*(?P<value>.*)$")
# Directives whose content is literal text, not rst
LITERAL_DIRECTIVE_PATTERN = re.compile(
    r"^\.\.\s+(?i:code-block|code|sourcecode|parsed-literal)::"
)
# Explicit markup that isn't a comment: directives, targets, substitution
# definitions, footnotes and citations
EXPLICIT_MARKUP_PATTERN = re.compile(r"^\.\.\s+(?:[\w:.-]+::|_|\||\[)")


@dataclass
class Image:
    """An image file, and the directives that show it"""

    path: Path
    uses: list[tuple[Path, int]] = field(default_factory=list)
    is_screenshot: bool = False


def main() -> None:
    args = parse_args()
    repo = find_repository_root()
    images = find_images(repo / "doc", repo)
    wanted = [image for image in images if image.is_screenshot != args.unmarked]
    dated = [(last_changed(image.path, repo), image) for image in wanted]
    for date, image in sorted(dated, key=lambda item: (item[0], item[1].path)):
        image_path = relative_to_cwd(repo / image.path)
        for page, line_number in image.uses:
            print(f"{relative_to_cwd(repo / page)}:{line_number}: {date}  {image_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument(
        "--unmarked",
        action="store_true",
        help=f"list the images that are not marked with the {SCREENSHOT_CLASS!r} "
        "class instead",
    )
    return parser.parse_args()


def find_repository_root() -> Path:
    """Returns the root of the repository this script is in.

    The script lists that repository's screenshots, whichever directory it is
    run from.
    """
    output = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=Path(__file__).resolve().parent,
        capture_output=True,
        text=True,
        check=True,
    )
    return Path(output.stdout.strip())


def find_images(docdir: Path, repo: Path) -> list[Image]:
    """Finds the image files shown by the documentation's .rst files"""
    images: dict[Path, Image] = {}
    for page in sorted(docdir.rglob("*.rst")):
        if "_build" in page.relative_to(docdir).parts:
            continue
        for line_number, image_path, classes in find_directives(page):
            if "://" in image_path:
                continue  # Remote images aren't in git
            path = resolve_image_path(image_path, page, docdir).relative_to(repo)
            image = images.setdefault(path, Image(path))
            image.uses.append((page.relative_to(repo), line_number))
            # An image counts as a screenshot if any page marks it as one
            image.is_screenshot |= SCREENSHOT_CLASS in classes
    return list(images.values())


def find_directives(page: Path) -> Iterator[tuple[int, str, list[str]]]:
    """Yields the line number, image path and classes of each image directive.

    Warns about lines that look like image directives, but can't be parsed.
    """
    lines = page.read_text(encoding="utf-8").splitlines()
    skipped = find_unparsed_lines(lines)
    for index, line in enumerate(lines):
        if index in skipped:
            continue
        match = DIRECTIVE_PATTERN.match(line)
        path, following = get_directive_path(match, lines[index + 1 :])
        if not path:
            if LOOSE_DIRECTIVE_PATTERN.search(line):
                warning = f"{relative_to_cwd(page)}:{index + 1}: can't parse this image"
                print(warning, file=sys.stderr)
            continue
        options = get_options(following, len(match.group("indent")))
        yield index + 1, path, options.get("class", "").split()


def find_unparsed_lines(lines: list[str]) -> set[int]:
    """Returns the indexes of the lines that rst doesn't parse as markup.

    These are the lines in literal blocks, code blocks and comments. Examples
    of image directives, such as in the writing guide, are in such blocks.
    """
    unparsed = set()
    for index, line in enumerate(lines):
        if index not in unparsed and starts_unparsed_block(line):
            unparsed.update(get_block_body(lines, index))
    return unparsed


def starts_unparsed_block(line: str) -> bool:
    """Returns True if a line starts a literal block, code block or comment"""
    stripped = line.strip()
    if LITERAL_DIRECTIVE_PATTERN.match(stripped):
        return True
    if stripped.startswith(".."):
        is_comment = stripped == ".." or not EXPLICIT_MARKUP_PATTERN.match(stripped)
        return is_comment
    # A paragraph ending in "::" introduces a literal block
    return stripped.endswith("::")


def get_block_body(lines: list[str], start: int) -> list[int]:
    """Returns the indexes of the indented lines that belong to a block.

    The body is indented more than the line that starts the block. It ends at
    the first line that is indented less than the body's first line. For a
    list item like "#. Run this::", that is less than the item's text, and
    not just less than the item's marker.
    """
    start_indent = get_indent(lines[start])
    body_indent = None
    body = []
    for index in range(start + 1, len(lines)):
        line = lines[index]
        if not line.strip():
            body.append(index)
            continue
        indent = get_indent(line)
        if body_indent is None:
            if indent <= start_indent:
                break
            body_indent = indent
        if indent < body_indent:
            break
        body.append(index)
    return body


def get_indent(line: str) -> int:
    """Returns a line's indentation, with tabs expanded the way docutils does"""
    expanded = line.expandtabs()
    return len(expanded) - len(expanded.lstrip())


def get_directive_path(
    match: re.Match | None, following_lines: list[str]
) -> tuple[str, list[str]]:
    """Returns a directive's image path, and the lines that follow it.

    The path is usually on the directive's own line, but can also be on the
    next one. The path is empty if the line isn't an image directive.
    """
    if not match:
        return "", following_lines
    path = match.group("path")
    if not path and following_lines and not OPTION_PATTERN.match(following_lines[0]):
        return following_lines[0].strip(), following_lines[1:]
    return path, following_lines


def get_options(following_lines: list[str], directive_indent: int) -> dict[str, str]:
    """Returns the options that follow a directive, up to the first non-option"""
    options = {}
    for line in following_lines:
        match = OPTION_PATTERN.match(line)
        if not match or get_indent(line) <= directive_indent:
            break
        options[match.group("name")] = match.group("value")
    return options


def resolve_image_path(image_path: str, page: Path, docdir: Path) -> Path:
    """Resolves the path of a local image the way Sphinx does.

    Paths starting with a slash are relative to the documentation root, other
    paths are relative to the page that uses the image. Wildcard paths, such
    as "image.*", are not resolved.
    """
    if image_path.startswith("/"):
        return Path(os.path.normpath(docdir / image_path.lstrip("/")))
    return Path(os.path.normpath(page.parent / image_path))


def last_changed(path: Path, repo: Path) -> str:
    """Returns the date a file was last added or changed in git.

    Renames are not counted, since moving an image doesn't make it newer.
    The author date is used, since rebasing resets the commit date.
    """
    if not (repo / path).exists():
        return "missing"
    output = subprocess.run(
        [
            "git",
            "log",
            "--follow",
            "--diff-filter=AM",
            "-1",
            "--format=%as",
            "--",
            str(path),
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        check=True,
    )
    return output.stdout.strip() or "uncommitted"


def relative_to_cwd(path: Path) -> str:
    """Returns an absolute path relative to the current directory.

    Editors resolve the paths in grep output from the directory the command
    was run in, which may be below the repository root.
    """
    return os.path.relpath(path)


if __name__ == "__main__":
    main()
