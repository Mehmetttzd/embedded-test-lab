def validate_temp_c(value) -> bool:
    try:
        if value is None:
            return False
        temp = float(value)
        return -40.0 <= temp <= 85.0
    except (ValueError, TypeError):
        return False


def validate_status(value) -> bool:
    if value is None:
        return False
    return value in {"OK", "WARN"}


def validate_err_code(value) -> bool:
    try:
        if value is None:
            return False
        code = int(value)
        return code >= 0
    except (ValueError, TypeError):
        return False
