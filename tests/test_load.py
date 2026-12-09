from unittest.mock import MagicMock

import pandas as pd
import pytest

from data_pipeline import load
from data_pipeline.transform import transform_data


def test_to_sql_value():
    assert load.to_sql_value(pd.NA) is None
    assert load.to_sql_value(float("nan")) is None
    assert load.to_sql_value(15) == 15
    assert load.to_sql_value("bike-1") == "bike-1"

    timestamp = pd.Timestamp("2026-12-04")
    assert load.to_sql_value(timestamp) == timestamp.to_pydatetime()


def test_calculate_metrics(sample_data):
    df = transform_data(sample_data)

    metrics = load.calculate_metrics(df)

    assert metrics["total_vehicles"] == 1
    assert metrics["available_vehicles"] == 1
    assert metrics["critical_vehicles"] == 1
    assert metrics["disabled_vehicles"] == 0
    assert metrics["reserved_vehicles"] == 0
    assert metrics["avg_battery"] == 15
    assert metrics["avg_range_km"] == 12


def test_load_postgres(monkeypatch, sample_data):
    df = transform_data(sample_data)

    connection = MagicMock()

    monkeypatch.setattr(
        load, "get_connection", lambda: connection
    )

    metrics = load.load_postgres(df)

    cursor = (
        connection.__enter__.return_value
        .cursor.return_value.__enter__.return_value
    )

    assert metrics["total_vehicles"] == 1
    cursor.executemany.assert_called_once()
    assert cursor.execute.call_count == 2


def test_load_postgres_empty():
    with pytest.raises(ValueError):
        load.load_postgres(pd.DataFrame())


def test_load_cassandra(monkeypatch, sample_data):
    df = transform_data(sample_data)

    cluster = MagicMock()
    session = MagicMock()
    execute = MagicMock()

    monkeypatch.setattr(
        load,
        "get_cassandra_connection",
        lambda: (cluster, session)
    )

    monkeypatch.setattr(
        load,
        "execute_concurrent_with_args",
        execute
    )

    count = load.load_cassandra(df)

    assert count == 1
    session.prepare.assert_called_once()
    execute.assert_called_once()
    cluster.shutdown.assert_called_once()


def test_load_cassandra_empty():
    with pytest.raises(ValueError):
        load.load_cassandra(pd.DataFrame())