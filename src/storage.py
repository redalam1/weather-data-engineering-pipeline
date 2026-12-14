import json
from pathlib import Path

def save_raw_json(city_name: str, data: dict) -> str:
    path = Path("data/raw") / f"{city_name.lower()}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return str(path)