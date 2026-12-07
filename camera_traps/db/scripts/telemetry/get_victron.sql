SELECT
    id,
    site,
    state,
    battery_v,
    battery_a,
    solar_w,
    yield_wh,
    load_a,
    temperature,
    recorded_at
FROM victron_readings
WHERE TRUE
    AND CAST(recorded_at AS DATE) BETWEEN :start_date AND :end_date
    AND EXTRACT(HOUR FROM recorded_at) >= :start_hour
    AND EXTRACT(HOUR FROM recorded_at) < :end_hour
    AND (:sites IS NULL OR site = ANY(:sites))
ORDER BY recorded_at ASC;