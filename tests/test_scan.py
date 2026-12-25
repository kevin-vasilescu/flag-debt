"""Example 2: scanner details."""

import os
from pathlib import Path

import pytest

from flag_debt.globs import glob_to_regex
from flag_debt.scan import find_references, scan_directory


def names(text: str) -> list[str]:
    return [r.flag for r in find_references(text, "x.py")]


def test_quotes_and_dynamic():
    assert names('is_enabled("a")') == ["a"]
    assert names("is_enabled('a')") == ["a"]
    assert names("is_enabled(name)") == []
    assert names('feature_flag("x")') == []


def test_multiple_and_spacing():
    assert names('is_enabled("a") and is_enabled("b")') == ["a", "b"]
    assert names('isEnabled( "x-1.2" )') == ["x-1.2"]
    assert names('is_enabled("has space")') == []


def test_comments_ignored():
    assert names('// is_enabled("a")') == []
    assert names('  # is_enabled("a")') == []
    assert names(' * is_enabled("a")') == []
    assert names('/* is_enabled("a")') == []


def test_line_numbers():
    refs = find_references('x = 1\nis_enabled("a")\n', "f.py")
    assert refs[0].line == 2 and refs[0].file == "f.py"


def test_large_file_skipped(tmp_path: Path):
    (tmp_path / "big.py").write_text('is_enabled("a")\n' + "#" * 1_100_000)
    assert scan_directory(tmp_path) == []


def test_non_utf8(tmp_path: Path):
    (tmp_path / "bad.py").write_bytes(b'\xff\xfe is_enabled("a")\n')
    assert [r.flag for r in scan_directory(tmp_path)] == ["a"]


def test_symlink_not_followed(tmp_path: Path):
    real = tmp_path / "real"
    real.mkdir()
    (real / "a.py").write_text('is_enabled("a")\n')
    scanned = tmp_path / "scanned"
    scanned.mkdir()
    try:
        os.symlink(real, scanned / "link", target_is_directory=True)
        os.symlink(real / "a.py", scanned / "b.py")
    except (OSError, NotImplementedError):
        pytest.skip("symlinks unavailable")
    assert scan_directory(scanned) == []


def test_exclude_and_skip_dirs(tmp_path: Path):
    for d in ("src", "src/gen", "vendor"):
        (tmp_path / d).mkdir(parents=True, exist_ok=True)
        (tmp_path / d / "m.py").write_text('is_enabled("a")\n')
    got = [r.file for r in scan_directory(tmp_path, ["src/gen/**"])]
    assert got == ["src/m.py"]


def test_scan_does_not_write(tmp_path: Path):
    (tmp_path / "a.py").write_text('is_enabled("a")\n')
    before = sorted(p.name for p in tmp_path.iterdir())
    scan_directory(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == before


def test_globs():
    assert glob_to_regex("*.py").match("a.py")
    assert not glob_to_regex("*.py").match("d/a.py")
    assert glob_to_regex("**/*.py").match("d/e/a.py")
    assert glob_to_regex("**/*.py").match("a.py")
