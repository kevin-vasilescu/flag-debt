"""Markdown report."""

from __future__ import annotations

from flag_debt.analysis import Analysis
from flag_debt.report.common import FOOTER, LIMITATIONS


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def render(a: Analysis, top: int | None = None) -> str:
    """Render the analysis as Markdown."""
    out = [
        "# flag-debt report",
        "",
        f"- as_of: {a.as_of.isoformat()}",
        f"- release_days: {a.release_days}",
        f"- experiment_days: {a.experiment_days}",
        f"- max_files: {a.max_files}",
        "",
        "## Headline",
        "",
        a.headline,
        "",
        "## Findings",
        "",
        "| Severity | Rule | Flag | Message |",
        "| --- | --- | --- | --- |",
    ]
    for f in a.findings:
        out.append(f"| {f.severity} | {f.rule} | {_cell(f.flag)} | {_cell(f.message)} |")
    rows = a.rows if top is None else a.rows[:top]
    out += [
        "",
        "## Flags",
        "",
        "| Flag | Owner | Type | Age | Refs | Files | Debt days | Score |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        out.append(
            f"| {_cell(r.flag)} | {_cell(r.owner)} | {r.type} | {r.age} | {r.refs} | "
            f"{r.files} | {r.debt_days} | {r.score} |"
        )
    out += ["", "## Orphans", ""]
    out += [f"- {o}" for o in a.orphans] or ["None."]
    out += ["", "## Limitations", "", LIMITATIONS, "", "---", "", FOOTER]
    return "\n".join(out) + "\n"
