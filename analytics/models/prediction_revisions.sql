{{ config(materialized='view') }}

WITH prediction_history AS (
    SELECT
        prediction_id,
        stop_id,
        captured_at,
        predicted_departure_at,
        LAG(predicted_departure_at) OVER (
            PARTITION BY prediction_id
            ORDER BY captured_at
        ) AS previous_departure_at
    FROM {{ source('mbta_raw', 'predictions') }}
)
SELECT
    prediction_id,
    stop_id,
    captured_at,
    previous_departure_at,
    predicted_departure_at,
    EXTRACT(EPOCH FROM (
        predicted_departure_at - previous_departure_at
    )) AS revision_seconds
FROM prediction_history
WHERE previous_departure_at IS NOT NULL
  AND predicted_departure_at IS NOT NULL
