"""Check the links and characters in this repository's files.

Run from anywhere. It needs Python 3.9 or later, no packages, and no network:

    python3 scripts/check_docs.py

It reports relative links and #anchors in Markdown files that do not resolve, and
hidden or bidirectional Unicode characters in any text file.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urldefrag

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".mypy_cache", ".ruff_cache", ".venv", "__pycache__", "node_modules"}
# Links in the pull request template start with this, so that they work in pull
# request descriptions. They point to the root of the repository.
PR_LINK_PREFIX = "../blob/HEAD/"

HIDDEN = re.compile(
    "[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]"
)
FENCE = re.compile(r"^\s*(```+|~~~+)")
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
INLINE_CODE = re.compile(r"`[^`\n]*`")
LINK = re.compile(r"\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REFERENCE = re.compile(r"^\s*\[[^\]]+\]:\s*<?(\S+?)>?\s*$", re.MULTILINE)
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
SCHEME = re.compile(r"[a-z][a-z0-9+.-]*:", re.IGNORECASE)


def without_code(text: str) -> str:
    """Blank out fenced code blocks and comments, keeping line numbers the same."""
    text = COMMENT.sub(lambda m: "\n" * m.group().count("\n"), text)
    lines, fence = [], None
    for line in text.splitlines():
        match = FENCE.match(line)
        if fence is None and match:
            fence = match.group(1)
            lines.append("")
        elif fence is not None:
            if match and match.group(1).startswith(fence):
                fence = None
            lines.append("")
        else:
            lines.append(line)
    return "\n".join(lines)


def anchors(path: Path) -> set[str]:
    """Return the heading anchors GitHub generates for a Markdown file."""
    found: set[str] = set()
    counts: dict[str, int] = {}
    for line in without_code(path.read_text(encoding="utf-8")).splitlines():
        match = HEADING.match(line)
        if not match:
            continue
        title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", match.group(1))
        slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        seen = counts.get(slug, 0)
        counts[slug] = seen + 1
        found.add(f"{slug}-{seen}" if seen else slug)
    return found


def links(text: str) -> list[tuple[int, str]]:
    text = without_code(text)
    text = INLINE_CODE.sub(lambda m: " " * len(m.group()), text)
    matches = [*LINK.finditer(text), *REFERENCE.finditer(text)]
    return [(text.count("\n", 0, m.start(1)) + 1, m.group(1)) for m in matches]


def check_link(source: Path, target: str) -> str | None:
    """Return a problem, or None if the link resolves."""
    raw_path, fragment = urldefrag(target)
    base = source.parent
    if source.name == "PULL_REQUEST_TEMPLATE.md" and raw_path.startswith(PR_LINK_PREFIX):
        base, raw_path = ROOT, raw_path[len(PR_LINK_PREFIX) :]
    path = (base / unquote(raw_path)).resolve() if raw_path else source
    if path != ROOT and ROOT not in path.parents:
        return "points outside the repository"
    if not path.exists():
        return "file not found"
    if fragment and path.suffix == ".md" and unquote(fragment) not in anchors(path):
        return "heading not found"
    return None


def main() -> int:
    problems: list[str] = []
    files = checked = 0
    for path in sorted(ROOT.rglob("*")):
        name = path.relative_to(ROOT)
        if SKIP_DIRS & set(name.parts) or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # an image or another binary file
        files += 1
        for number, line in enumerate(text.splitlines(), 1):
            for match in HIDDEN.finditer(line):
                problems.append(f"{name}:{number}: hidden character U+{ord(match.group()):04X}")
        if path.suffix != ".md":
            continue
        for number, target in links(text):
            if SCHEME.match(target):
                continue  # http:, mailto:, and similar
            checked += 1
            problem = check_link(path, target)
            if problem:
                problems.append(f"{name}:{number}: {target} ({problem})")

    for problem in problems:
        print(problem)
    print(f"{files} files, {checked} relative links, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
