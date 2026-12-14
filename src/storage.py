"""Sauvegarde des données brutes en JSON."""

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

RAW_DATA_DIR = Path("data/raw")


def build_raw_path(city_name: str, start_date: str, end_date: str) -> Path:
    """Construit le chemin de sauvegarde pour une ville et une période.

    Exemple : data/raw/paris_2024-01-01_2024-01-07.json
    """
    filename = f"{city_name.lower()}_{start_date}_{end_date}.json"
    return RAW_DATA_DIR / filename


def save_raw_json(path: Path, data: dict) -> Path:
    """Sauvegarde les données brutes en JSON avec indentation.

    Crée le répertoire parent si nécessaire. Retourne le chemin écrit.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    logger.info("Données brutes sauvegardées: %s", path)
    return path

print(build_raw_path("Paris", "2024-01-01", "2024-01-07"))