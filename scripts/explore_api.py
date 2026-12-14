"""Script d'exploration de l'API Open-Meteo Archive."""
import requests

URL = "https://archive-api.open-meteo.com/v1/archive"
PARAMS = {
    "latitude": 48.8566,
    "longitude": 2.3522,
    "start_date": "2024-01-01",
    "end_date": "2024-01-02",
    "hourly": "temperature_2m,precipitation,relative_humidity_2m,wind_speed_10m",
    "timezone": "auto",
}

response = requests.get(URL, params=PARAMS, timeout=(5, 30))
print(f"Status: {response.status_code}")
response.raise_for_status()
data = response.json()

print(f"Clés racine: {list(data.keys())}")
print(f"Nombre d'heures: {len(data['hourly']['time'])}")
print(f"Première heure: {data['hourly']['time'][0]}")
print(f"Première température: {data['hourly']['temperature_2m'][0]} °C")
print(f"Unités: {data['hourly_units']}")