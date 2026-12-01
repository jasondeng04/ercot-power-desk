"""V1 · Phase 2: the price patterns behind the explorer app, as reusable functions.

Workflow: notebooks/v1_2_price_patterns.ipynb, then run run_tests("test_analysis.py").
All functions take the tidy store (config.STORE_COLUMNS).
"""

import numpy as np
import pandas as pd


def hourly_profile(df: pd.DataFrame, point: str, start=None, end=None, stat: str = "mean") -> pd.Series:
    """Mean (or median, with stat="median") price by hour 0-23 for one point.

    If given, keep only dates from start to end, both inclusive. Index named "hour".
    """
    df = df[df["point"] == point]
    if start is not None:
        df = df[df["date"] >= pd.Timestamp(start)]
    if end is not None:
        df = df[df["date"] <= pd.Timestamp(end)]
    return df.groupby("hour")["price"].agg(stat)


def month_hour_table(df: pd.DataFrame, point: str, year: int | None = None) -> pd.DataFrame:
    """Mean price with months (1-12) as rows and hours (0-23) as columns, for one point.
    If year is given, only that year. This is the heat map."""

    df = df[df["point"] == point]
    if year is not None:
        df = df[df["date"].dt.year == year]
    df = df.pivot_table(index=df["date"].dt.month, columns="hour", values="price", aggfunc="mean")
    return df


def spread_by_hour(df: pd.DataFrame, point_a: str, point_b: str) -> pd.Series:
    """Mean of (price at point_a - price at point_b) by hour 0-23, matching rows on ts_utc."""

    a = df[df["point"] == point_a]
    b = df[df["point"] == point_b]
    combined = pd.merge(a, b, on="ts_utc", suffixes=("_a", "_b"))
    combined["spread"] = combined["price_a"] - combined["price_b"]
    combined = combined.groupby("hour_a")["spread"].mean().rename_axis("hour")
    return combined


def yearly_stats(df: pd.DataFrame, point: str) -> pd.DataFrame:
    """One row per calendar year (index "year") for one point, columns:

    mean, median, p95, max, min, negative_hours (count of price < 0),
    top5_share = sum of prices in that year's top 5% of hours / sum of all that year's prices
    """
    df = df[df["point"] == point]
    df = df.groupby(df["date"].dt.year)["price"].agg(
        mean="mean",
        median="median",
        p95=lambda s: s.quantile(0.95),
        max="max",
        min="min",
        negative_hours=lambda s: s[s < 0].count(),
        top5_share=lambda s: s.nlargest(int(np.ceil(0.05 * len(s)))).sum() / s.sum(),
    )
    return df.rename_axis("year")


def daily_matrix(df: pd.DataFrame, point: str) -> pd.DataFrame:
    """One row per date, exactly 24 columns (hours 0-23) of prices for one point.

    Fall-back day (25 rows): average the two prices for the repeated hour.
    Spring-forward day (23 rows): the missing hour is filled by linear interpolation
    across hours (the average of its two neighbors).
    V2 and V3 work on this table, so every day has the same shape.
    """
    df = df[df["point"] == point]
    df = df.pivot_table(index="date", columns="hour", values="price", aggfunc="mean")
    df = df.reindex(columns=range(24))  # ensure all 24 hours are present
    # fill missing hours by linear interpolation (for spring-forward days)
    df = df.interpolate(axis=1, limit_direction="both")
    return df


def daily_spread(matrix: pd.DataFrame, k: int = 2) -> pd.Series:
    """Per day (row of daily_matrix): mean of the k highest prices - mean of the k lowest.
    A quick proxy for what a k-hour battery could earn before efficiency losses."""

    top = matrix.apply(lambda row: row.nlargest(k).mean(), axis=1)
    bottom = matrix.apply(lambda row: row.nsmallest(k).mean(), axis=1)
    return (top - bottom).rename("daily_spread")
