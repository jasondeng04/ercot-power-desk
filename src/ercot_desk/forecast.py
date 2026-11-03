"""V3 · Phases 6-7: day-ahead price forecasts with uncertainty (quantiles).

Setting: on the morning of day D-1, before the day-ahead market for day D clears, forecast
the 24 hourly prices of day D. You know every price up to and including day D-1.
Workflow: notebooks/v3_1_forecast_setup.ipynb and v3_2_quantile_model.ipynb, then
run run_tests("test_forecast.py").
"""

import numpy as np  # noqa: F401  (you'll need it)
import pandas as pd

from ercot_desk import config

FEATURES = ["hour", "dow", "month", "is_holiday", "lag1", "lag2", "lag7", "mean7", "std7",
            "prev_day_mean", "prev_day_max"]


def qname(q: float) -> str:
    """Provided: 0.1 -> "q10", 0.5 -> "q50", 0.9 -> "q90"."""
    return f"q{round(q * 100):02d}"


def pinball_loss(y, q_pred, q: float) -> float:
    """Average pinball (quantile) loss of the q-quantile forecast q_pred for actuals y:

        L_q(y, f) = max(q * (y - f), (q - 1) * (y - f))

    Under-forecasting costs q per $, over-forecasting costs (1 - q) per $. Returns a float.
    """
    raise NotImplementedError("V3 Phase 6: notebook v3_1 step 2")


def coverage(y, lo, hi) -> float:
    """Share of actuals with lo <= y <= hi (an 80% interval should cover about 0.8)."""
    raise NotImplementedError("V3 Phase 6: notebook v3_1 step 2")


def make_features(matrix: pd.DataFrame, holiday_dates=()) -> pd.DataFrame:
    """Long table, one row per (date, hour) of the TARGET day D, with columns

        date, hour, y (actual price of D at that hour),
        lag1, lag2, lag7      price at the same hour 1, 2 and 7 calendar days earlier
        mean7, std7           mean and std (pandas default, ddof=1) of the same hour over days D-7 .. D-1
        prev_day_mean, prev_day_max   over all 24 hours of day D-1
        dow (0 = Monday), month, is_holiday (D in holiday_dates, as int 0/1)

    Only information from days before D. Use calendar-day shifts (reindex the matrix to a
    full daily date range first, so a missing day can't turn "1 row back" into "2 days back").
    Drop rows with any missing value. Sort by date, hour, with a fresh index.
    """
    raise NotImplementedError("V3 Phase 6: notebook v3_1 step 3")


def empirical_quantile_baseline(matrix: pd.DataFrame, quantiles=config.QUANTILES, window: int = 28) -> pd.DataFrame:
    """Baseline: for each date D and hour h, the q-quantiles of the same hour over the
    previous `window` days (D-window .. D-1).

    Return a long table with columns date, hour and one column per quantile named by qname().
    Drop rows without a full window. Hint: matrix.shift(1).rolling(window).quantile(q).
    """
    raise NotImplementedError("V3 Phase 6: notebook v3_1 step 5")


def split_by_date(df: pd.DataFrame, train_end=config.TRAIN_END, val_end=config.VAL_END):
    """(train, val, test): date <= train_end; train_end < date <= val_end; date > val_end."""
    raise NotImplementedError("V3 Phase 6: notebook v3_1 step 4")


def fit_quantile_models(X_train, y_train, X_val, y_val, quantiles=config.QUANTILES, **params) -> dict:
    """One LightGBM model per quantile: {q: fitted LGBMRegressor}.

    LGBMRegressor(objective="quantile", alpha=q, n_estimators=2000, learning_rate=0.05,
                  num_leaves=31, min_child_samples=50, random_state=config.RANDOM_STATE, verbose=-1, **params)
    fit with eval_X=(X_val,), eval_y=(y_val,), eval_metric="quantile",
    callbacks=[lightgbm.early_stopping(100, verbose=False)].
    """
    raise NotImplementedError("V3 Phase 7: notebook v3_2 step 2")


def predict_quantiles(models: dict, X) -> pd.DataFrame:
    """Predictions as a DataFrame with one column per quantile (qname), same index as X.

    Quantile models are trained separately, so q10 can come out above q50 ("crossing").
    Fix it by sorting each row's predictions (np.sort along axis=1).
    """
    raise NotImplementedError("V3 Phase 7: notebook v3_2 step 3")
