"""Validation des réponses de l'API Open-Meteo."""

import logging

logger = logging.getLogger(__name__)

# Variables attendues dans la réponse
EXPECTED_HOURLY_KEYS = {
    "time",
    "temperature_2m",
    "precipitation",
    "relative_humidity_2m",
    "wind_speed_10m",
}


def validate_weather_response(data: dict | None, city_name: str) -> bool:
    """Valide la structure d'une réponse Open-Meteo.

    Retourne True si la réponse contient les clés attendues et que les
    listes horaires ont des longueurs cohérentes.
    """
    if data is None:
        logger.error("Réponse nulle pour %s", city_name)
        return False

    if "hourly" not in data:
        logger.error("Clé 'hourly' manquante pour %s", city_name)
        return False

    hourly = data["hourly"]
    if not isinstance(hourly, dict):
        logger.error("'hourly' n'est pas un dictionnaire pour %s", city_name)
        return False

    missing = EXPECTED_HOURLY_KEYS - set(hourly.keys())
    if missing:
        logger.error("Clés manquantes pour %s: %s", city_name, missing)
        return False

    lengths = {key: len(hourly[key]) for key in EXPECTED_HOURLY_KEYS}
    if len(set(lengths.values())) != 1:
        logger.error("Longueurs incohérentes pour %s: %s", city_name, lengths)
        return False

    if lengths["time"] == 0:
        logger.error("Aucune donnée horaire pour %s", city_name)
        return False

    logger.info(
        "Validation réussie pour %s: %d heures",
        city_name,
        lengths["time"],
    )
    return True

def is_valid_temperature(temp: float | None) -> bool:
    if temp is None:
        return False
    return -30 <= temp <= 50