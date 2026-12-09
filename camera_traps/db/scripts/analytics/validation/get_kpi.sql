SELECT
    COUNT(DISTINCT (vi.id)) AS total_videos,
    COUNT(vv.id) AS total_validated,
    COUNT(vv.id) FILTER (WHERE vv.is_modified = TRUE OR vv.tracker_id IS NULL) AS total_modified
FROM video_validations AS vv
INNER JOIN video_inputs AS vi ON vv.video_input_id = vi.id
WHERE TRUE
    AND CAST(vi.created_at AT TIME ZONE 'Europe/Berlin' AS DATE) BETWEEN :start_date AND :end_date
    AND EXTRACT(HOUR FROM vi.created_at AT TIME ZONE 'Europe/Berlin') >= :start_hour
    AND EXTRACT(HOUR FROM vi.created_at AT TIME ZONE 'Europe/Berlin') < :end_hour
    AND (:sites IS NULL OR vi.site = ANY(:sites))
    AND (:species IS NULL OR vv.label = ANY(:species))