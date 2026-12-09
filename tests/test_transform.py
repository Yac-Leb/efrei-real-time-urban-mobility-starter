import pandas as pd
import pytest

from data_pipeline.transform import transform_data


def test_transform_valid_data(sample_data):
    df = transform_data(sample_data)

    assert len(df) == 1

    vehicle = df.iloc[0]

    assert vehicle["vehicle_id"] == "bike-1"
    assert vehicle["battery_percent"] == 15
    assert vehicle["range_km"] == 12
    assert bool(vehicle["is_available"])
    assert bool(vehicle["is_critical"])
    assert vehicle["temperature_c"] == 8.4
    assert vehicle["humidity_percent"] == 85


def test_empty_vehicles(sample_data):
    sample_data["vehicles"] = []

    with pytest.raises(ValueError):
        transform_data(sample_data)


def test_invalid_coordinates(sample_data):
    sample_data["vehicles"][0]["lat"] = 150

    with pytest.raises(ValueError):
        transform_data(sample_data)


def test_duplicate_vehicles(sample_data):
    vehicle = sample_data["vehicles"][0].copy()

    sample_data["vehicles"].append(vehicle)

    df = transform_data(sample_data)

    assert len(df) == 1


def test_missing_battery(sample_data):
    sample_data["vehicles"][0].pop(
        "current_fuel_percent"
    )

    df = transform_data(sample_data)

    assert pd.isna(df.iloc[0]["battery_percent"])


def test_disabled_vehicle(sample_data):
    sample_data["vehicles"][0]["is_disabled"] = True

    df = transform_data(sample_data)

    assert not bool(df.iloc[0]["is_available"])


def test_reserved_vehicle(sample_data):
    sample_data["vehicles"][0]["is_reserved"] = True

    df = transform_data(sample_data)

    assert not bool(df.iloc[0]["is_available"])


def test_invalid_battery(sample_data):
    sample_data["vehicles"][0]["current_fuel_percent"] = 2

    df = transform_data(sample_data)

    assert pd.isna(df.iloc[0]["battery_percent"])


def test_invalid_range(sample_data):
    sample_data["vehicles"][0]["current_range_meters"] = -100

    df = transform_data(sample_data)

    assert pd.isna(df.iloc[0]["range_km"])


def test_missing_vehicle_id(sample_data):
    sample_data["vehicles"][0].pop("bike_id")

    with pytest.raises(ValueError):
        transform_data(sample_data)