{{ config(materialized='view') }}

SELECT
    stop_id,
    COUNT(*) AS compared_pairs,
    COUNT(*) FILTER (WHERE revision_seconds <> 0) AS changed_pairs,
    ROUND(100.0 * changed_pairs / compared_pairs, 1) AS pct_changed,
    ROUND(
        MEDIAN(ABS(revision_seconds)) FILTER (WHERE revision_seconds <> 0),
        1
    ) AS median_change_seconds
FROM {{ ref('prediction_revisions') }}
WHERE stop_id IS NOT NULL
GROUP BY stop_id
