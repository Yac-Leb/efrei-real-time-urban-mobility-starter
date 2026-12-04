import pandas as pd

from database.postgres import get_connection

from cassandra import ConsistencyLevel
from cassandra.concurrent import execute_concurrent_with_args

from database.cassandra_db import get_cassandra_connection

VEHICLE_COLUMNS = [
    "vehicle_id",
    "vehicle_type",
    "latitude",
    "longitude",
    "battery_percent",
    "range_km",
    "last_reported_at",
    "is_disabled",
    "is_reserved",
    "is_available",
    "is_critical",
    "temperature_c",
    "humidity_percent",
    "precipitation_mm",
    "wind_speed_kmh",
    "ingested_at"
]


def to_sql_value(value):
    """Convertit les valeurs Pandas en valeurs SQL."""

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value



def calculate_metrics(df: pd.DataFrame) -> dict:
    """Calcule les indicateurs métier de la flotte."""

    return {
        "ingested_at": to_sql_value(
            df["ingested_at"].iloc[0]
        ),
        "total_vehicles": len(df),
        "available_vehicles": int(
            df["is_available"].sum()
        ),
        "critical_vehicles": int(
            df["is_critical"].sum()
        ),
        "disabled_vehicles": int(
            df["is_disabled"].sum()
        ),
        "reserved_vehicles": int(
            df["is_reserved"].sum()
        ),
        "avg_battery": to_sql_value(
            df["battery_percent"].mean()
        ),
        "avg_range_km": to_sql_value(
            df["range_km"].mean()
        )
    }



def load_postgres(df: pd.DataFrame) -> dict:
    """Enregistre les véhicules et les KPI dans PostgreSQL."""

    if df.empty:
        raise ValueError("Impossible de charger un DataFrame vide")

    rows = [
        tuple(to_sql_value(value) for value in row)
        for row in df[VEHICLE_COLUMNS].itertuples(
            index=False,
            name=None
        )
    ]

    metrics = calculate_metrics(df)

    columns = ", ".join(VEHICLE_COLUMNS)
    placeholders = ", ".join(
        ["%s"] * len(VEHICLE_COLUMNS)
    )

    insert_vehicles = f"""
        INSERT INTO vehicles_current ({columns})
        VALUES ({placeholders})
    """

    insert_metrics = """
        INSERT INTO fleet_metrics (
            ingested_at,
            total_vehicles,
            available_vehicles,
            critical_vehicles,
            disabled_vehicles,
            reserved_vehicles,
            avg_battery,
            avg_range_km
        )
        VALUES (
            %(ingested_at)s,
            %(total_vehicles)s,
            %(available_vehicles)s,
            %(critical_vehicles)s,
            %(disabled_vehicles)s,
            %(reserved_vehicles)s,
            %(avg_battery)s,
            %(avg_range_km)s
        )
        ON CONFLICT (ingested_at) DO NOTHING
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                "DELETE FROM vehicles_current"
            )

            cursor.executemany(
                insert_vehicles,
                rows
            )

            cursor.execute(
                insert_metrics,
                metrics
            )

    return metrics


def load_cassandra(df: pd.DataFrame) -> int:
    if df.empty:
        raise ValueError("Aucun snapshot à enregistrer")

    columns = VEHICLE_COLUMNS + ["snapshot_date"]
    placeholders = ", ".join(["?"] * len(columns))

    query = f"""
        INSERT INTO vehicle_history ({", ".join(columns)})
        VALUES ({placeholders})
    """

    rows = []

    for row in df[VEHICLE_COLUMNS].itertuples(
        index=False, name=None
    ):
        values = tuple(to_sql_value(value) for value in row)
        ingested_at = values[VEHICLE_COLUMNS.index("ingested_at")]

        rows.append(values + (ingested_at.date(),))

    cluster, session = get_cassandra_connection()

    try:
        statement = session.prepare(query)
        statement.consistency_level = ConsistencyLevel.QUORUM

        execute_concurrent_with_args(
            session,
            statement,
            rows,
            concurrency=32,
            raise_on_first_error=True
        )

        return len(rows)

    finally:
        cluster.shutdown()