"""Example 1, with hand-calculated expectations."""

from datetime import date
from pathlib import Path
from typing import Any

from flag_debt.analysis import analyze
from flag_debt.cli import main
from flag_debt.registry import load_registry
from flag_debt.scan import scan_directory

SMALL = Path(__file__).parent / "fixtures" / "small"
HEADLINE = (
    "7 registered flags, 6 flags in code (7 references in 4 files). 7 findings: 1 errors, "
    "4 warnings, 2 info. Total debt 167 flag-days. Worst: new-checkout (152)."
)


def run(as_of: date = date(2025, 6, 30), **kw: Any) -> Any:
    return analyze(load_registry(SMALL / "flags.csv"), scan_directory(SMALL), as_of, **kw)


def test_references(small_analysis):
    assert small_analysis.references == 7
    assert small_analysis.files == 4
    assert small_analysis.flags_in_code == 6
    assert small_analysis.registered == 7


def test_ages(small_analysis):
    ages = {r.flag: r.age for r in small_analysis.rows}
    assert ages["new-checkout"] == 166
    assert ages["dark-mode"] == 29
    assert ages["beta-banner"] == 121
    assert ages["legacy-export"] == 211
    assert ages["no-owner-flag"] == 10


def test_findings_order(small_analysis):
    got = [(f.severity, f.rule, f.flag) for f in small_analysis.findings]
    assert got == [
        ("error", "OVERDUE", "legacy-export"),
        ("warning", "NO_OWNER", "no-owner-flag"),
        ("warning", "ORPHAN_FLAG", "mystery-flag"),
        ("warning", "STALE", "beta-banner"),
        ("warning", "STALE", "new-checkout"),
        ("info", "UNUSED_REGISTRY", "old-kill-switch"),
        ("info", "UNUSED_REGISTRY", "removed-exp"),
    ]
    assert "30 days overdue" in small_analysis.findings[0].message


def test_debt(small_analysis):
    assert [(r.flag, r.debt_days, r.score) for r in small_analysis.rows[:3]] == [
        ("new-checkout", 76, 152), ("beta-banner", 61, 61), ("legacy-export", 30, 30)]
    assert all(r.score == 0 for r in small_analysis.rows[3:])
    assert small_analysis.total_debt == 167
    assert small_analysis.headline == HEADLINE


def test_exit_codes(capsys):
    base = ["scan", str(SMALL), "--registry", str(SMALL / "flags.csv"), "--as-of", "2025-06-30"]
    assert main(base) == 0
    assert main([*base, "--fail-on", "error"]) == 3
    assert main([*base, "--fail-on", "warning"]) == 3
    assert HEADLINE in capsys.readouterr().out


def test_max_files():
    a = run(max_files=1)
    assert len(a.findings) == 8
    spread = [f for f in a.findings if f.rule == "SPREAD"]
    assert [(f.severity, f.flag) for f in spread] == [("info", "new-checkout")]


def test_release_days_boundary():
    def stale(days: int) -> list[str]:
        return [f.flag for f in run(release_days=days).findings
                if f.rule == "STALE" and f.flag == "new-checkout"]

    assert stale(200) == []
    assert stale(166) == []
    assert stale(165) == ["new-checkout"]
    row = {r.flag: r for r in run(release_days=165).rows}
    assert row["new-checkout"].debt_days == 1
    assert row["legacy-export"].debt_days == 30


def test_as_of_before_removal():
    a = run(as_of=date(2025, 5, 31))
    assert not [f for f in a.findings if f.rule == "OVERDUE"]
