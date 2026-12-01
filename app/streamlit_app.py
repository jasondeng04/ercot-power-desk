"""ERCOT Power Desk: the Streamlit app.

Run:  .venv/bin/streamlit run app/streamlit_app.py

Tabs fill in as you finish phases (each TODO tab shows a note until you write it):
  Daily shape                          provided: the worked example to copy from
  Heat map, Hub spreads, Yearly stats  TODO  V1 Phase 3
  Battery                              TODO  V2 Phase 5
  Forecast                             TODO  V3 Phase 8
  Latest                               TODO  V4 Phase 10
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # so Streamlit Cloud can import ercot_desk

import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from ercot_desk import analysis, config  # noqa: E402
from ercot_desk.load_data import load_store  # noqa: E402

st.set_page_config(page_title="ERCOT Power Desk", layout="wide")


@st.cache_data
def get_store() -> pd.DataFrame:
    return load_store()


def tab_daily_shape(store, point, start, end):
    """Provided example: average and median price by hour for the chosen point and dates."""
    profile = pd.DataFrame(
        {
            "mean": analysis.hourly_profile(store, point, start, end),
            "median": analysis.hourly_profile(store, point, start, end, stat="median"),
        }
    )
    fig = px.line(profile, markers=True, labels={"value": "$/MWh", "hour": "Hour beginning (Central)", "variable": ""})
    st.plotly_chart(fig)
    st.caption("When the mean sits above the median, a few very expensive hours are pulling the average up.")


def tab_heat_map(store, point, year):
    """TODO(V1 Phase 3): analysis.month_hour_table(store, point, year) drawn with
    px.imshow(table, color_continuous_scale="RdYlBu_r", aspect="auto",
              labels=dict(x="hour", y="month", color="$/MWh"))."""

    table = analysis.month_hour_table(store, point, year)
    fig = px.imshow(
        table, color_continuous_scale="RdYlBu_r", aspect="auto", labels=dict(x="hour", y="month", color="$/MWh")
    )
    st.plotly_chart(fig)


def tab_spreads(store, point_a, point_b):
    """TODO(V1 Phase 3): px.bar of analysis.spread_by_hour(store, point_a, point_b), a zero line, and one
    sentence (st.write) naming the hours when point_a is most expensive relative to point_b."""
    spread = analysis.spread_by_hour(store, point_a, point_b)
    fig = px.bar(spread, labels={"value": "$/MWh", "hour": "Hour beginning (Central)"})
    fig.add_hline(y=0)
    st.plotly_chart(fig)
    st.write(f"{point_a} is most expensive relative to {point_b} at hour {spread.idxmax()}.")


def tab_yearly(store, point):
    """TODO(V1 Phase 3): st.dataframe(analysis.yearly_stats(store, point)) and px.bar of negative_hours by year."""
    stats = analysis.yearly_stats(store, point)
    st.dataframe(stats)
    fig = px.bar(stats["negative_hours"], labels={"value": "Negative hours", "year": "Year"})
    st.plotly_chart(fig)


def tab_battery(store, point):
    """TODO(V2 Phase 5): st.date_input for one day -> battery.optimize_day on that day's prices
    (analysis.daily_matrix) -> chart price (line) and net (bars); st.metric for the day's revenue.
    Below it, the "battery backtest" rows of reports/results.csv (config.RESULTS_FILE)."""
    raise NotImplementedError


def tab_forecast():
    """TODO(V3 Phase 8): read config.FORECASTS_FILE, keep split == "test", let the user pick a week
    (st.select_slider over the dates), and plot actual price, q50, and the q10-q90 band
    (plotly.graph_objects: two go.Scatter lines for q10 and q90 with fill="tonexty")."""
    raise NotImplementedError


def tab_latest(store):
    """TODO(V4 Phase 10): the last 7 days of prices for config.HUBS (px.line on ts_local),
    plus st.metric for the newest delivery date in the store."""
    raise NotImplementedError


def show(tab_fn, *args, phase: str) -> None:
    try:
        tab_fn(*args)
    except NotImplementedError:
        st.info(f"{phase}: fill in `{tab_fn.__name__}` in app/streamlit_app.py.")


def main() -> None:
    st.title("ERCOT Power Desk")
    st.caption(
        "Day-ahead market prices at ERCOT hubs and load zones (ERCOT report NP4-180-ER). "
        "Hours are hour-beginning, Central Prevailing Time."
    )
    if not config.STORE_FILE.exists():
        st.warning("No data yet: finish notebook v1_1 (it saves data/clean/dam_prices.parquet).")
        return
    store = get_store()
    first, last = store["date"].min().date(), store["date"].max().date()

    with st.sidebar:
        point = st.selectbox("Settlement point", config.ALL_POINTS, index=config.ALL_POINTS.index(config.MAIN_POINT))
        dates = st.date_input(
            "Dates", value=(max(first, last.replace(month=1, day=1)), last), min_value=first, max_value=last
        )
        years = sorted(store["date"].dt.year.unique())
        year = st.selectbox("Year (heat map)", years, index=len(years) - 1)
        compare = st.selectbox("Compare with (spreads)", config.HUBS, index=config.HUBS.index("HB_HOUSTON"))
        st.caption(f"Data: {first} to {last}")
    if len(dates) != 2:
        st.stop()
    start, end = dates

    tabs = st.tabs(["Daily shape", "Heat map", "Hub spreads", "Yearly stats", "Battery", "Forecast", "Latest"])
    with tabs[0]:
        show(tab_daily_shape, store, point, start, end, phase="V1 Phase 2")
    with tabs[1]:
        show(tab_heat_map, store, point, year, phase="V1 Phase 3")
    with tabs[2]:
        show(tab_spreads, store, point, compare, phase="V1 Phase 3")
    with tabs[3]:
        show(tab_yearly, store, point, phase="V1 Phase 3")
    with tabs[4]:
        show(tab_battery, store, point, phase="V2 Phase 5")
    with tabs[5]:
        show(tab_forecast, phase="V3 Phase 8")
    with tabs[6]:
        show(tab_latest, store, phase="V4 Phase 10")


main()
