import pytest

from src.validation import (
    validate_temp_c,
    validate_status,
    validate_err_code,
)


def test_validate_temp_ok():
    assert validate_temp_c("27.4") is True


@pytest.mark.parametrize("bad", ["-100", "200", "abc", "", None])
def test_validate_temp_bad(bad):
    assert validate_temp_c(bad) is False


def test_validate_status_ok():
    assert validate_status("OK") is True
    assert validate_status("WARN") is True


@pytest.mark.parametrize("bad", ["BAD", "", None, "ok"])
def test_validate_status_bad(bad):
    assert validate_status(bad) is False


def test_validate_err_code_ok():
    assert validate_err_code("0") is True
    assert validate_err_code("12") is True


@pytest.mark.parametrize("bad", ["-1", "abc", "", None])
def test_validate_err_code_bad(bad):
    assert validate_err_code(bad) is False

def validate_temp_c(value) -> bool:
    """Valid temperature range for many industrial sensors: -40..85 C."""
    try:
        if value is None:
            return False
        temp = float(value)
        return -40.0 <= temp <= 85.0
    except (ValueError, TypeError):
        return False


def validate_status(value) -> bool:
    """Status is usually a small enum coming from firmware."""
    if value is None:
        return False
    return value in {"OK", "WARN"}


def validate_err_code(value) -> bool:
    """Error codes are non-negative integers as strings."""
    try:
        if value is None:
            return False
        code = int(value)
        return code >= 0
    except (ValueError, TypeError):
        return False
