"""Command line interface."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from flag_debt import __version__
from flag_debt.analysis import Analysis, analyze
from flag_debt.models import SEVERITY_ORDER
from flag_debt.registry import RegistryError, load_registry, parse_date
from flag_debt.report import csvout, jsonout, markdown, text
from flag_debt.rules import load_rules
from flag_debt.samples import write_sample
from flag_debt.scan import scan_directory

RENDERERS = {"text": text.render, "md": markdown.render, "json": jsonout.render,
             "csv": csvout.render}
EXTENSIONS = {"md": "md", "json": "json", "csv": "csv", "text": "txt"}


class UsageError(Exception):
    """Invalid command line usage (exit code 2)."""


def _date(value: str | None) -> date:
    if value is None:
        return date.today()
    parsed = parse_date(value)
    if parsed is None:
        raise UsageError(f"invalid date {value!r}; use YYYY-MM-DD")
    return parsed


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="flagdebt", description="Feature-flag debt scanner.")
    p.add_argument("--version", action="version", version=f"flagdebt {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scan", help="scan a directory")
    s.add_argument("dir")
    s.add_argument("--registry", required=True)
    s.add_argument("--as-of", help="date as YYYY-MM-DD (default: today)")
    s.add_argument("--exclude", action="append", default=[], metavar="GLOB")
    s.add_argument("--release-days", type=int, default=90)
    s.add_argument("--experiment-days", type=int, default=60)
    s.add_argument("--max-files", type=int, default=5)
    s.add_argument("--fail-on", choices=["error", "warning", "none"], default="none")
    s.add_argument("--top", type=int)
    s.add_argument("--format", choices=sorted(RENDERERS), default="text")
    s.add_argument("--out")
    s.add_argument("--out-dir")
    s.add_argument("--formats", default="md,json,csv")
    f = sub.add_parser("flags", help="show the registry with ages")
    f.add_argument("registry")
    f.add_argument("--as-of")
    v = sub.add_parser("validate", help="validate a registry")
    v.add_argument("registry")
    sub.add_parser("rules", help="list rules")
    m = sub.add_parser("sample", help="write the sample codebase")
    m.add_argument("--out", required=True)
    return p


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def _scan(args: argparse.Namespace) -> int:
    if args.out and args.out_dir:
        raise UsageError("--out cannot be combined with --out-dir")
    root = Path(args.dir)
    if not root.is_dir():
        raise UsageError(f"directory not found: {args.dir}")
    as_of = _date(args.as_of)
    registry = load_registry(Path(args.registry))
    refs = scan_directory(root, args.exclude)
    result: Analysis = analyze(
        registry, refs, as_of, args.release_days, args.experiment_days, args.max_files
    )
    if args.out_dir:
        base = Path(args.out_dir) / (root.resolve().name)
        for fmt in [x.strip() for x in args.formats.split(",") if x.strip()]:
            if fmt not in RENDERERS or fmt == "text":
                raise UsageError(f"unknown format {fmt!r}")
            _write(base / f"report.{EXTENSIONS[fmt]}", RENDERERS[fmt](result, args.top))
        _write(base / "tables" / "flags.csv", csvout.flags_csv(result))
        _write(base / "tables" / "findings.csv", csvout.findings_csv(result))
        _write(base / "tables" / "references.csv", csvout.references_csv(refs))
        print(result.headline)
    else:
        content = RENDERERS[args.format](result, args.top)
        if args.out:
            _write(Path(args.out), content)
            print(result.headline)
        else:
            sys.stdout.write(content)
    if args.fail_on != "none":
        limit = SEVERITY_ORDER[args.fail_on]
        if any(SEVERITY_ORDER[f.severity] <= limit for f in result.findings):
            return 3
    return 0


def _flags(args: argparse.Namespace) -> int:
    as_of = _date(args.as_of)
    print(f"{'flag':<24} {'owner':<16} {'type':<11} {'created':<11} {'age':>5}  removal")
    for f in load_registry(Path(args.registry)):
        removal = f.expected_removal.isoformat() if f.expected_removal else "-"
        print(
            f"{f.name:<24} {f.owner or '-':<16} {f.type:<11} {f.created.isoformat():<11} "
            f"{(as_of - f.created).days:>5}  {removal}"
        )
    return 0


def _run(args: argparse.Namespace) -> int:
    if args.command == "scan":
        return _scan(args)
    if args.command == "flags":
        return _flags(args)
    if args.command == "validate":
        n = len(load_registry(Path(args.registry)))
        print(f"OK: {n} flags, no problems")
        return 0
    if args.command == "rules":
        for r in load_rules():
            print(f"{r['rule']:<16} {r['severity']:<8} {r['description']}")
        return 0
    base = write_sample(Path(args.out))
    print(f"wrote sample to {base.as_posix()}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the process exit code."""
    args = _parser().parse_args(argv)
    try:
        return _run(args)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except RegistryError as exc:
        for line, message in exc.problems:
            print(f"registry line {line}: {message}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
