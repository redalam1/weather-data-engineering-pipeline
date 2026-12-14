from unittest.mock import patch, Mock
import requests
import pytest

@patch("src.extraction.requests.get")
def test_fetch_weather_success(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"hourly": {"temperature_2m": [8.5]}}
    mock_get.return_value = mock_response

    from src.extraction import fetch_weather
    result = fetch_weather({"name": "Paris", "latitude": 48.85, "longitude": 2.35})
    assert result is not None
    mock_get.assert_called_once()


@patch("src.extraction.requests.get")
def test_fetch_weather_timeout(mock_get):
    mock_get.side_effect = requests.exceptions.Timeout()
    from src.extraction import fetch_weather
    result = fetch_weather({"name": "Paris", "latitude": 48.85, "longitude": 2.35})
    assert result is None

@patch("src.extraction.create_session")
def test_fetch_historical_weather_timeout(mock_create_session):
    mock_session = Mock()
    mock_session.get.side_effect = requests.exceptions.Timeout()
    mock_create_session.return_value = mock_session

    from src.extraction import fetch_historical_weather
    city = {"name": "Paris", "latitude": 48.8566, "longitude": 2.3522}
    result = fetch_historical_weather(city, "2024-01-01", "2024-01-02")
    assert result is None