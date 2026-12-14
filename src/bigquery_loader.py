"""Chargement des données météo dans BigQuery."""

import logging
from pathlib import Path

from google.cloud import bigquery

from src.config import CITIES
from src.storage import build_raw_path
from src.extraction import fetch_historical_weather, create_session
from src.config import default_date_range

logger = logging.getLogger(__name__)

PROJECT_ID = "weather-data-pipeline-517715"  # ← remplacez par votre ID
DATASET_ID = "weather"
TABLE_ID = "raw_weather"
TABLE_REF = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"

SCHEMA = [
    bigquery.SchemaField("city", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("time", "TIMESTAMP", mode="REQUIRED"),
    bigquery.SchemaField("temperature_c", "FLOAT64"),
    bigquery.SchemaField("precipitation_mm", "FLOAT64"),
    bigquery.SchemaField("humidity_pct", "FLOAT64"),
    bigquery.SchemaField("wind_speed_kmh", "FLOAT64"),
]


def response_to_rows(city_name: str, raw: dict) -> list[dict]:
    """Convertit une réponse Open-Meteo en lignes BigQuery."""
    hourly = raw["hourly"]
    rows = []
    for i in range(len(hourly["time"])):
        rows.append({
            "city": city_name,
            "time": hourly["time"][i],
            "temperature_c": hourly["temperature_2m"][i],
            "precipitation_mm": hourly["precipitation"][i],
            "humidity_pct": hourly["relative_humidity_2m"][i],
            "wind_speed_kmh": hourly["wind_speed_10m"][i],
        })
    return rows


def load_rows_to_bigquery(rows: list[dict]) -> int:
    """Charge les lignes dans BigQuery avec WRITE_TRUNCATE.

    Retourne le nombre de lignes chargées.
    """
    client = bigquery.Client(project=PROJECT_ID)

    job_config = bigquery.LoadJobConfig(
        schema=SCHEMA,
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
    )

    load_job = client.load_table_from_json(
        rows,
        TABLE_REF,
        job_config=job_config,
    )
    load_job.result()  # attend la fin du job

    destination_table = client.get_table(TABLE_REF)
    logger.info("Chargé %d lignes dans %s", destination_table.num_rows, TABLE_REF)
    return destination_table.num_rows


def load_all_cities(start_date: str, end_date: str) -> int:
    """Extrait et charge toutes les villes dans BigQuery."""
    session = create_session()
    all_rows = []

    for city in CITIES:
        logger.info("Extraction pour %s", city["name"])
        raw = fetch_historical_weather(city, start_date, end_date, session)
        if raw is None:
            logger.warning("Échec extraction pour %s, ignoré", city["name"])
            continue
        rows = response_to_rows(city["name"], raw)
        all_rows.extend(rows)

    if not all_rows:
        logger.error("Aucune ligne à charger")
        return 0

    return load_rows_to_bigquery(all_rows)
