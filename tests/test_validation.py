"""Tests de la validation des réponses."""

from src.validation import validate_weather_response


def _valid_response(n_hours: int = 3) -> dict:
    return {
        "hourly": {
            "time": [f"2024-01-01T{i:02d}:00" for i in range(n_hours)],
            "temperature_2m": [8.5] * n_hours,
            "precipitation": [0.0] * n_hours,
            "relative_humidity_2m": [70] * n_hours,
            "wind_speed_10m": [10.0] * n_hours,
        }
    }


def test_valid_response_returns_true():
    assert validate_weather_response(_valid_response(), "Paris") is True


def test_none_response_returns_false():
    assert validate_weather_response(None, "Paris") is False


def test_missing_hourly_key_returns_false():
    assert validate_weather_response({}, "Paris") is False


def test_missing_variable_returns_false():
    data = _valid_response()
    del data["hourly"]["temperature_2m"]
    assert validate_weather_response(data, "Paris") is False


def test_inconsistent_lengths_returns_false():
    data = _valid_response()
    data["hourly"]["temperature_2m"].append(9.0)
    assert validate_weather_response(data, "Paris") is False


def test_empty_time_returns_false():
    data = _valid_response(n_hours=0)
    assert validate_weather_response(data, "Paris") is False