from datetime import datetime, timezone

from starter.api.dott_api import get_vehicles
from starter.api.weather_api import get_current_weather


def extract_data() -> dict:
    """Collecte les données brutes des deux sources."""

    vehicles = get_vehicles()
    weather = get_current_weather()

    return {
        "vehicles": vehicles,
        "weather": weather,
        "ingested_at": datetime.now(timezone.utc)
    }