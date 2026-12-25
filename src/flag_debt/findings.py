"""Rule evaluation producing findings."""

from __future__ import annotations

from datetime import date

from flag_debt.debt import age_limit
from flag_debt.models import Finding, RegistryFlag
from flag_debt.rules import severity_of, sort_key


def _make(rule: str, flag: str, message: str) -> Finding:
    return Finding(rule, severity_of(rule), flag, message)


def evaluate(
    registry: list[RegistryFlag],
    refs_by_flag: dict[str, int],
    files_by_flag: dict[str, int],
    as_of: date,
    release_days: int,
    experiment_days: int,
    max_files: int,
) -> list[Finding]:
    """Apply every rule and return findings in the documented order."""
    out: list[Finding] = []
    known = {f.name for f in registry}
    for flag in registry:
        refs = refs_by_flag.get(flag.name, 0)
        age = (as_of - flag.created).days
        removal = flag.expected_removal
        if removal is not None and removal < as_of and refs > 0:
            days = (as_of - removal).days
            out.append(_make("OVERDUE", flag.name, f"{days} days overdue for removal"))
        limit = age_limit(flag, release_days, experiment_days)
        if removal is None and limit is not None and age > limit and refs > 0:
            out.append(_make("STALE", flag.name, f"age {age} days exceeds limit {limit}"))
        if not flag.owner:
            out.append(_make("NO_OWNER", flag.name, "no owner in registry"))
        if refs == 0:
            out.append(_make("UNUSED_REGISTRY", flag.name, "registered but not referenced"))
    for name in sorted(refs_by_flag):
        if name not in known:
            out.append(_make("ORPHAN_FLAG", name, "used in code but not in registry"))
    for name, count in files_by_flag.items():
        if count > max_files:
            out.append(_make("SPREAD", name, f"referenced in {count} files (max {max_files})"))
    out.sort(key=lambda f: sort_key(f.severity, f.rule, f.flag))
    return out
