"""V3 tests: src/ercot_desk/forecast.py"""

import numpy as np
import pandas as pd
import pytest

from ercot_desk.forecast import (
    FEATURES,
    coverage,
    empirical_quantile_baseline,
    fit_quantile_models,
    make_features,
    pinball_loss,
    predict_quantiles,
    qname,
    split_by_date,
)


def test_qname():
    assert [qname(q) for q in (0.1, 0.5, 0.9)] == ["q10", "q50", "q90"]


def test_pinball_loss():
    assert pinball_loss([100.0], [80.0], 0.9) == pytest.approx(18.0), "under-forecast by 20 costs 0.9 * 20"
    assert pinball_loss([100.0], [120.0], 0.9) == pytest.approx(2.0), "over-forecast by 20 costs 0.1 * 20"
    assert pinball_loss([100.0, 100.0], [80.0, 120.0], 0.5) == pytest.approx(10.0)
    assert isinstance(pinball_loss(np.array([1.0]), np.array([1.0]), 0.5), float)


def test_coverage():
    assert coverage([1, 5, 10], [0, 0, 0], [4, 6, 8]) == pytest.approx(2 / 3)


def test_make_features_values(price_matrix):
    f = make_features(price_matrix)
    assert len(f) == (40 - 7) * 24, "the first 7 days lack a full week of history"
    assert {"date", "hour", "y", *FEATURES} <= set(f.columns)
    row = f[(f["date"] == "2025-01-20") & (f["hour"] == 5)].iloc[0]
    assert row["y"] == 100 * 19 + 5
    assert row["lag1"] == row["y"] - 100 and row["lag2"] == row["y"] - 200 and row["lag7"] == row["y"] - 700
    assert row["mean7"] == pytest.approx(row["y"] - 400)
    assert row["std7"] == pytest.approx(100 * np.std(np.arange(7), ddof=1))
    assert row["prev_day_mean"] == pytest.approx(100 * 18 + 11.5) and row["prev_day_max"] == 100 * 18 + 23
    assert row["dow"] == pd.Timestamp("2025-01-20").dayofweek and row["month"] == 1


def test_make_features_holidays(price_matrix):
    f = make_features(price_matrix, holiday_dates=[pd.Timestamp("2025-01-20")])
    assert f.loc[f["date"] == "2025-01-20", "is_holiday"].eq(1).all()
    assert f.loc[f["date"] == "2025-01-21", "is_holiday"].eq(0).all()


def test_make_features_no_look_ahead(price_matrix):
    target = price_matrix.index[-1]
    changed = price_matrix.copy()
    changed.loc[target] = changed.loc[target] * 10  # tamper with the target day only
    a = make_features(price_matrix).set_index(["date", "hour"])
    b = make_features(changed).set_index(["date", "hour"])
    cols = [c for c in FEATURES if c != "hour"]  # hour is part of the index here
    pd.testing.assert_frame_equal(a.loc[target, cols], b.loc[target, cols])


def test_make_features_respects_calendar_gaps(price_matrix):
    gap_day = price_matrix.index[20]
    f = make_features(price_matrix.drop(gap_day))
    next_day = gap_day + pd.Timedelta(days=1)
    assert not (f["date"] == next_day).any(), "lag1 for the day after a gap is unknown: drop that day"


def test_empirical_quantile_baseline():
    dates = pd.date_range("2025-01-01", periods=35, freq="D", name="date")
    m = pd.DataFrame(np.tile(np.arange(24, dtype=float), (35, 1)), index=dates, columns=pd.RangeIndex(24, name="hour"))
    b = empirical_quantile_baseline(m, quantiles=[0.1, 0.5, 0.9], window=28)
    assert {"date", "hour", "q10", "q50", "q90"} <= set(b.columns)
    assert len(b) == (35 - 28) * 24
    row = b[(b["date"] == dates[-1]) & (b["hour"] == 7)].iloc[0]
    assert row["q10"] == row["q50"] == row["q90"] == 7.0


def test_split_by_date():
    df = pd.DataFrame({"date": pd.to_datetime(["2024-12-31", "2025-01-01", "2025-12-04", "2025-12-05"])})
    train, val, test = split_by_date(df, train_end="2024-12-31", val_end="2025-12-04")
    assert (len(train), len(val), len(test)) == (1, 2, 1)


def test_quantile_models_and_crossing():
    rng = np.random.default_rng(0)
    n = 1500
    X = pd.DataFrame({"a": rng.normal(size=n), "b": rng.normal(size=n)})
    y = 3 * X["a"] + rng.normal(0, 1 + (X["b"] > 0), n)
    models = fit_quantile_models(X[:1000], y[:1000], X[1000:], y[1000:], quantiles=[0.1, 0.5, 0.9])
    assert set(models) == {0.1, 0.5, 0.9}
    pred = predict_quantiles(models, X[1000:])
    assert list(pred.columns) == ["q10", "q50", "q90"] and pred.index.equals(X[1000:].index)
    assert (pred["q10"] <= pred["q50"]).all() and (pred["q50"] <= pred["q90"]).all()
    cov = coverage(y[1000:], pred["q10"], pred["q90"])
    assert 0.6 < cov < 0.95, f"80% interval covered {cov:.0%}"
