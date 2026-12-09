from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from backend import main

client = TestClient(main.app)


@pytest.fixture
def mock_postgres(monkeypatch):
    connection = MagicMock()

    cursor = (
        connection.__enter__.return_value
        .cursor.return_value.__enter__.return_value
    )

    monkeypatch.setattr(
        main, "get_connection", lambda: connection
    )

    return cursor


@pytest.fixture
def mock_cassandra(monkeypatch):
    cluster = MagicMock()
    session = MagicMock()

    monkeypatch.setattr(
        main,
        "get_cassandra_connection",
        lambda: (cluster, session)
    )

    return cluster, session


def test_health(mock_postgres, mock_cassandra):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_health_unavailable(monkeypatch):
    def fail():
        raise ConnectionError("Database unavailable")

    monkeypatch.setattr(main, "get_connection", fail)

    response = client.get("/health")

    assert response.status_code == 503


def test_vehicles(mock_postgres):
    mock_postgres.fetchall.return_value = [
        {"vehicle_id": "bike-1", "battery_percent": 15}
    ]

    response = client.get("/vehicles")

    assert response.status_code == 200
    assert response.json()[0]["vehicle_id"] == "bike-1"


def test_vehicles_filters(mock_postgres):
    mock_postgres.fetchall.return_value = []

    response = client.get(
        "/vehicles",
        params={
            "min_battery": 10,
            "max_battery": 20,
            "min_range": 5,
            "max_range": 30,
            "available": True,
            "vehicle_type": "dott_bicycle"
        }
    )

    assert response.status_code == 200

    query, params = mock_postgres.execute.call_args.args

    assert "battery_percent BETWEEN" in query
    assert "range_km >=" in query
    assert "range_km <=" in query
    assert "is_available =" in query
    assert "vehicle_type =" in query

    assert params == [
        10, 20, 5, 30, True, "dott_bicycle"
    ]


def test_invalid_battery_interval():
    response = client.get(
        "/vehicles?min_battery=80&max_battery=20"
    )

    assert response.status_code == 400


def test_invalid_range_interval():
    response = client.get(
        "/vehicles?min_range=50&max_range=10"
    )

    assert response.status_code == 400


def test_metrics(mock_postgres):
    mock_postgres.fetchone.return_value = {
        "total_vehicles": 5000,
        "critical_vehicles": 480
    }

    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.json()["total_vehicles"] == 5000


def test_metrics_empty(mock_postgres):
    mock_postgres.fetchone.return_value = None

    response = client.get("/metrics")

    assert response.status_code == 404


def test_metrics_history(mock_postgres):
    mock_postgres.fetchall.return_value = [
        {"avg_battery": 54.2},
        {"avg_battery": 53.8}
    ]

    response = client.get("/metrics/history?hours=24")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_vehicle_history(mock_cassandra):
    cluster, session = mock_cassandra

    row = MagicMock()
    row._asdict.return_value = {
        "vehicle_id": "bike-1",
        "battery_percent": 15
    }

    session.execute.return_value = [row]

    response = client.get(
        "/vehicles/bike-1/history?snapshot_date=2026-12-04"
    )

    assert response.status_code == 200
    assert response.json()[0]["battery_percent"] == 15

    cluster.shutdown.assert_called_once()


def test_weather(mock_postgres):
    mock_postgres.fetchone.return_value = {
        "temperature_c": 8.4,
        "humidity_percent": 85,
        "precipitation_mm": 0,
        "wind_speed_kmh": 3.6
    }

    response = client.get("/weather")

    assert response.status_code == 200
    assert response.json()["temperature_c"] == 8.4


def test_weather_empty(mock_postgres):
    mock_postgres.fetchone.return_value = None

    response = client.get("/weather")

    assert response.status_code == 404