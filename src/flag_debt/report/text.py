"""Plain-text report."""

from __future__ import annotations

from flag_debt.analysis import Analysis
from flag_debt.report.common import FOOTER, LIMITATIONS


def render(a: Analysis, top: int | None = None) -> str:
    """Render the analysis as plain text."""
    lines = [a.headline, ""]
    if a.findings:
        lines.append("Findings:")
        for f in a.findings:
            lines.append(f"  {f.severity.upper():<7} {f.rule:<16} {f.flag}: {f.message}")
        lines.append("")
    rows = [r for r in a.rows if r.score > 0]
    if top is not None:
        rows = rows[:top]
    if rows:
        lines.append("Debt ranking:")
        for r in rows:
            lines.append(f"  {r.flag:<24} {r.debt_days} days x {r.files} files = {r.score}")
        lines.append("")
    lines += [LIMITATIONS, FOOTER]
    return "\n".join(lines) + "\n"
