SELECT DISTINCT
  vi.id,
  vv.tracker_id,
  vi.created_at AT TIME ZONE 'Europe/Berlin' AS created_at
FROM video_inputs AS vi
INNER JOIN video_validations AS vv ON vi.id = vv.video_input_id
WHERE TRUE
  AND CAST(vi.created_at AT TIME ZONE 'Europe/Berlin' AS DATE) BETWEEN :start_date AND :end_date
  AND EXTRACT(HOUR FROM vi.created_at AT TIME ZONE 'Europe/Berlin') >= :start_hour
  AND EXTRACT(HOUR FROM vi.created_at AT TIME ZONE 'Europe/Berlin') < :end_hour
  AND (:sites IS NULL OR vi.site = ANY(:sites))
  AND (:species IS NULL OR vv.label = ANY(:species))