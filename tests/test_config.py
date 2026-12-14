from src.config import CITIES

def test_cities_have_required_keys():
    for city in CITIES:
        assert "name" in city
        assert "latitude" in city
        assert "longitude" in city