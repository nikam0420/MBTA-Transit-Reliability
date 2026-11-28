SELECT
    stop_id,
    compared_pairs,
    changed_pairs,
    pct_changed
FROM {{ ref('stop_revision_summary') }}
WHERE pct_changed IS NULL
   OR pct_changed < 0
   OR pct_changed > 100
