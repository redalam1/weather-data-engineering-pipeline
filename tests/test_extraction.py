"""Tests de l'extraction avec mocks."""

from unittest.mock import Mock, patch

import pytest
import requests

from src.extraction import fetch_historical_weather


def _mock_response(status: int = 200, json_data: dict | None = None):
    resp = Mock()
    resp.status_code = status
    resp.raise_for_status = Mock()
    if status >= 400:
        resp.raise_for_status.side_effect = requests.exceptions.HTTPError(f"{status}")
    resp.json = Mock(return_value=json_data or {})
    return resp


@patch("src.extraction.create_session")
def test_fetch_success(mock_create_session):
    mock_session = Mock()
    mock_session.get.return_value = _mock_response(200, {"hourly": {"time": ["2024-01-01T00:00"]}})
    mock_create_session.return_value = mock_session

    city = {"name": "Paris", "latitude": 48.8566, "longitude": 2.3522}
    result = fetch_historical_weather(city, "2024-01-01", "2024-01-02")
    assert result is not None
    assert "hourly" in result


@patch("src.extraction.create_session")
def test_fetch_timeout_returns_none(mock_create_session):
    mock_session = Mock()
    mock_session.get.side_effect = requests.exceptions.Timeout()
    mock_create_session.return_value = mock_session

    city = {"name": "Paris", "latitude": 48.8566, "longitude": 2.3522}
    result = fetch_historical_weather(city, "2024-01-01", "2024-01-02")
    assert result is None


@patch("src.extraction.create_session")
def test_fetch_http_error_returns_none(mock_create_session):
    mock_session = Mock()
    mock_session.get.return_value = _mock_response(500)
    mock_create_session.return_value = mock_session

    city = {"name": "Paris", "latitude": 48.8566, "longitude": 2.3522}
    result = fetch_historical_weather(city, "2024-01-01", "2024-01-02")
    assert result is None
