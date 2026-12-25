"""Shared fixtures."""

from datetime import date
from pathlib import Path

import pytest

from flag_debt.analysis import Analysis, analyze
from flag_debt.registry import load_registry
from flag_debt.scan import scan_directory

SMALL = Path(__file__).parent / "fixtures" / "small"
AS_OF = date(2025, 6, 30)


@pytest.fixture
def small() -> Path:
    return SMALL


@pytest.fixture
def small_analysis() -> Analysis:
    return analyze(load_registry(SMALL / "flags.csv"), scan_directory(SMALL), AS_OF)
