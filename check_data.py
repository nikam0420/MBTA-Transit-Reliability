import duckdb

with duckdb.connect("data/mbta.duckdb", read_only=True) as db:
    snapshots = db.execute("""
        SELECT
            captured_at AT TIME ZONE 'America/New_York' AS captured_at_et,
            COUNT(*) AS total_predictions,
            COUNT(predicted_departure_at) AS with_departure,
            COUNT(*) - COUNT(predicted_departure_at) AS missing_departure
        FROM predictions
        GROUP BY captured_at
        ORDER BY captured_at
    """).fetchall()

for captured_at, total, available, missing in snapshots:
    print(
        f"{captured_at:%Y-%m-%d %H:%M:%S} ET | "
        f"{total} total | {available} with departure | {missing} missing departure"
    )
