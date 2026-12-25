"""CLI behaviour and exit codes."""

import subprocess
import sys
from pathlib import Path

from flag_debt.cli import main

SMALL = Path(__file__).parent / "fixtures" / "small"
REG = str(SMALL / "flags.csv")


def test_out_with_out_dir_is_usage_error(tmp_path):
    argv = ["scan", str(SMALL), "--registry", REG, "--out", "a", "--out-dir", str(tmp_path)]
    assert main(argv) == 2


def test_missing_directory():
    assert main(["scan", "nope-dir", "--registry", REG]) == 2


def test_invalid_registry(tmp_path, capsys):
    bad = tmp_path / "bad.csv"
    bad.write_text("flag,owner,created,type,expected_removal\nx,,2025-02-30,ops,\n")
    assert main(["validate", str(bad)]) == 1
    assert "line 2" in capsys.readouterr().err


def test_out_dir_layout(tmp_path):
    argv = ["scan", str(SMALL), "--registry", REG, "--as-of", "2025-06-30",
            "--out-dir", str(tmp_path), "--formats", "md,json,csv"]
    assert main(argv) == 0
    base = tmp_path / "small"
    for rel in ("report.md", "report.json", "report.csv", "tables/flags.csv",
                "tables/findings.csv", "tables/references.csv"):
        assert (base / rel).read_text().strip()


def test_reports_deterministic(tmp_path):
    outs = []
    for i in range(2):
        out = tmp_path / f"r{i}.md"
        main(["scan", str(SMALL), "--registry", REG, "--as-of", "2025-06-30",
              "--format", "md", "--out", str(out)])
        outs.append(out.read_bytes())
    assert outs[0] == outs[1] and b"\r" not in outs[0]


def test_sample_roundtrip(tmp_path):
    assert main(["sample", "--out", str(tmp_path)]) == 0
    base = tmp_path / "demo-shop"
    assert main(["validate", str(base / "flags.csv")]) == 0
    assert main(["scan", str(base / "src"), "--registry", str(base / "flags.csv"),
                 "--as-of", "2025-06-30", "--fail-on", "error"]) == 3


def test_rules_and_flags():
    assert main(["rules"]) == 0
    assert main(["flags", REG, "--as-of", "2025-06-30"]) == 0


def test_subprocess_smoke():
    res = subprocess.run([sys.executable, "-m", "flag_debt", "--version"],
                         capture_output=True, text=True, check=False)
    assert res.returncode == 0 and "flagdebt 0.1.0" in res.stdout
