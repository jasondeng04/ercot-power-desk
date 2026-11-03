"""Shared test setup. Provided.

Tests use tiny hand-made tables, never your real files, so they run in seconds.
A function that still raises NotImplementedError is reported as SKIPPED
("not implemented yet") instead of FAILED, so the test list doubles as a to-do list.
Mild spoiler: store_df below builds timestamps the other way round (from UTC);
do V1 step 2 before reading it.
"""

import numpy as np
import pandas as pd
import pytest

TZ = "America/Chicago"


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if call.excinfo is not None and call.excinfo.errisinstance(NotImplementedError):
        line = (item.location[1] or 0) + 1
        report.outcome = "skipped"
        report.longrepr = (str(item.path), line, f"Skipped: not implemented yet ({call.excinfo.value})")
    return report


def _raw_day(date: str, points, hour_endings, flags=None, base=20.0) -> pd.DataFrame:
    rows = []
    flags = flags or ["N"] * len(hour_endings)
    for i, (he, flag) in enumerate(zip(hour_endings, flags, strict=True)):
        for j, point in enumerate(points):
            rows.append({"Delivery Date": date, "Hour Ending": he, "Repeated Hour Flag": flag,
                         "Settlement Point": point, "Settlement Point Price": base + i + 0.5 * j})
    return pd.DataFrame(rows)


HE_24 = [f"{h:02d}:00" for h in range(1, 25)]
HE_SPRING = [he for he in HE_24 if he != "03:00"]  # ERCOT skips hour ending 03:00
HE_FALL = HE_24[:2] + ["02:00"] + HE_24[2:]  # hour ending 02:00 twice
FLAGS_FALL = ["N", "N", "Y"] + ["N"] * 22


@pytest.fixture
def raw_rows() -> pd.DataFrame:
    """Raw xlsx-style rows: a normal day, the spring-forward day and the fall-back day, 2 points."""
    points = ["HB_HOUSTON", "HB_WEST"]
    return pd.concat([
        _raw_day("03/08/2025", points, HE_24),
        _raw_day("03/09/2025", points, HE_SPRING),
        _raw_day("11/02/2025", points, HE_FALL, FLAGS_FALL),
    ], ignore_index=True)


@pytest.fixture
def xlsx_path(tmp_path, raw_rows):
    """A yearly file with a March sheet, a November sheet and an EMPTY December sheet."""
    path = tmp_path / "2025.xlsx"
    with pd.ExcelWriter(path) as writer:
        raw_rows[raw_rows["Delivery Date"].str.startswith("03")].to_excel(writer, sheet_name="Mar", index=False)
        raw_rows[raw_rows["Delivery Date"].str.startswith("11")].to_excel(writer, sheet_name="Nov", index=False)
        raw_rows.head(0).to_excel(writer, sheet_name="Dec", index=False)
    return path


@pytest.fixture
def store_df() -> pd.DataFrame:
    """Tidy store, 2 points, local dates 2024-12-30 .. 2025-03-12 (crosses New Year and spring-forward).

    HB_HOUSTON price = 20 + 10 * hour / 23 + (day of year % 7);  HB_WEST = HOUSTON + (hour - 12).
    """
    start = pd.Timestamp("2024-12-30", tz=TZ).tz_convert("UTC")
    end = pd.Timestamp("2025-03-13", tz=TZ).tz_convert("UTC") - pd.Timedelta(hours=1)
    ts_utc = pd.date_range(start, end, freq="h")
    ts_local = ts_utc.tz_convert(TZ)
    base = pd.DataFrame({
        "date": ts_local.tz_localize(None).normalize(),
        "hour": ts_local.hour,
        "ts_local": ts_local,
        "ts_utc": ts_utc,
        "repeated": False,
    })
    hou = base.assign(point="HB_HOUSTON", price=20 + 10 * base["hour"] / 23 + base["date"].dt.dayofyear % 7)
    west = hou.assign(point="HB_WEST", price=hou["price"] + (hou["hour"] - 12))
    df = pd.concat([hou, west], ignore_index=True)
    return df[["point", "date", "hour", "ts_local", "ts_utc", "price", "repeated"]].sort_values(
        ["point", "ts_utc"]).reset_index(drop=True)


@pytest.fixture
def price_matrix() -> pd.DataFrame:
    """daily_matrix-style table: 40 days x 24 hours, price = 100 * day_index + hour."""
    dates = pd.date_range("2025-01-01", periods=40, freq="D", name="date")
    values = 100 * np.arange(40)[:, None] + np.arange(24)[None, :]
    return pd.DataFrame(values.astype(float), index=dates, columns=pd.RangeIndex(24, name="hour"))
