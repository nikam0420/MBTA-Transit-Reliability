from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent
revisions = (ROOT / "sql/prediction_revisions.sql").read_text(encoding="utf-8")

with duckdb.connect(str(ROOT / "data/mbta.duckdb"), read_only=True) as db:
    db.sql(f"""
        WITH revisions AS ({revisions})
        SELECT
            stop_id,
            COUNT(*) AS compared_pairs,
            COUNT(*) FILTER (WHERE revision_seconds <> 0) AS changed_pairs,
            ROUND(100.0 * changed_pairs / compared_pairs, 1) AS pct_changed,
            ROUND(
                MEDIAN(ABS(revision_seconds))
                    FILTER (WHERE revision_seconds <> 0),
                1
            ) AS median_change_seconds
        FROM revisions
        WHERE stop_id IS NOT NULL
        GROUP BY stop_id
        ORDER BY compared_pairs DESC, stop_id
        LIMIT 10
    """).show()
