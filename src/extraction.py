import requests
import logging
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Any

from src.config import (
    ARCHIVE_URL,
    CITIES,
    HOURLY_VARIABLES,
    default_date_range,
)
from src.storage import build_raw_path, save_raw_json
from src.validation import validate_weather_response

logger = logging.getLogger(__name__)

def fetch_weather(city: dict) -> dict | None:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "hourly": "temperature_2m,precipitation,relative_humidity_2m,wind_speed_10m",
        "forecast_days": 1,
    }
    try:
        response = requests.get(url, params=params, timeout=(5, 30))
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        logger.error("Timeout pour %s", city["name"])
        return None
    except requests.exceptions.HTTPError as e:
        logger.error("Erreur HTTP pour %s: %s", city["name"], e)
        return None


def create_session() -> requests.Session:
    """Crée une session avec retry exponentiel."""
    retry = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
    )
    session = requests.Session()
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def fetch_historical_weather(
    city: dict,
    start_date: str,
    end_date: str,
    session: requests.Session | None = None,
) -> dict | None:
    """Récupère les données historiques pour une ville et une période."""
    if session is None:
        session = create_session()

    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "start_date": start_date,
        "end_date": end_date,
        "hourly": HOURLY_VARIABLES,
        "timezone": "auto",
    }

    try:
        response = session.get(ARCHIVE_URL, params=params, timeout=(5, 30))
        response.raise_for_status()
        data = response.json()
        logger.info("Requête réussie pour %s (HTTP %d)", city["name"], response.status_code)
        return data

    except requests.exceptions.Timeout:
        logger.error("Timeout pour %s", city["name"])
        return None
    except requests.exceptions.HTTPError as e:
        logger.error("Erreur HTTP pour %s: %s", city["name"], e)
        return None
    except requests.exceptions.RequestException as e:
        logger.error("Erreur réseau pour %s: %s", city["name"], e)
        return None

def extract_city(
    city: dict,
    start_date: str,
    end_date: str,
    session: requests.Session,
) -> bool:
    """Extrait, valide et sauvegarde les données pour une ville.

    Retourne True si l'extraction et la sauvegarde ont réussi.
    """
    logger.info("Début extraction: %s (%s → %s)", city["name"], start_date, end_date)

    raw = fetch_historical_weather(city, start_date, end_date, session)
    if not validate_weather_response(raw, city["name"]):
        return False

    path = build_raw_path(city["name"], start_date, end_date)
    save_raw_json(path, raw)
    return True

def extract_all_cities(
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, bool]:
    """Extrait les données pour toutes les villes configurées.

    Retourne un dictionnaire {nom_ville: succès}.
    """
    if start_date is None or end_date is None:
        start_date, end_date = default_date_range()

    session = create_session()
    results: dict[str, bool] = {}

    for city in CITIES:
        success = extract_city(city, start_date, end_date, session)
        results[city["name"]] = success

    succeeded = sum(results.values())
    logger.info(
        "Extraction terminée: %d/%d villes réussies",
        succeeded,
        len(CITIES),
    )
    return results

def response_to_dataframe(city_name: str, raw: dict) -> pd.DataFrame:
    hourly = raw["hourly"]
    df = pd.DataFrame({
        "city": city_name,
        "time": hourly["time"],
        "temperature_c": hourly["temperature_2m"],
        "precipitation_mm": hourly["precipitation"],
        "humidity_pct": hourly["relative_humidity_2m"],
        "wind_speed_kmh": hourly["wind_speed_10m"],
    })
    return df