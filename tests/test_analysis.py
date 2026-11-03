"""V1 Phase 2 tests: src/ercot_desk/analysis.py"""

import numpy as np
import pandas as pd
import pytest

from ercot_desk.analysis import (
    daily_matrix,
    daily_spread,
    hourly_profile,
    month_hour_table,
    spread_by_hour,
    yearly_stats,
)


def test_hourly_profile(store_df):
    prof = hourly_profile(store_df, "HB_HOUSTON")
    assert list(prof.index) == list(range(24)) and prof.index.name == "hour"
    hou = store_df[store_df["point"] == "HB_HOUSTON"]
    assert prof.loc[5] == pytest.approx(hou.loc[hou["hour"] == 5, "price"].mean())


def test_hourly_profile_dates_and_median(store_df):
    prof = hourly_profile(store_df, "HB_HOUSTON", start="2025-01-01", end="2025-01-07", stat="median")
    hou = store_df[(store_df["point"] == "HB_HOUSTON") & store_df["date"].between("2025-01-01", "2025-01-07")]
    assert prof.loc[0] == pytest.approx(hou.loc[hou["hour"] == 0, "price"].median())


def test_month_hour_table(store_df):
    t = month_hour_table(store_df, "HB_HOUSTON")
    assert sorted(t.index) == [1, 2, 3, 12] and list(t.columns) == list(range(24))
    t25 = month_hour_table(store_df, "HB_HOUSTON", year=2025)
    assert sorted(t25.index) == [1, 2, 3]


def test_spread_by_hour(store_df):
    s = spread_by_hour(store_df, "HB_WEST", "HB_HOUSTON")
    np.testing.assert_allclose(s.to_numpy(), np.arange(24) - 12)


def test_yearly_stats(store_df):
    t = yearly_stats(store_df, "HB_HOUSTON")
    assert list(t.index) == [2024, 2025]
    assert {"mean", "median", "p95", "max", "min", "negative_hours", "top5_share"} <= set(t.columns)
    p = store_df[(store_df["point"] == "HB_HOUSTON") & (store_df["date"].dt.year == 2025)]["price"]
    assert t.loc[2025, "max"] == pytest.approx(p.max())
    top = p.sort_values(ascending=False).head(int(np.ceil(0.05 * len(p))))
    assert t.loc[2025, "top5_share"] == pytest.approx(top.sum() / p.sum(), rel=0.02)
    assert t.loc[2025, "negative_hours"] == 0


def _dst_rows() -> pd.DataFrame:
    fall_hours = [0, 1, 1] + list(range(2, 24))
    fall_prices = [0.0, 1.0, 3.0] + [float(h) for h in range(2, 24)]
    spring_hours = [h for h in range(24) if h != 2]
    rows = [{"point": "HB_WEST", "date": pd.Timestamp("2025-11-02"), "hour": h, "price": p}
            for h, p in zip(fall_hours, fall_prices, strict=True)]
    rows += [{"point": "HB_WEST", "date": pd.Timestamp("2025-03-09"), "hour": h, "price": float(h)}
             for h in spring_hours]
    return pd.DataFrame(rows)


def test_daily_matrix_shape(store_df):
    m = daily_matrix(store_df, "HB_HOUSTON")
    assert m.shape == (store_df["date"].nunique(), 24)
    assert list(m.columns) == list(range(24)) and m.index.is_monotonic_increasing
    assert not m.isna().any().any()


def test_daily_matrix_dst():
    m = daily_matrix(_dst_rows(), "HB_WEST")
    assert m.loc["2025-11-02", 1] == pytest.approx(2.0), "repeated hour: average of 1 and 3"
    assert m.loc["2025-03-09", 2] == pytest.approx(2.0), "missing hour: between hours 1 and 3"


def test_daily_spread(price_matrix):
    s1 = daily_spread(price_matrix, k=1)
    assert (s1 == 23).all()
    s2 = daily_spread(price_matrix, k=2)
    assert (s2 == 22).all()
