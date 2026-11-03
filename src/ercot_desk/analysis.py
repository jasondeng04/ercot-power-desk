"""V1 · Phase 2: the price patterns behind the explorer app, as reusable functions.

Workflow: notebooks/v1_2_price_patterns.ipynb, then run run_tests("test_analysis.py").
All functions take the tidy store (config.STORE_COLUMNS).
"""

import pandas as pd


def hourly_profile(df: pd.DataFrame, point: str, start=None, end=None, stat: str = "mean") -> pd.Series:
    """Mean (or median, with stat="median") price by hour 0-23 for one point.

    If given, keep only dates from start to end, both inclusive. Index named "hour".
    """
    raise NotImplementedError("V1 Phase 2: notebook v1_2 step 1")


def month_hour_table(df: pd.DataFrame, point: str, year: int | None = None) -> pd.DataFrame:
    """Mean price with months (1-12) as rows and hours (0-23) as columns, for one point.
    If year is given, only that year. This is the heat map."""
    raise NotImplementedError("V1 Phase 2: notebook v1_2 step 2")


def spread_by_hour(df: pd.DataFrame, point_a: str, point_b: str) -> pd.Series:
    """Mean of (price at point_a - price at point_b) by hour 0-23, matching rows on ts_utc."""
    raise NotImplementedError("V1 Phase 2: notebook v1_2 step 3")


def yearly_stats(df: pd.DataFrame, point: str) -> pd.DataFrame:
    """One row per calendar year (index "year") for one point, columns:

        mean, median, p95, max, min, negative_hours (count of price < 0),
        top5_share = sum of prices in that year's top 5% of hours / sum of all that year's prices
    """
    raise NotImplementedError("V1 Phase 2: notebook v1_2 step 4")


def daily_matrix(df: pd.DataFrame, point: str) -> pd.DataFrame:
    """One row per date, exactly 24 columns (hours 0-23) of prices for one point.

    Fall-back day (25 rows): average the two prices for the repeated hour.
    Spring-forward day (23 rows): the missing hour is filled by linear interpolation
    across hours (the average of its two neighbors).
    V2 and V3 work on this table, so every day has the same shape.
    """
    raise NotImplementedError("V1 Phase 2: notebook v1_2 step 5")


def daily_spread(matrix: pd.DataFrame, k: int = 2) -> pd.Series:
    """Per day (row of daily_matrix): mean of the k highest prices - mean of the k lowest.
    A quick proxy for what a k-hour battery could earn before efficiency losses."""
    raise NotImplementedError("V1 Phase 2: notebook v1_2 step 6")
