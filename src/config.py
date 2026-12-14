"""Configuration des villes européennes pour le pipeline météo."""

from datetime import date, timedelta

CITIES = [
    {"name": "Paris", "latitude": 48.8566, "longitude": 2.3522},
    {"name": "Berlin", "latitude": 52.5200, "longitude": 13.4050},
    {"name": "Madrid", "latitude": 40.4168, "longitude": -3.7038},
    {"name": "Rome", "latitude": 41.9028, "longitude": 12.4964},
    {"name": "London", "latitude": 51.5074, "longitude": -0.1278},
    {"name": "Amsterdam", "latitude": 52.3676, "longitude": 4.9041},
    {"name": "Brussels", "latitude": 50.8503, "longitude": 4.3517},
    {"name": "Vienna", "latitude": 48.2082, "longitude": 16.3738},
    {"name": "Warsaw", "latitude": 52.2297, "longitude": 21.0122},
    {"name": "Lisbon", "latitude": 38.7223, "longitude": -9.1393},
]

# Variables météo demandées à l'API
HOURLY_VARIABLES = (
    "temperature_2m,"
    "precipitation,"
    "relative_humidity_2m,"
    "wind_speed_10m"
)

# Endpoint Archive (données historiques ERA5)
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"


def default_date_range(days_back: int = 7) -> tuple[str, str]:
    """Retourne (start_date, end_date) au format ISO pour les N derniers jours.

    La date de fin est hier (les données du jour ne sont pas encore complètes).
    """
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=days_back - 1)
    return start.isoformat(), end.isoformat()