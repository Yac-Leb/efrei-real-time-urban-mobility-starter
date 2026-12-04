from datetime import date

from fastapi import FastAPI, Query, HTTPException
from psycopg.rows import dict_row
from cassandra import ConsistencyLevel
from cassandra.query import SimpleStatement

from database.postgres import get_connection
from database.cassandra_db import get_cassandra_connection


app = FastAPI(
    title="Urban Mobility API",
    description="API de suivi des véhicules Dott à Paris",
    version="1.0.0"
)


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")

        cluster, session = get_cassandra_connection()

        try:
            session.execute("SELECT release_version FROM system.local")
        finally:
            cluster.shutdown()

        return {
            "status": "ok",
            "postgres": "ok",
            "cassandra": "ok"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )





@app.get("/vehicles")
def get_vehicles(
    min_battery: float = Query(0, ge=0, le=100),
    max_battery: float = Query(100, ge=0, le=100),
    min_range: float = Query(0, ge=0),
    max_range: float | None = Query(None, ge=0),
    available: bool | None = None,
    vehicle_type: str | None = None
):
    if min_battery > max_battery:
        raise HTTPException(400, "Intervalle batterie invalide")

    if max_range is not None and min_range > max_range:
        raise HTTPException(400, "Intervalle autonomie invalide")

    query = "SELECT * FROM vehicles_current WHERE 1=1"
    params = []

    if min_battery > 0 or max_battery < 100:
        query += " AND battery_percent BETWEEN %s AND %s"
        params.extend([min_battery, max_battery])

    if min_range > 0:
        query += " AND range_km >= %s"
        params.append(min_range)

    if max_range is not None:
        query += " AND range_km <= %s"
        params.append(max_range)

    if available is not None:
        query += " AND is_available = %s"
        params.append(available)

    if vehicle_type is not None:
        query += " AND vehicle_type = %s"
        params.append(vehicle_type)

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()



@app.get("/metrics")
def get_metrics():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM fleet_metrics
                ORDER BY ingested_at DESC
                LIMIT 1
            """)

            result = cursor.fetchone()

    if result is None:
        raise HTTPException(404, "Aucune collecte disponible")

    return result


@app.get("/metrics/history")
def get_metrics_history(
    hours: int = Query(24, ge=1, le=720)
):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT *
                FROM fleet_metrics
                WHERE ingested_at >=
                    NOW() - (%s * INTERVAL '1 hour')
                ORDER BY ingested_at ASC
            """, (hours,))

            return cursor.fetchall()




@app.get("/vehicles/{vehicle_id}/history")
def get_vehicle_history(
    vehicle_id: str,
    snapshot_date: date
):
    cluster, session = get_cassandra_connection()

    try:
        query = SimpleStatement("""
            SELECT vehicle_id,
                   ingested_at,
                   battery_percent,
                   range_km,
                   is_available
            FROM vehicle_history
            WHERE vehicle_id = %s
              AND snapshot_date = %s
        """, consistency_level=ConsistencyLevel.QUORUM)

        rows = session.execute(
            query,
            (vehicle_id, snapshot_date)
        )

        return [row._asdict() for row in rows]

    finally:
        cluster.shutdown()



# météo 
@app.get("/weather")
def get_weather():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT temperature_c,
                       humidity_percent,
                       precipitation_mm,
                       wind_speed_kmh,
                       ingested_at
                FROM vehicles_current
                ORDER BY ingested_at DESC
                LIMIT 1
            """)

            result = cursor.fetchone()

    if result is None:
        raise HTTPException(404, "Aucune donnée météo disponible")

    return result