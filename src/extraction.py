import requests
import logging
import pandas as pd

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

"""Fonction d'extraction avec gestion d'erreurs et retries."""
import logging
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
HOURLY_VARIABLES = "temperature_2m,precipitation,relative_humidity_2m,wind_speed_10m"


def create_session() -> requests.Session:
    """Crée une session avec retry exponentiel."""
    retry = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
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

        # Validation minimale : la clé 'hourly' doit exister
        if "hourly" not in data or "time" not in data["hourly"]:
            logger.error("Réponse invalide pour %s: clé 'hourly' manquante", city["name"])
            return None

        logger.info(
            "Extraction réussie pour %s: %d heures",
            city["name"],
            len(data["hourly"]["time"]),
        )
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