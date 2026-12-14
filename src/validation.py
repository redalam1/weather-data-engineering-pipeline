def is_valid_temperature(temp: float | None) -> bool:
    if temp is None:
        return False
    return -30 <= temp <= 50