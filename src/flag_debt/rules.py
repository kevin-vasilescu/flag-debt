"""Rule table loaded from data/rules.csv, the single source of truth."""

from __future__ import annotations

import csv
import io
from importlib import resources

from flag_debt.models import SEVERITY_ORDER


def load_rules() -> list[dict[str, str]]:
    """Return the rule rows as dictionaries."""
    text = resources.files("flag_debt").joinpath("data/rules.csv").read_text(encoding="utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def severity_of(rule: str) -> str:
    """Return the severity of a rule name."""
    for row in load_rules():
        if row["rule"] == rule:
            return row["severity"]
    raise KeyError(rule)


def sort_key(severity: str, rule: str, flag: str) -> tuple[int, str, str]:
    """Ordering: severity, then rule, then flag."""
    return (SEVERITY_ORDER[severity], rule, flag)
