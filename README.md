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

## Sample analysis

On November 27, 2026, I collected two Red Line prediction snapshots about
30 seconds apart. Each snapshot contained 100 predictions.

- 89 prediction IDs appeared in both snapshots.
- 64 matched predictions had a departure estimate in both snapshots and
  changed between captures.
- The largest absolute revision was 58 seconds. The five rows with the
  largest revisions all moved earlier and belonged to the same trip
  (`77909814`) at different stops.

The comparison measures revisions to the MBTA's departure estimates.
Measuring on-time performance requires scheduled and observed departure times.

## Collect and compare snapshots

Run ingestion and loading together from the project folder:

```bash
bash pipeline.sh
```

Once at least two snapshots are loaded, compare the two newest captures:

```bash
python3 compare.py
```

## Check data quality

Run `python3 check_data.py` from the project folder to see the total
predictions, available departure estimates, and missing departure estimates
for each loaded snapshot. Capture times are displayed in Eastern Time.

For the departure revision rate, divide the number of changed estimates
by the number of matched pairs with a departure estimate in both snapshots.
