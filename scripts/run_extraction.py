"""Point d'entrée pour l'extraction météo."""

import logging
import sys

from src.config import default_date_range
from src.extraction import extract_all_cities

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)


def main() -> int:
    start_date, end_date = default_date_range(days_back=7)
    print(f"Extraction du {start_date} au {end_date}\n")

    results = extract_all_cities(start_date, end_date)

    print("\nRésumé:")
    for city, success in results.items():
        status = "OK" if success else "ÉCHEC"
        print(f"  {city:12s} : {status}")

    failed = [c for c, ok in results.items() if not ok]
    if failed:
        print(f"\nVilles en échec: {', '.join(failed)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
