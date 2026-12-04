import pandas as pd


def transform_data(data: dict) -> pd.DataFrame:
    """Nettoie et normalise les données collectées."""

    df = pd.DataFrame(data["vehicles"])

    if df.empty:
        raise ValueError("Aucun véhicule à transformer")

    columns = {
        "bike_id": "vehicle_id",
        "vehicle_type_id": "vehicle_type",
        "lat": "latitude",
        "lon": "longitude",
        "current_fuel_percent": "battery_percent",
        "current_range_meters": "range_km",
        "last_reported": "last_reported_at",
        "is_disabled": "is_disabled",
        "is_reserved": "is_reserved"
    }

    df = df.reindex(columns=list(columns))
    df = df.rename(columns=columns)

    # Validation des identifiants
    df["vehicle_id"] = df["vehicle_id"].where(
        df["vehicle_id"].map(
            lambda x: isinstance(x, str) and bool(x.strip())
        )
    )

    # Conversion des colonnes numériques
    numeric_columns = [
        "latitude",
        "longitude",
        "battery_percent",
        "range_km"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    # Validation des coordonnées
    df = df[
        df["latitude"].between(-90, 90)
        & df["longitude"].between(-180, 180)
    ].copy()

    df = df.dropna(subset=["vehicle_id"])

    # Validation et conversion de la batterie
    df["battery_percent"] = df["battery_percent"].where(
        df["battery_percent"].between(0, 1)
    ) * 100

    # Validation et conversion de l'autonomie
    df["range_km"] = df["range_km"].where(
        df["range_km"].ge(0)
        & df["range_km"].lt(float("inf"))
    ) / 1000

    # Conversion du timestamp Unix
    df["last_reported_at"] = pd.to_datetime(
        pd.to_numeric(
            df["last_reported_at"], errors="coerce"
        ),
        unit="s",
        utc=True,
        errors="coerce"
    )

    # Suppression des doublons
    df = df.sort_values(
        "last_reported_at",
        ascending=False,
        na_position="last"
    )

    df = df.drop_duplicates(
        subset=["vehicle_id"],
        keep="first"
    )

    if df.empty:
        raise ValueError("Aucun véhicule valide après nettoyage")


    # Validation des booléens
    for column in ["is_disabled", "is_reserved"]:
        df[column] = df[column].map(
            lambda x: x if isinstance(x, bool) else pd.NA
        ).astype("boolean")

    # Disponibilité estimée
    df["is_available"] = (
        ~df["is_disabled"] & ~df["is_reserved"]
    )

    # Batterie critique
    df["is_critical"] = (
        df["battery_percent"]
        .astype("Float64")
        .lt(20)
    )

    # Enrichissement avec la météo de Paris
    weather = data["weather"]["current"]

    df["temperature_c"] = weather.get("temperature_2m")
    df["humidity_percent"] = weather.get(
        "relative_humidity_2m"
    )
    df["precipitation_mm"] = weather.get("precipitation")
    df["wind_speed_kmh"] = weather.get("wind_speed_10m")

    df["ingested_at"] = data["ingested_at"]

    return df.reset_index(drop=True)