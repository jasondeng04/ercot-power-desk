"""V1 Phase 1 tests: src/ercot_desk/load_data.py"""

import pandas as pd
import pytest

from ercot_desk import config
from ercot_desk.load_data import add_timestamps, build_store, read_year, tidy, validate


def test_read_year_skips_empty_sheets(xlsx_path, raw_rows):
    df = read_year(xlsx_path)
    assert len(df) == len(raw_rows)
    assert list(df.columns) == config.RAW_COLUMNS
    assert pd.api.types.is_float_dtype(df["Settlement Point Price"]), "price must be float, even with empty sheets"


def test_add_timestamps_hours(raw_rows):
    out = add_timestamps(raw_rows)
    assert out["Hour"].min() == 0 and out["Hour"].max() == 23
    assert (out.loc[raw_rows["Hour Ending"] == "24:00", "Hour"] == 23).all()
    assert pd.api.types.is_datetime64_any_dtype(out["Date"])


def test_fall_back_day(raw_rows):
    out = add_timestamps(raw_rows)
    day = out[(out["Settlement Point"] == "HB_HOUSTON") & (out["Delivery Date"] == "11/02/2025")]
    assert len(day) == 25
    assert day["Timestamp_UTC"].is_unique, "the repeated hour must map to two different UTC times"
    he02 = day[day["Hour Ending"] == "02:00"].sort_values("Repeated Hour Flag")
    first, second = he02["Timestamp_UTC"].tolist()  # flag N, then Y
    assert first == pd.Timestamp("2025-11-02 06:00", tz="UTC"), "first 01:00 is daylight time (UTC-5)"
    assert second == pd.Timestamp("2025-11-02 07:00", tz="UTC"), "repeated 01:00 is standard time (UTC-6)"


def test_spring_forward_day(raw_rows):
    out = add_timestamps(raw_rows)
    day = out[(out["Settlement Point"] == "HB_HOUSTON") & (out["Delivery Date"] == "03/09/2025")]
    assert len(day) == 23
    gaps = day["Timestamp_UTC"].sort_values().diff().dropna()
    assert (gaps == pd.Timedelta(hours=1)).all(), "UTC hours should be consecutive, no gap, no overlap"
    assert day.loc[day["Hour Ending"] == "04:00", "Timestamp_UTC"].iloc[0] == pd.Timestamp("2025-03-09 08:00", tz="UTC")


def test_add_timestamps_local_timezone(raw_rows):
    out = add_timestamps(raw_rows)
    assert str(out["Timestamp_local"].dt.tz) == config.TIMEZONE
    assert str(out["Timestamp_UTC"].dt.tz) == "UTC"


def test_add_timestamps_does_not_modify_input(raw_rows):
    before = raw_rows.copy()
    add_timestamps(raw_rows)
    pd.testing.assert_frame_equal(raw_rows, before)


def test_tidy_schema(raw_rows):
    out = tidy(add_timestamps(raw_rows))
    assert list(out.columns) == config.STORE_COLUMNS
    assert out["repeated"].dtype == bool and out["repeated"].sum() == 2
    assert out.index.equals(pd.RangeIndex(len(out)))
    assert out["point"].is_monotonic_increasing
    for _, part in out.groupby("point"):
        assert part["ts_utc"].is_monotonic_increasing


def test_validate_ok(raw_rows):
    summary = validate(tidy(add_timestamps(raw_rows)))
    assert summary["rows"] == len(raw_rows) and summary["points"] == 2 and summary["days"] == 3


@pytest.mark.parametrize("breakage", ["duplicate", "missing_price", "short_day"])
def test_validate_catches_problems(raw_rows, breakage):
    good = tidy(add_timestamps(raw_rows))
    if breakage == "duplicate":
        bad = pd.concat([good, good.iloc[[0]]], ignore_index=True)
    elif breakage == "missing_price":
        bad = good.copy()
        bad.loc[5, "price"] = float("nan")
    else:
        bad = good.drop(index=[0, 1]).reset_index(drop=True)
    with pytest.raises(AssertionError):
        validate(bad)


def test_build_store(tmp_path, raw_rows):
    march = raw_rows[raw_rows["Delivery Date"].str.startswith("03")]
    earlier = march.assign(**{"Delivery Date": march["Delivery Date"].str.replace("2025", "2024")})
    earlier = earlier[earlier["Delivery Date"] == "03/08/2024"]
    for year, frame in [(2024, earlier), (2025, raw_rows)]:
        with pd.ExcelWriter(tmp_path / f"{year}.xlsx") as writer:
            frame.to_excel(writer, sheet_name="Data", index=False)
    store = build_store(years=[2024, 2025, 2026], raw_dir=tmp_path)  # no 2026 file: skip it
    assert list(store.columns) == config.STORE_COLUMNS
    assert set(store["date"].dt.year) == {2024, 2025}
    assert len(store) == len(earlier) + len(raw_rows)
    assert store.index.equals(pd.RangeIndex(len(store)))
