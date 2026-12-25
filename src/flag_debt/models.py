"""Plain data types shared across the package."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

SEVERITY_ORDER = {"error": 0, "warning": 1, "info": 2}


@dataclass(frozen=True)
class RegistryFlag:
    """A flag row from the registry."""

    name: str
    owner: str
    created: date
    type: str
    expected_removal: date | None


@dataclass(frozen=True)
class Reference:
    """One flag check found in source code."""

    flag: str
    file: str
    line: int


@dataclass(frozen=True)
class Finding:
    """A cleanup prompt about one flag."""

    rule: str
    severity: str
    flag: str
    message: str


@dataclass(frozen=True)
class FlagRow:
    """Per-flag metrics for a registered flag."""

    flag: str
    owner: str
    type: str
    age: int
    refs: int
    files: int
    debt_days: int
    score: int
