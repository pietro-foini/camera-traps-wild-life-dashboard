SELECT
    id,
    duration,
    created_at AT TIME ZONE 'Europe/Berlin' AS created_at
FROM video_inputs
WHERE TRUE
    AND CAST(created_at AT TIME ZONE 'Europe/Berlin' AS DATE) BETWEEN :start_date AND :end_date
    AND EXTRACT(HOUR FROM created_at AT TIME ZONE 'Europe/Berlin') >= :start_hour
    AND EXTRACT(HOUR FROM created_at AT TIME ZONE 'Europe/Berlin') < :end_hour
    AND (:sites IS NULL OR site = ANY(:sites))