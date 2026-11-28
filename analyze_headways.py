import argparse

import duckdb


def main():
    parser = argparse.ArgumentParser(
        description="Compare observed and scheduled Red Line headways."
    )
    parser.add_argument("parquet_file", help="Path to a daily MBTA LAMP Parquet file")
    args = parser.parse_args()

    with duckdb.connect() as db:
        db.execute("""
            SELECT
                parent_station AS station_id,
                direction,
                COUNT(*) AS observed_gaps,
                COUNT(scheduled_headway_trunk) AS matched_gaps,
                COUNT(*) FILTER (
                    WHERE headway_trunk_seconds > scheduled_headway_trunk
                ) AS longer_gaps,
                ROUND(
                    100.0 * longer_gaps / NULLIF(matched_gaps, 0), 1
                ) AS pct_longer_than_scheduled,
                ROUND(
                    MEDIAN(headway_trunk_seconds - scheduled_headway_trunk) / 60.0,
                    1
                ) AS median_extra_minutes
            FROM read_parquet(?)
            WHERE route_id = 'Red'
              AND headway_trunk_seconds IS NOT NULL
            GROUP BY parent_station, direction
            ORDER BY pct_longer_than_scheduled DESC NULLS LAST,
                     matched_gaps DESC, station_id, direction
            LIMIT 10
        """, [args.parquet_file])

        print(" | ".join(column[0] for column in db.description))
        for row in db.fetchall():
            print(" | ".join(str(value) for value in row))


if __name__ == "__main__":
    main()
