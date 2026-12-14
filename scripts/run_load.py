"""Point d'entrée pour l'extraction + chargement BigQuery."""

import logging
import sys

from src.config import default_date_range
from src.bigquery_loader import load_all_cities

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)


def main() -> int:
    start_date, end_date = default_date_range(days_back=7)
    print(f"Extraction et chargement du {start_date} au {end_date}\n")

    total_rows = load_all_cities(start_date, end_date)
    print(f"\nTotal lignes chargées: {total_rows}")
    return 0 if total_rows > 0 else 1


if __name__ == "__main__":
    sys.exit(main())