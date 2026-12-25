"""CSV tables."""

from __future__ import annotations

import csv
import io

from flag_debt.analysis import Analysis
from flag_debt.models import Reference


def _write(header: list[str], rows: list[list[object]]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buf.getvalue()


def flags_csv(a: Analysis, top: int | None = None) -> str:
    """Flag table as CSV."""
    rows = a.rows if top is None else a.rows[:top]
    return _write(
        ["flag", "owner", "type", "age", "refs", "files", "debt_days", "score"],
        [[r.flag, r.owner, r.type, r.age, r.refs, r.files, r.debt_days, r.score] for r in rows],
    )


def findings_csv(a: Analysis) -> str:
    """Findings table as CSV."""
    return _write(
        ["severity", "rule", "flag", "message"],
        [[f.severity, f.rule, f.flag, f.message] for f in a.findings],
    )


def references_csv(refs: list[Reference]) -> str:
    """References table as CSV."""
    return _write(["flag", "file", "line"], [[r.flag, r.file, r.line] for r in refs])


def render(a: Analysis, top: int | None = None) -> str:
    """Default CSV report: the flag table."""
    return flags_csv(a, top)
