"""Lesson 05 - Time-series basics & a baseline forecast.

Skills: outlier handling, rolling stats, seasonal decomposition by hand,
backtesting against a naive baseline, MAPE.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analytics import load_raw, FIGURES

ts = load_raw("daily_sessions", parse_dates=["date"]).set_index("date")["sessions"]

# 1. Outliers: replace points > 3 robust z-scores from a rolling median ---
med = ts.rolling(15, center=True, min_periods=5).median()
mad = (ts - med).abs().rolling(15, center=True, min_periods=5).median()
z = (ts - med) / (1.4826 * mad)
outliers = z.abs() > 3
print(f"Outliers replaced: {outliers.sum()}")
clean = ts.mask(outliers, med)

# 2. Train/test split (last 28 days held out) -----------------------------
train, test = clean.iloc[:-28], clean.iloc[-28:]

# 3. Models ---------------------------------------------------------------
def mape(y, yhat):
    return float(np.mean(np.abs((y - yhat) / y)) * 100)

# a) naive: repeat last value
naive = pd.Series(train.iloc[-1], index=test.index)
# b) seasonal naive: same weekday last week
snaive = pd.Series(train.iloc[-7:].to_numpy().tolist() * 4, index=test.index)
# c) trend + weekday seasonality (linear fit on 90 days, multiplicative weekday index)
recent = train.iloc[-90:]
x = np.arange(len(recent))
slope, intercept = np.polyfit(x, recent.to_numpy(), 1)
trend = pd.Series(intercept + slope * x, index=recent.index)
dow_idx = (recent / trend).groupby(recent.index.dayofweek).mean()
future_x = np.arange(len(recent), len(recent) + len(test))
model = pd.Series((intercept + slope * future_x) *
                  dow_idx.reindex(test.index.dayofweek).to_numpy(), index=test.index)

for name, pred in [("naive", naive), ("seasonal naive", snaive), ("trend+weekday", model)]:
    print(f"{name:16s} MAPE = {mape(test, pred):5.2f}%")

# 4. Plot -----------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 4))
clean.iloc[-120:].plot(ax=ax, label="actual", color="black")
model.plot(ax=ax, label="trend+weekday forecast", color="tab:blue")
snaive.plot(ax=ax, label="seasonal naive", color="tab:orange", alpha=.7)
ax.legend(); ax.set_title("28-day holdout forecast")
FIGURES.mkdir(parents=True, exist_ok=True)
fig.savefig(FIGURES / "forecast.png", dpi=130, bbox_inches="tight")
print("Saved reports/figures/forecast.png")
