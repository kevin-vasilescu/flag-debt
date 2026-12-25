"""Read-only source scanner."""

from __future__ import annotations

import os
import re
from pathlib import Path

from flag_debt.globs import glob_to_regex, matches_any
from flag_debt.models import Reference

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build",
    "__pycache__", ".venv", "venv", ".idea", ".vscode",
}
EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt",
    ".go", ".rb", ".cs", ".php", ".swift",
}
MAX_BYTES = 1_000_000
COMMENT_PREFIXES = ("#", "//", "/*", "*")
PATTERN = re.compile(
    r"\b(?:is_enabled|isEnabled|feature_enabled|isFeatureEnabled|variation|boolVariation"
    r"|getBooleanValue|useFlag|useFeatureFlag|flag)\s*\(\s*([\"'])([A-Za-z0-9_.-]+)\1"
)


def find_references(text: str, rel_path: str) -> list[Reference]:
    """Find flag checks in one file's text, skipping whole-line comments."""
    refs: list[Reference] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip().startswith(COMMENT_PREFIXES):
            continue
        for match in PATTERN.finditer(line):
            refs.append(Reference(match.group(2), rel_path, number))
    return refs


def scan_directory(root: Path, excludes: list[str] | None = None) -> list[Reference]:
    """Walk ``root`` in sorted order and collect references.

    Symlinks are not followed and nothing is written.
    """
    patterns = [glob_to_regex(p) for p in (excludes or [])]
    refs: list[Reference] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        base = Path(dirpath)
        rel_base = base.relative_to(root).as_posix()
        prefix = "" if rel_base == "." else rel_base + "/"
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in SKIP_DIRS and not matches_any(prefix + d, patterns)
        )
        for name in sorted(filenames):
            rel = prefix + name
            path = base / name
            if Path(name).suffix not in EXTENSIONS or path.is_symlink():
                continue
            if matches_any(rel, patterns) or path.stat().st_size > MAX_BYTES:
                continue
            text = path.read_bytes().decode("utf-8", errors="replace")
            refs.extend(find_references(text, rel))
    return refs
