CREATE KEYSPACE IF NOT EXISTS urban_mobility
WITH replication = {
    'class': 'NetworkTopologyStrategy',
    'datacenter1': 3
}
AND durable_writes = true;


CREATE TABLE IF NOT EXISTS urban_mobility.vehicle_history (
    vehicle_id TEXT,
    snapshot_date DATE,
    ingested_at TIMESTAMP,

    vehicle_type TEXT,
    latitude DOUBLE,
    longitude DOUBLE,

    battery_percent DOUBLE,
    range_km DOUBLE,

    last_reported_at TIMESTAMP,

    is_disabled BOOLEAN,
    is_reserved BOOLEAN,
    is_available BOOLEAN,
    is_critical BOOLEAN,

    temperature_c DOUBLE,
    humidity_percent DOUBLE,
    precipitation_mm DOUBLE,
    wind_speed_kmh DOUBLE,

    PRIMARY KEY (
        (vehicle_id, snapshot_date),
        ingested_at
    )
)
WITH CLUSTERING ORDER BY (ingested_at DESC);