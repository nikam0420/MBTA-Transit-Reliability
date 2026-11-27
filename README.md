# MBTA Transit Reliability Pipeline

A Python and DuckDB pipeline that collects Red Line predictions from the MBTA
API, loads them into a local database, and calculates how far ahead each
departure was predicted when the snapshot was captured.

## Run locally

```bash
python3 -m pip install -r requirements.txt
python3 ingest.py --route Red --limit 10
```

Copy the JSON path printed by `ingest.py` and use it in place of
`PATH_TO_SNAPSHOT` below:

```bash
python3 load.py PATH_TO_SNAPSHOT
python3 analyze.py
```

Reloading the same snapshot skips duplicate predictions. The analysis reports
minutes from capture to predicted departure. Measuring actual on-time
performance requires scheduled and observed departure times.
