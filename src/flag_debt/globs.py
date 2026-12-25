"""Glob matching where ``*`` stays within a segment and ``**`` crosses ``/``."""

from __future__ import annotations

import re


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    """Translate a glob into a compiled regular expression.

    Args:
        pattern: Glob using ``*``, ``**`` and ``?``.

    Returns:
        A pattern that must match the whole POSIX-style path.
    """
    out: list[str] = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
            continue
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        if c == "*":
            out.append("[^/]*")
        elif c == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile("".join(out) + r"\Z")


def matches_any(path: str, patterns: list[re.Pattern[str]]) -> bool:
    """Return True when ``path`` matches any compiled glob."""
    return any(p.match(path) for p in patterns)
