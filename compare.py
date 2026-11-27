import duckdb

with duckdb.connect("data/mbta.duckdb", read_only=True) as db:
    shared, comparable, changed = db.execute("""
        WITH ranked AS (
            SELECT
                prediction_id,
                predicted_departure_at,
                DENSE_RANK() OVER (ORDER BY captured_at DESC) AS snapshot_rank
            FROM predictions
        )
        SELECT
            COUNT(*),
            COUNT(*) FILTER (
                WHERE earlier.predicted_departure_at IS NOT NULL
                  AND later.predicted_departure_at IS NOT NULL
            ),
            COUNT(*) FILTER (
                WHERE earlier.predicted_departure_at <> later.predicted_departure_at
            )
        FROM ranked AS earlier
        JOIN ranked AS later USING (prediction_id)
        WHERE earlier.snapshot_rank = 2
          AND later.snapshot_rank = 1
    """).fetchone()

print(f"Prediction IDs in both snapshots: {shared}")
print(f"Pairs with departure estimates in both snapshots: {comparable}")
print(f"Departure estimates that changed: {changed}")
