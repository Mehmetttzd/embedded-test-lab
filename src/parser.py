def parse_kv_line(line: str) -> tuple[str, str]:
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
