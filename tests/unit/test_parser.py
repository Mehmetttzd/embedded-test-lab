import pytest

from src.parser import parse_kv_line


def test_parse_temp_line():
    assert parse_kv_line("TEMP=27.4") == ("TEMP", "27.4")


def test_parse_status_line():
    assert parse_kv_line("STATUS=OK") == ("STATUS", "OK")


def test_parse_strips_whitespace():
    assert parse_kv_line("  TEMP = 27.4  ") == ("TEMP", "27.4")


@pytest.mark.parametrize("bad_line", ["", "TEMP", "TEMP=", "=27.4", "TEMP:27.4"])
def test_parse_rejects_invalid_format(bad_line):
    with pytest.raises(ValueError):
        parse_kv_line(bad_line)
        
def parse_kv_line(line: str) -> tuple[str, str]:
    """
    Parse a firmware-style key=value line.

    Examples:
      "TEMP=27.4" -> ("TEMP", "27.4")
      "  TEMP = 27.4  " -> ("TEMP", "27.4")

    Raises:
      ValueError if format is invalid.
    """
    if line is None:
        raise ValueError("line is None")

    text = line.strip()
    if not text:
        raise ValueError("empty line")

    if "=" not in text:
        raise ValueError("missing '='")

    key, value = text.split("=", 1)
    key = key.strip()
    value = value.strip()

    if not key or not value:
        raise ValueError("missing key or value")

    return key, value

