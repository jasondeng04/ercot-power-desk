"""V2 · Phase 5 and V3 · Phase 8: run battery strategies day by day and score them
against perfect foresight.

Workflow: notebooks/v2_2_backtest.ipynb, then run run_tests("test_backtest.py").
`matrix` is daily_matrix(...) from analysis.py: one row per date, 24 hourly prices.
"""

import numpy as np  # noqa: F401  (you'll need it)
import pandas as pd

from ercot_desk.battery import DEFAULT_SPEC, BatterySpec, optimize_day  # noqa: F401  (used in run_backtest)


def schedule_revenue(net, prices) -> float:
    """Revenue of a schedule at the given prices: sum of price * net. Returns a float."""
    raise NotImplementedError("V2 Phase 5: notebook v2_2 step 1")


def perfect_foresight(matrix: pd.DataFrame, date) -> np.ndarray:
    """Provided: the 'forecast' that is the actual prices: the ceiling no strategy can beat."""
    return matrix.loc[date].to_numpy(dtype=float)


def persistence(matrix: pd.DataFrame, date):
    """Forecast for `date` = the previous calendar day's 24 prices (a numpy array).
    Return None if the previous day isn't in the matrix."""
    raise NotImplementedError("V2 Phase 5: notebook v2_2 step 2")


def run_backtest(matrix: pd.DataFrame, forecast_fn, spec: BatterySpec = DEFAULT_SPEC,
                 start=None, end=None) -> pd.DataFrame:
    """Simulate a forecast-driven battery, day by day.

    For each date D in matrix (from start to end, inclusive, if given):
        forecast = forecast_fn(matrix, D)          -> skip the day if it's None
        schedule = optimize_day(forecast, spec)    (plan on the forecast...)
        revenue  = schedule_revenue(schedule["net"], actual prices of D)   (...earn the actual)
    Return a DataFrame indexed by date (index name "date") with columns
    revenue and forecast_mae (mean absolute error of the forecast that day).
    """
    raise NotImplementedError("V2 Phase 5: notebook v2_2 step 2")


def capture_rate(strategy_revenue: pd.Series, pf_revenue: pd.Series) -> float:
    """Total strategy revenue / total perfect-foresight revenue, over the dates both have."""
    raise NotImplementedError("V2 Phase 5: notebook v2_2 step 4")
