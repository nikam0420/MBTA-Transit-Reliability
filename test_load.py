import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb


LOADER = Path(__file__).resolve().with_name("load.py")


class LoadTests(unittest.TestCase):
    def test_replaying_snapshot_does_not_duplicate_rows(self):
        snapshot = {
            "captured_at": "2025-11-14T13:00:00+00:00",
            "response": {
                "data": [{
                    "id": "test-prediction-1",
                    "relationships": {
                        "route": {"data": {"id": "Red"}},
                        "stop": {"data": {"id": "70061"}},
                        "trip": {"data": {"id": "test-trip-1"}},
                    },
                    "attributes": {
                        "arrival_time": None,
                        "departure_time": "2025-11-14T13:05:00+00:00",
                    },
                }]
            },
        }

        with TemporaryDirectory() as folder:
            project = Path(folder)
            (project / "data").mkdir()
            snapshot_file = project / "snapshot.json"
            snapshot_file.write_text(json.dumps(snapshot), encoding="utf-8")
            command = [sys.executable, str(LOADER), str(snapshot_file)]

            subprocess.run(command, cwd=project, check=True)
            subprocess.run(command, cwd=project, check=True)

            with duckdb.connect(
                str(project / "data/mbta.duckdb"), read_only=True
            ) as db:
                count = db.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]

            self.assertEqual(count, 1)
