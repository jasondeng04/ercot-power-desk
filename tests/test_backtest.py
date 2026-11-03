"""V2 Phase 5 tests: src/ercot_desk/backtest.py"""

import numpy as np
import pandas as pd
import pytest

from ercot_desk.backtest import capture_rate, perfect_foresight, persistence, run_backtest, schedule_revenue
from ercot_desk.battery import BatterySpec, optimize_day


def small_matrix(days=6, seed=0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    shape = 30 + 25 * np.sin((np.arange(24) - 8) / 24 * 2 * np.pi)
    values = shape[None, :] + rng.normal(0, 6, (days, 24))
    dates = pd.date_range("2025-06-01", periods=days, freq="D", name="date")
    return pd.DataFrame(values, index=dates, columns=pd.RangeIndex(24, name="hour"))


def test_schedule_revenue():
    assert schedule_revenue([1, -1, 0], [50, 20, 99]) == pytest.approx(30.0)
    assert isinstance(schedule_revenue(np.array([1.0]), np.array([2.0])), float)


def test_persistence(price_matrix):
    d = price_matrix.index[5]
    np.testing.assert_allclose(persistence(price_matrix, d), price_matrix.iloc[4].to_numpy())
    assert persistence(price_matrix, price_matrix.index[0]) is None


def test_persistence_needs_the_previous_calendar_day(price_matrix):
    gappy = price_matrix.drop(price_matrix.index[10])
    assert persistence(gappy, price_matrix.index[11]) is None


def test_run_backtest_perfect_foresight():
    m = small_matrix()
    res = run_backtest(m, perfect_foresight, BatterySpec())
    assert res.index.name == "date" and list(res.index) == list(m.index)
    expected = [optimize_day(m.loc[d].to_numpy(), BatterySpec())["revenue"].sum() for d in m.index]
    np.testing.assert_allclose(res["revenue"], expected, atol=1e-4)
    assert (res["forecast_mae"] == 0).all()


def test_run_backtest_persistence_and_dates():
    m = small_matrix()
    res = run_backtest(m, persistence, BatterySpec(), start=m.index[2], end=m.index[4])
    assert list(res.index) == list(m.index[2:5])
    pf = run_backtest(m, perfect_foresight, BatterySpec(), start=m.index[2], end=m.index[4])
    assert (res["revenue"] <= pf["revenue"] + 1e-6).all(), "nothing beats perfect foresight"
    assert (res["forecast_mae"] > 0).all()


def test_capture_rate():
    a = pd.Series([10.0, 20.0, 30.0], index=pd.date_range("2025-01-01", periods=3))
    pf = pd.Series([20.0, 40.0], index=pd.date_range("2025-01-02", periods=2))
    assert capture_rate(a, pf) == pytest.approx(50 / 60)
