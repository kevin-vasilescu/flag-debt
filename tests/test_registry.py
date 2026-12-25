"""Example 3: registry errors with line numbers."""

import pytest

from flag_debt.registry import RegistryError, parse_registry

H = "flag,owner,created,type,expected_removal\n"


def problems(text: str) -> list[tuple[int, str]]:
    with pytest.raises(RegistryError) as info:
        parse_registry(text)
    return info.value.problems


def test_valid_case_insensitive_and_bom_crlf():
    flags = parse_registry("\ufeff" + H.replace("\n", "\r\n") + "a,,2025-01-01,Release,\r\n")
    assert flags[0].type == "release" and flags[0].owner == ""


def test_duplicate():
    assert problems(H + "a,,2025-01-01,ops,\na,,2025-01-01,ops,\n")[0][0] == 3


def test_invalid_name():
    assert problems(H + "a b,,2025-01-01,ops,\n")[0][0] == 2


def test_bad_date():
    assert problems(H + "a,,2025-02-30,ops,\n")[0][0] == 2


def test_unknown_type():
    assert problems(H + "a,,2025-01-01,bogus,\n")[0][0] == 2


def test_removal_before_created():
    assert problems(H + "ok,,2025-01-01,ops,\nb,,2025-03-01,ops,2025-02-01\n")[0][0] == 3


def test_missing_columns_and_empty():
    assert problems("flag,owner\n")[0][0] == 1
    assert problems("")[0][0] == 1
