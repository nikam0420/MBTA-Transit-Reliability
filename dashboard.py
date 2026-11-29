from pathlib import Path

import altair as alt
import duckdb
import pandas as pd
import streamlit as st


DATABASE = Path(__file__).resolve().parent / "data" / "mbta.duckdb"

st.set_page_config(page_title="MBTA Prediction Monitor", layout="wide")
st.title("MBTA Prediction Monitor")
st.write("Explore how Red Line departure estimates changed between captures.")

def show_prediction_revisions():
    left, right = st.columns(2)
    minimum = left.number_input("Minimum comparable pairs", min_value=1, value=10)
    measure = right.selectbox("Rank stops by", ["Revision rate", "Median change size"])

    if use_demo:
        stops = pd.read_csv(
            DEMO_DATA / "stop_revision_summary.csv", dtype={"stop_id": str}
        )
        stops = stops[stops["compared_pairs"] >= minimum]
    else:
        if not DATABASE.is_file():
            st.error("Load a snapshot and run dbt build to use the local database.")
            return

        try:
            with duckdb.connect(str(DATABASE), read_only=True) as db:
                stops = db.execute("""
                    SELECT stop_id, compared_pairs, changed_pairs,
                           pct_changed, median_change_seconds
                    FROM analytics.stop_revision_summary
                    WHERE compared_pairs >= ?
                """, [minimum]).df()
        except duckdb.Error as error:
            st.error(f"Could not read the dbt summary: {error}")
            return

    if stops.empty:
        st.info("No stops meet this sample-size threshold. Try a lower minimum.")
        return

    if measure == "Revision rate":
        metric = "pct_changed"
        axis = alt.X(
            "pct_changed:Q",
            title="Comparable pairs revised (%)",
            scale=alt.Scale(domain=[0, 100]),
        )
    else:
        metric = "median_change_seconds"
        axis = alt.X("median_change_seconds:Q", title="Median absolute change (seconds)")

    top_stops = (
        stops.dropna(subset=[metric])
        .sort_values([metric, "compared_pairs", "stop_id"], ascending=[False, False, True])
        .head(10)
    )

    if top_stops.empty:
        st.info("None of the eligible stops had a changed estimate.")
        return

    chart = alt.Chart(top_stops).mark_bar(color="#C92939").encode(
        x=axis,
        y=alt.Y("stop_id:N", sort=top_stops["stop_id"].tolist(), title="Stop ID"),
        tooltip=[
            alt.Tooltip("stop_id:N", title="Stop"),
            alt.Tooltip("compared_pairs:Q", title="Comparable pairs"),
            alt.Tooltip("changed_pairs:Q", title="Changed pairs"),
            alt.Tooltip("pct_changed:Q", title="Revised (%)"),
            alt.Tooltip("median_change_seconds:Q", title="Median change (seconds)"),
        ],
    ).properties(height=340)

    st.altair_chart(chart)
    st.caption("Median change size uses only pairs where the estimate changed.")
    st.dataframe(top_stops, hide_index=True)


def show_observed_service():
    csv_file = (
        DEMO_DATA / "shawmut_headways.csv"
        if use_demo
        else DATABASE.parent / "lamp" / "shawmut_headways.csv"
    )
    st.subheader("Shawmut · Southbound")

    if not csv_file.is_file():
        st.info("Export data/lamp/shawmut_headways.csv to display this view.")
        return

    headways = pd.read_csv(csv_file)
    labels = {"median_minutes": "Median", "p90_minutes": "P90"}
    chart_data = headways.melt(
        id_vars=["service_day", "gaps_measured"],
        value_vars=list(labels),
        var_name="measure",
        value_name="minutes",
    )
    chart_data["measure"] = chart_data["measure"].map(labels)

    chart = alt.Chart(chart_data).mark_bar().encode(
        x=alt.X("service_day:O", title="Service day"),
        xOffset="measure:N",
        y=alt.Y("minutes:Q", title="Departure gap (minutes)"),
        color=alt.Color(
            "measure:N",
            title="Measure",
            scale=alt.Scale(domain=["Median", "P90"], range=["#4879AA", "#C92939"]),
        ),
        tooltip=[
            alt.Tooltip("service_day:O", title="Service day"),
            alt.Tooltip("measure:N", title="Measure"),
            alt.Tooltip("minutes:Q", title="Gap (minutes)", format=".1f"),
            alt.Tooltip("gaps_measured:Q", title="Measured gaps"),
        ],
    ).properties(height=300)

    st.altair_chart(chart)
    st.caption("P90 is the gap at or below which about 90% of measured gaps fell.")
    st.dataframe(headways, hide_index=True)


DEMO_DATA = DATABASE.parent.parent / "demo_data"
use_demo = st.sidebar.radio(
    "Data source", ["Demo snapshot", "Local database"]
) == "Demo snapshot"

if use_demo:
    st.caption("Demo mode uses saved MBTA analysis data.")

predictions_tab, service_tab = st.tabs(["Prediction revisions", "Observed service"])

with predictions_tab:
    show_prediction_revisions()

with service_tab:
    show_observed_service()
