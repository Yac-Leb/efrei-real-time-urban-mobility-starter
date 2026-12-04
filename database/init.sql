CREATE TABLE IF NOT EXISTS vehicles_current (
    vehicle_id TEXT PRIMARY KEY,
    vehicle_type TEXT,

    latitude DOUBLE PRECISION NOT NULL
        CHECK (latitude BETWEEN -90 AND 90),

    longitude DOUBLE PRECISION NOT NULL
        CHECK (longitude BETWEEN -180 AND 180),

    battery_percent DOUBLE PRECISION
        CHECK (battery_percent BETWEEN 0 AND 100),

    range_km DOUBLE PRECISION
        CHECK (range_km >= 0),

    last_reported_at TIMESTAMPTZ,

    is_disabled BOOLEAN,
    is_reserved BOOLEAN,
    is_available BOOLEAN,
    is_critical BOOLEAN,

    temperature_c DOUBLE PRECISION,
    humidity_percent DOUBLE PRECISION,
    precipitation_mm DOUBLE PRECISION,
    wind_speed_kmh DOUBLE PRECISION,

    ingested_at TIMESTAMPTZ NOT NULL
);


CREATE TABLE IF NOT EXISTS fleet_metrics (
    ingested_at TIMESTAMPTZ PRIMARY KEY,

    total_vehicles INTEGER NOT NULL,
    available_vehicles INTEGER NOT NULL,
    critical_vehicles INTEGER NOT NULL,
    disabled_vehicles INTEGER NOT NULL,
    reserved_vehicles INTEGER NOT NULL,

    avg_battery DOUBLE PRECISION,
    avg_range_km DOUBLE PRECISION
);


CREATE INDEX IF NOT EXISTS idx_vehicle_battery
ON vehicles_current (battery_percent);

CREATE INDEX IF NOT EXISTS idx_vehicle_availability
ON vehicles_current (is_available);

CREATE INDEX IF NOT EXISTS idx_vehicle_type
ON vehicles_current (vehicle_type);

CREATE INDEX IF NOT EXISTS idx_vehicle_range
ON vehicles_current (range_km);