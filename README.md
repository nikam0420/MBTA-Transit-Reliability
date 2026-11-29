# MBTA Transit Reliability Pipeline

**[Try the interactive dashboard](https://mbta-transit-reliability-fqrjxhrbnryrjbpawr83av.streamlit.app)**

An end-to-end data engineering project that collects MBTA Red Line departure
predictions, validates and stores snapshots in DuckDB, and uses dbt to measure
how estimates change over time. The Streamlit dashboard also compares observed
train spacing using historical MBTA performance data.

**Sample finding:** At southbound Shawmut, the 90th-percentile gap between
departures was 22.0 minutes on November 14, 2025, and 18.2 minutes on
November 17, 2025. The comparison covers those two service days.

The hosted dashboard uses saved analysis data.

## Dashboard preview

### Prediction revisions

![Red Line stops ranked by median absolute change in predicted departure times](./mbta_project.png)

### Observed service

![Median and 90th-percentile departure gaps at southbound Shawmut on November 14 and 17, 2025](./MBTA.png)

## Architecture

```mermaid
flowchart TD
    API["MBTA V3 API"] --> Ingest["Ingest predictions"]
    Ingest --> JSON["Raw JSON snapshot"]
    JSON --> Load["Load into DuckDB"]
    Load --> Check["Validate snapshot row count"]
    Check --> Dbt["Build and test dbt views"]
    Dbt --> Local["Streamlit local mode"]
    Dbt --> CSV["Export and bundle demo CSVs"]
    LAMP["MBTA LAMP historical data"] --> CSV
    CSV --> Hosted["Hosted Streamlit demo"]
```

Airflow runs four tasks in order: `ingest`, `load`, `check_data`, and
`build_models`. It passes the snapshot path between the first three tasks,
so validation checks the exact capture that was loaded.

The dbt views summarize how departure estimates change between captures.
The historical analysis uses MBTA LAMP data to measure observed gaps between
departures. The hosted dashboard reads saved CSVs for both views.

## Quick start · Run the dashboard locally
The dashboard opens in **Demo snapshot** mode using the CSVs included in
this repository. You can explore both tabs without setting up Airflow, dbt,
or a local database.

## Run the data pipeline locally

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

## Run with logging

From the project folder, run:

    bash run_logged.sh
    tail -n 10 data/pipeline.log

The wrapper logs the snapshot path, DuckDB row count, and run outcome.
It also returns the pipeline's exit code to the scheduler.

I verified both an on-demand run and an automatic run on a five-minute
macOS launchd schedule. The first automatic run loaded 100 predictions
and brought the local DuckDB database to 1,020 rows.

## Testing and reliability

| Check | Verified result |
|---|---|
| Clean-copy run | Created a fresh DuckDB database and loaded 100 Red Line predictions. |
| Airflow run | Loaded and validated a snapshot of 10 predictions. |
| Snapshot replay | Reran the load for the same snapshot. The DuckDB total stayed at 1,230 rows. |
| Missing input | The load failed and Airflow blocked downstream validation, which recorded zero attempts. |
| dbt reconciliation | The detail and stop-level views matched at 696 comparable pairs and 587 changed estimates. |

## Data sources and limitations

| Source | How this project uses it |
|---|---|
| [MBTA V3 API](https://api-v3.mbta.com/docs/swagger) | Collects Red Line departure predictions and compares estimates for the same prediction across captures. |
| [MBTA LAMP Subway Performance Data](https://performancedata.mbta.com/) | Measures observed gaps between southbound departures at Shawmut on November 14 and November 17, 2025. |

Prediction revisions show how often departure estimates changed and by how
much. Estimating forecast accuracy would require matching those predictions
to observed departures.

The Shawmut comparison covers two service days. A longer study would be
needed to assess recurring patterns. The hosted dashboard displays saved
results from the CSV files in `demo_data/`.

## Repository guide

| Path | What to look at |
|---|---|
| [`ingest.py`](ingest.py) and [`load.py`](load.py) | Fetch MBTA predictions, save raw JSON, and load snapshots into DuckDB with duplicate protection. |
| [`dags/`](dags/) | Airflow workflow for ingestion, loading, validation, and the dbt build. |
| [`analytics/`](analytics/) | dbt models and data tests for departure prediction revisions. |
| [`analyze_headways.py`](analyze_headways.py) | Compares observed and scheduled Red Line departure gaps using historical MBTA data. |
| [`dashboard.py`](dashboard.py) | Streamlit dashboard for prediction revisions and observed service. |
| [`demo_data/`](demo_data/) | Saved CSV results used by the hosted dashboard. |

## Verification

- Clean-copy run: started with the committed files and an empty database.
  The pipeline created the database and loaded 100 Red Line predictions.
- Data quality: 94 of the 100 predictions in that run had a departure
  estimate. The other 6 were counted as missing.
- Duplicate prevention: replayed the second snapshot in the original
  database and verified that the row count stayed at 20.
- Scheduling: verified that macOS launchd started a run automatically
  on a five-minute interval and that the load completed successfully.

## Historical Red Line headway analysis

Headway is the time between consecutive departures. This report compares
observed and scheduled Red Line headways by station and direction for one
service day.

Download the MBTA LAMP file and run the report from the project folder:

    mkdir -p data/lamp
    curl -fSL 'https://performancedata.mbta.com/lamp/subway-on-time-performance-v1/2025-11-14-subway-on-time-performance-v1.parquet' -o data/lamp/2025-11-14.parquet
    python3 analyze_headways.py data/lamp/2025-11-14.parquet

The percentage uses only gaps with both an observed and a scheduled value.
The report also shows the number of matched gaps so readers can judge the
sample size behind each percentage. Results describe November 14, 2025.

### Two-day example: Southbound Shawmut

| Service day | Measured gaps | Median gap | P90 gap |
|---|---:|---:|---:|
| 2025-11-14 | 97 | 11.2 min | 22.0 min |
| 2025-11-17 | 103 | 9.9 min | 18.2 min |

The median observed departure gap was 1.3 minutes shorter on November 17,
and the 90th-percentile gap was 3.8 minutes shorter. These results describe
southbound service at Shawmut on the two sampled days.

## Local Airflow workflow

The mbta_predictions DAG runs three tasks in order: ingest, load, and
check_data. The ingest task saves a raw JSON snapshot. Airflow passes the
snapshot path to the loader and then to the check, which verifies the
distinct prediction count for that capture in DuckDB.

With Airflow 3.4.0 installed in a Python 3.12 virtual environment, run
these commands from the project folder:

    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export AIRFLOW_HOME="$PWD/data/airflow"
    export AIRFLOW__API__HOST=127.0.0.1
    mkdir -p "$AIRFLOW_HOME/dags"
    cp dags/mbta_predictions.py "$AIRFLOW_HOME/dags/"
    airflow standalone

Open http://127.0.0.1:8080, unpause mbta_predictions, and trigger one run.
In the first verified run, all three tasks succeeded. The check reported
10 predictions loaded and 10 with departure estimates.

### Airflow replay verification

I cleared the load task and its downstream check for a successful run.
Airflow reused the original 10-prediction JSON snapshot. The second load
succeeded, the downstream check passed, and the DuckDB row count stayed
at 1,230. This verified that replaying the snapshot inserted no duplicates.

### Airflow failure verification

In a separate test DAG, I passed a missing snapshot path to the load
task. Airflow marked load as Failed and check_data as Upstream Failed.
The validation task had zero attempts, confirming that Airflow blocked
it when its upstream dependency failed.

## dbt analytics models

The Python loader writes raw predictions to main.predictions. dbt builds
two DuckDB views from that table:

- analytics.prediction_revisions compares departure estimates across
  observations of the same prediction.
- analytics.stop_revision_summary reports the share of comparable
  estimates that changed and the median size of those changes by stop.

Install dbt-duckdb in a Python 3.12 virtual environment alongside the
dependencies in requirements.txt. Create data/dbt/profiles.yml with a
profile named mbta_analytics and a target that uses type: duckdb,
schema: analytics, and the absolute path to data/mbta.duckdb. Load a
snapshot first so the source table exists.

From the project folder, run:

    dbt build --project-dir analytics --profiles-dir data/dbt

The build runs both models and three data tests covering missing stop
IDs, duplicate stop IDs, and invalid revision percentages.

## Interactive dashboard

From the project folder, with Python 3.12:

    python3 -m venv .venv-dashboard
    .venv-dashboard/bin/python -m pip install -r requirements-dashboard.txt
    .venv-dashboard/bin/python -m streamlit run dashboard.py --server.address 127.0.0.1

Demo snapshot mode opens with saved MBTA results and needs no local database.
Use the prediction tab to compare revision frequency and median change size
by stop. The observed service tab shows median and P90 departure gaps at
southbound Shawmut across two service days.

Local database mode uses the dbt views in data/mbta.duckdb and the Shawmut
CSV exported to data/lamp/shawmut_headways.csv.
