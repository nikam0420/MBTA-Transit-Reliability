import argparse
import json
from pathlib import Path

import duckdb


def main():
    parser = argparse.ArgumentParser(description="Load an MBTA snapshot into DuckDB.")
    parser.add_argument("snapshot", type=Path, help="Path to the raw JSON file")
    args = parser.parse_args()

    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    rows = []

    for prediction in snapshot["response"]["data"]:
        relationships = prediction["relationships"]
        attributes = prediction["attributes"]
        rows.append((
            snapshot["captured_at"],
            prediction["id"],
            relationships["route"]["data"]["id"],
            (relationships["stop"]["data"] or {}).get("id"),
            (relationships["trip"]["data"] or {}).get("id"),
            attributes["arrival_time"],
            attributes["departure_time"],
        ))

    with duckdb.connect("data/mbta.duckdb") as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                captured_at TIMESTAMPTZ NOT NULL,
                prediction_id VARCHAR NOT NULL,
                route_id VARCHAR NOT NULL,
                stop_id VARCHAR,
                trip_id VARCHAR,
                predicted_arrival_at TIMESTAMPTZ,
                predicted_departure_at TIMESTAMPTZ,
                PRIMARY KEY (captured_at, prediction_id)
            )
        """)

        if rows:
            db.executemany("""
                INSERT INTO predictions (
                    captured_at, prediction_id, route_id, stop_id, trip_id,
                    predicted_arrival_at, predicted_departure_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (captured_at, prediction_id) DO NOTHING
            """, rows)

        total = db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]

    print(f"Read {len(rows)} predictions. Total rows in DuckDB: {total}")


if __name__ == "__main__":
    main()
