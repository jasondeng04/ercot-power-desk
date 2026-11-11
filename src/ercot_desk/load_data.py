"""V1 · Phase 1: ERCOT yearly xlsx files -> one tidy, validated price table.

Workflow: notebooks/v1_1_load_all_years.ipynb (your recovered Oct 22 code is the
starting point), then paste the working code here and run run_tests("test_load_data.py").
Inside a function, use its arguments, never notebook variables.
"""

import pandas as pd

from ercot_desk import config


def read_year(path) -> pd.DataFrame:
    """Read one yearly ERCOT xlsx (one sheet per month) into one DataFrame.

    1. pd.read_excel(path, sheet_name=None) returns {sheet name: DataFrame}.
    2. Skip empty sheets. The current year's file has empty Nov/Dec sheets, and
       concatenating them silently turns the price column into text.
    3. Concatenate with ignore_index=True.
    4. Make "Settlement Point Price" float (pd.to_numeric).
    Columns stay as in the file (config.RAW_COLUMNS).
    """
    sheets = pd.read_excel(path, sheet_name=None)
    frames = [d for d in sheets.values() if len(d) > 0]
    raw = pd.concat(frames, ignore_index=True)
    raw["Settlement Point Price"] = pd.to_numeric(raw["Settlement Point Price"])
    return raw


def add_timestamps(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with four new columns:

        Hour             hour-beginning 0-23  (Hour Ending "01:00" -> 0, "24:00" -> 23)
        Date             datetime from "Delivery Date" (format "%m/%d/%Y")
        Timestamp_local  Date + Hour, localized to config.TIMEZONE
        Timestamp_UTC    Timestamp_local converted to UTC

    Daylight saving: on the fall-back day, Hour Ending 02:00 appears twice. The first one
    (Repeated Hour Flag == "N") is still daylight time, so use
    tz_localize(config.TIMEZONE, ambiguous=<flag == "N" as a numpy bool array>).
    On the spring-forward day ERCOT skips Hour Ending 03:00, so no nonexistent times appear.
    """
    df = df.copy()
    df["Hour"] = df["Hour Ending"].str[:2].astype(int) - 1
    df["Date"] = pd.to_datetime(df["Delivery Date"], format="%m/%d/%Y")
    is_distinct = df["Repeated Hour Flag"] == "N"
    df["Timestamp_local"] = df["Date"] + pd.to_timedelta(df["Hour"], unit="h")
    df["Timestamp_local"] = df["Timestamp_local"].dt.tz_localize(config.TIMEZONE, ambiguous=is_distinct.to_numpy())
    df["Timestamp_UTC"] = df["Timestamp_local"].dt.tz_convert("UTC")
    return df


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    """Store schema: exactly config.STORE_COLUMNS, sorted by point then ts_utc, fresh 0..n-1 index.

    point     <- Settlement Point          ts_local <- Timestamp_local
    date      <- Date                      ts_utc   <- Timestamp_UTC
    hour      <- Hour                      price    <- Settlement Point Price
    repeated  <- Repeated Hour Flag == "Y"  (bool)
    """

    df = (
        pd.DataFrame(
            {
                "point": df["Settlement Point"],
                "date": df["Date"],
                "hour": df["Hour"],
                "ts_local": df["Timestamp_local"],
                "ts_utc": df["Timestamp_UTC"],
                "price": df["Settlement Point Price"],
                "repeated": df["Repeated Hour Flag"] == "Y",
            }
        )
        .sort_values(["point", "ts_utc"])
        .reset_index(drop=True)
    )
    return df


def validate(df: pd.DataFrame) -> dict:
    """Check a tidy table. Raise AssertionError with a clear message at the first problem:

      - columns are exactly config.STORE_COLUMNS
      - no missing prices

      - no duplicate (point, ts_utc) pairs
      - every (point, date) has 23, 24 or 25 rows
      - every point has the same number of rows

    Return {"rows": int, "points": int, "first": first date, "last": last date, "days": number of dates}.
    """
    assert list(df.columns) == config.STORE_COLUMNS, f"unexpected columns: {list(df.columns)}"
    assert not df["price"].isna().any(), f"{df['price'].isna().sum()} missing prices"
    assert not df.duplicated(["point", "ts_utc"]).any(), (
        f"{df.duplicated(['point', 'ts_utc']).sum()} duplicate (point, ts_utc) rows"
    )
    assert df.groupby(["point", "date"]).size().isin([23, 24, 25]).all(), (
        "some (point, date) doesn't have 23, 24 or 25 hours"
    )
    assert df.groupby("point").size().nunique() == 1, (
        f"points have different row counts: {df.groupby('point').size().to_dict()}"
    )

    return {
        "rows": len(df),
        "points": df["point"].nunique(),
        "first": df["date"].min(),
        "last": df["date"].max(),
        "days": df["date"].nunique(),
    }


def build_store(years=config.YEARS, raw_dir=config.RAW_DIR) -> pd.DataFrame:
    """read_year -> add_timestamps -> tidy for every year whose <raw_dir>/<year>.xlsx exists,
    concatenate, sort by point then ts_utc with a fresh index, validate, and return it.
    Saving is the caller's job (so tests can run without touching data/)."""

    frames = []
    for year in years:
        path = raw_dir / f"{year}.xlsx"
        if not path.exists():
            continue
        frames.append(tidy(add_timestamps(read_year(path))))
    store = pd.concat(frames, ignore_index=True).sort_values(["point", "ts_utc"]).reset_index(drop=True)
    validate(store)
    return store


def load_store(path=config.STORE_FILE) -> pd.DataFrame:
    """Provided: read the saved store."""
    return pd.read_parquet(path)
