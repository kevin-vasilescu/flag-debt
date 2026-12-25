"""JSON report with sorted keys."""

from __future__ import annotations

import json
from dataclasses import asdict

from flag_debt.analysis import Analysis
from flag_debt.report.common import FOOTER, LIMITATIONS


def render(a: Analysis, top: int | None = None) -> str:
    """Render the analysis as JSON."""
    rows = a.rows if top is None else a.rows[:top]
    data = {
        "as_of": a.as_of.isoformat(),
        "config": {
            "experiment_days": a.experiment_days,
            "max_files": a.max_files,
            "release_days": a.release_days,
        },
        "counts": {
            "errors": a.count("error"),
            "findings": len(a.findings),
            "flags_in_code": a.flags_in_code,
            "info": a.count("info"),
            "references": a.references,
            "registered": a.registered,
            "scanned_files_with_references": a.files,
            "warnings": a.count("warning"),
        },
        "findings": [asdict(f) for f in a.findings],
        "flags": [asdict(r) for r in rows],
        "footer": FOOTER,
        "headline": a.headline,
        "limitations": LIMITATIONS,
        "orphans": a.orphans,
        "total_debt": a.total_debt,
    }
    return json.dumps(data, indent=2, sort_keys=True) + "\n"
