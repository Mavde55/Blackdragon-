"""Exercise 05 - Beat the baseline forecast (the honest way).

Lesson 05's trend+weekday model (90-day linear window) scores ~4.2% MAPE on the last 28 days,
but a single 28-day holdout is noisy. Build `forecast(train, horizon)` and prove it is better by:
  1. Running a rolling-origin backtest (e.g. 8 folds of 28 days) on the TRAINING data only.
  2. Comparing its mean backtest MAPE with the lesson's model.
  3. Only then checking the final holdout once. Target: holdout MAPE < 5%.
Ideas: tune the fit window, log transform, outlier cleaning, add yearly seasonality, blend models.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from analytics import load_raw


def forecast(train: pd.Series, horizon: int) -> pd.Series:
    # TODO: return a Series of length `horizon` indexed by future dates
    raise NotImplementedError


def mape(y, yhat):
    return float(np.mean(np.abs((np.asarray(y) - np.asarray(yhat)) / np.asarray(y))) * 100)


if __name__ == "__main__":
    ts = load_raw("daily_sessions", parse_dates=["date"]).set_index("date")["sessions"]
    train, test = ts.iloc[:-28], ts.iloc[-28:]
    print("MAPE:", mape(test, forecast(train, 28)))
