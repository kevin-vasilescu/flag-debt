"""Combine registry, references and rules into one result."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from flag_debt.debt import debt_days
from flag_debt.findings import evaluate
from flag_debt.models import Finding, FlagRow, Reference, RegistryFlag


@dataclass(frozen=True)
class Analysis:
    """Result of one analysis run."""

    as_of: date
    registered: int
    flags_in_code: int
    references: int
    files: int
    findings: list[Finding]
    rows: list[FlagRow]
    orphans: list[str]
    total_debt: int
    release_days: int
    experiment_days: int
    max_files: int

    def count(self, severity: str) -> int:
        """Number of findings with the given severity."""
        return sum(1 for f in self.findings if f.severity == severity)

    @property
    def headline(self) -> str:
        """One-paragraph summary."""
        text = (
            f"{self.registered} registered flags, {self.flags_in_code} flags in code "
            f"({self.references} references in {self.files} files). "
            f"{len(self.findings)} findings: {self.count('error')} errors, "
            f"{self.count('warning')} warnings, {self.count('info')} info. "
            f"Total debt {self.total_debt} flag-days."
        )
        if self.rows and self.rows[0].score > 0:
            text += f" Worst: {self.rows[0].flag} ({self.rows[0].score})."
        return text


def analyze(
    registry: list[RegistryFlag],
    refs: list[Reference],
    as_of: date,
    release_days: int = 90,
    experiment_days: int = 60,
    max_files: int = 5,
) -> Analysis:
    """Run all rules and compute the debt ranking."""
    files_of: dict[str, set[str]] = {}
    count_of: dict[str, int] = {}
    for ref in refs:
        files_of.setdefault(ref.flag, set()).add(ref.file)
        count_of[ref.flag] = count_of.get(ref.flag, 0) + 1
    file_counts = {k: len(v) for k, v in files_of.items()}
    findings = evaluate(
        registry, count_of, file_counts, as_of, release_days, experiment_days, max_files
    )
    rows: list[FlagRow] = []
    for flag in registry:
        n = count_of.get(flag.name, 0)
        nf = file_counts.get(flag.name, 0)
        d = debt_days(flag, n, as_of, release_days, experiment_days)
        rows.append(
            FlagRow(flag.name, flag.owner, flag.type, (as_of - flag.created).days, n, nf, d, d * nf)
        )
    rows.sort(key=lambda r: (-r.score, r.flag))
    known = {f.name for f in registry}
    return Analysis(
        as_of=as_of,
        registered=len(registry),
        flags_in_code=len(count_of),
        references=len(refs),
        files=len({r.file for r in refs}),
        findings=findings,
        rows=rows,
        orphans=sorted(k for k in count_of if k not in known),
        total_debt=sum(r.debt_days for r in rows),
        release_days=release_days,
        experiment_days=experiment_days,
        max_files=max_files,
    )
