"""Registry CSV loading and validation."""

from __future__ import annotations

import csv
import io
import re
from datetime import date
from pathlib import Path

from flag_debt.models import RegistryFlag

COLUMNS = ["flag", "owner", "created", "type", "expected_removal"]
TYPES = {"release", "experiment", "ops", "permission"}
NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class RegistryError(Exception):
    """Raised when a registry has problems; carries (line, message) pairs."""

    def __init__(self, problems: list[tuple[int, str]]) -> None:
        super().__init__("; ".join(f"line {n}: {m}" for n, m in problems))
        self.problems = problems


def parse_date(text: str) -> date | None:
    """Parse YYYY-MM-DD strictly; return None when invalid."""
    if not DATE_RE.match(text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def parse_registry(text: str) -> list[RegistryFlag]:
    """Parse registry text.

    Args:
        text: Registry content (a BOM is tolerated).

    Returns:
        Flags in file order.

    Raises:
        RegistryError: With every problem found and its line number.
    """
    text = text.lstrip("\ufeff")
    if not text.strip():
        raise RegistryError([(1, "registry is empty")])
    reader = csv.reader(io.StringIO(text, newline=""))
    rows = list(reader)
    header = [h.strip() for h in rows[0]]
    missing = [c for c in COLUMNS if c not in header]
    if missing:
        raise RegistryError([(1, "missing columns: " + ", ".join(missing))])
    idx = {c: header.index(c) for c in COLUMNS}
    problems: list[tuple[int, str]] = []
    flags: list[RegistryFlag] = []
    seen: dict[str, int] = {}
    for offset, row in enumerate(rows[1:], start=2):
        if not row or all(not cell.strip() for cell in row):
            continue
        cells = {c: (row[idx[c]].strip() if idx[c] < len(row) else "") for c in COLUMNS}
        before = len(problems)
        name = cells["flag"]
        if not NAME_RE.match(name):
            problems.append((offset, f"invalid flag name {name!r}"))
        elif name in seen:
            problems.append((offset, f"duplicate flag {name!r} (first on line {seen[name]})"))
        else:
            seen[name] = offset
        created = parse_date(cells["created"])
        if created is None:
            problems.append((offset, f"invalid created date {cells['created']!r}"))
        ftype = cells["type"].lower()
        if ftype not in TYPES:
            problems.append((offset, f"unknown type {cells['type']!r}"))
        removal: date | None = None
        if cells["expected_removal"]:
            removal = parse_date(cells["expected_removal"])
            if removal is None:
                problems.append((offset, f"invalid expected_removal {cells['expected_removal']!r}"))
            elif created is not None and removal < created:
                problems.append((offset, "expected_removal is before created"))
        if len(problems) == before and created is not None:
            flags.append(RegistryFlag(name, cells["owner"], created, ftype, removal))
    if problems:
        raise RegistryError(problems)
    return flags


def load_registry(path: Path) -> list[RegistryFlag]:
    """Read and parse a registry file (UTF-8)."""
    return parse_registry(path.read_text(encoding="utf-8", errors="replace"))
