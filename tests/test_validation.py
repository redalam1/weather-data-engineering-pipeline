from src.validation import is_valid_temperature

assert is_valid_temperature(8.5) is True
assert is_valid_temperature(-40) is False
assert is_valid_temperature(None) is False

def validate_weather_response(data: dict) -> bool:
    if "hourly" not in data:
        return False
    hourly = data["hourly"]
    if "time" not in hourly or "temperature_2m" not in hourly:
        return False
    if len(hourly["time"]) != len(hourly["temperature_2m"]):
        return False
    return len(hourly["time"]) > 0