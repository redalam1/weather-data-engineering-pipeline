"""Tests du stockage des données brutes."""

import json
from pathlib import Path

from src.storage import build_raw_path, save_raw_json


def test_build_raw_path_format():
    path = build_raw_path("Paris", "2024-01-01", "2024-01-07")
    assert path == Path("data/raw/paris_2024-01-01_2024-01-07.json")


def test_save_raw_json_creates_file(tmp_path, monkeypatch):
    monkeypatch.setattr("src.storage.RAW_DATA_DIR", tmp_path)
    path = tmp_path / "test.json"
    data = {"hourly": {"time": ["2024-01-01T00:00"]}}
    result = save_raw_json(path, data)
    assert result == path
    assert path.exists()
    assert json.loads(path.read_text()) == data