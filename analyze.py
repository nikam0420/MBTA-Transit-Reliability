import duckdb

with duckdb.connect("data/mbta.duckdb", read_only=True) as db:
    results = db.execute("""
        SELECT
            stop_id,
            prediction_id,
            ROUND(
                EXTRACT(EPOCH FROM (predicted_departure_at - captured_at)) / 60.0,
                1
            ) AS minutes_until_departure
        FROM predictions
        WHERE predicted_departure_at IS NOT NULL
        ORDER BY minutes_until_departure, prediction_id
    """).fetchall()

print("Stop ID | Prediction ID | Minutes until predicted departure")

for stop_id, prediction_id, minutes in results:
    print(f"{stop_id} | {prediction_id} | {minutes:.1f}")
