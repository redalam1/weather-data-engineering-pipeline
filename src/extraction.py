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