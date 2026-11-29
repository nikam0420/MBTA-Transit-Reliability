import json
import os
import subprocess
import sys
from pathlib import Path

from airflow.sdk import dag, task


@dag(dag_id="mbta_predictions", schedule=None, max_active_runs=1)
def mbta_predictions():
    # AIRFLOW_HOME is <project>/data/airflow in this local setup.
    project = Path(os.environ["AIRFLOW_HOME"]).resolve().parents[1]

    @task
    def ingest() -> str:
        result = subprocess.run(
            [sys.executable, "ingest.py", "--route", "Red",
             "--limit", "10", "--path-only"],
            cwd=project,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    @task
    def load(snapshot_path: str) -> str:
        subprocess.run(
            [sys.executable, "load.py", snapshot_path],
            cwd=project,
            check=True,
        )
        return snapshot_path

    @task
    def check_data(snapshot_path: str) -> None:
        import duckdb

        snapshot = json.loads((project / snapshot_path).read_text(encoding="utf-8"))
        expected = len({row["id"] for row in snapshot["response"]["data"]})

        with duckdb.connect(str(project / "data/mbta.duckdb"), read_only=True) as db:
            total, with_departure = db.execute("""
                SELECT COUNT(*), COUNT(predicted_departure_at)
                FROM predictions
                WHERE captured_at = CAST(? AS TIMESTAMPTZ)
            """, [snapshot["captured_at"]]).fetchone()

        print(f"Snapshot {snapshot_path}: {total} loaded, {with_departure} with departure")
        if total != expected:
            raise ValueError(f"Expected {expected} distinct predictions, found {total}")

    @task
    def build_models() -> None:
        subprocess.run(
            [str(project / "data/dbt-venv/bin/dbt"), "build",
             "--project-dir", "analytics", "--profiles-dir", "data/dbt"],
            cwd=project,
            check=True,
        )

    check_data(load(ingest())) >> build_models()


mbta_predictions()
