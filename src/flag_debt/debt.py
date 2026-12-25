"""Debt calculation."""

from __future__ import annotations

from datetime import date

from flag_debt.models import RegistryFlag


def age_limit(flag: RegistryFlag, release_days: int, experiment_days: int) -> int | None:
    """Return the age limit in days, or None for exempt flag types."""
    if flag.type == "release":
        return release_days
    if flag.type == "experiment":
        return experiment_days
    return None


def debt_days(
    flag: RegistryFlag, refs: int, as_of: date, release_days: int, experiment_days: int
) -> int:
    """Days of debt for a registered flag; never negative."""
    if refs == 0:
        return 0
    if flag.expected_removal is not None:
        return max(0, (as_of - flag.expected_removal).days)
    limit = age_limit(flag, release_days, experiment_days)
    if limit is None:
        return 0
    return max(0, (as_of - flag.created).days - limit)
