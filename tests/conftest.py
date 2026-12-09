from datetime import datetime, timezone

import pytest


@pytest.fixture
def sample_data():
    return {
        "vehicles": [
            {
                "bike_id": "bike-1",
                "vehicle_type_id": "dott_bicycle",
                "lat": 48.8566,
                "lon": 2.3522,
                "current_fuel_percent": 0.15,
                "current_range_meters": 12000,
                "is_disabled": False,
                "is_reserved": False,
                "last_reported": 1796381513
            }
        ],
        "weather": {
            "current": {
                "temperature_2m": 8.4,
                "relative_humidity_2m": 85,
                "precipitation": 0,
                "wind_speed_10m": 3.6
            }
        },
        "ingested_at": datetime(
            2026, 12, 4, 14, 0,
            tzinfo=timezone.utc
        )
    }