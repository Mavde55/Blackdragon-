"""Lesson 02 - Cohort retention analysis.

Skills: Period arithmetic, pivoting, heatmap plotting.
Requires: lesson 01 output.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from analytics import cohort_retention, DATA_PROCESSED, FIGURES

df = pd.read_csv(DATA_PROCESSED / "orders_clean.csv", parse_dates=["order_date"])
sales = df[~df["is_return"]].drop_duplicates("order_id")  # one row per order

ret = cohort_retention(sales)
ret = ret.iloc[:, :13]  # first 12 months
print(ret.round(2).head(8))

print("\nAverage retention by months since first order:")
print(ret.mean().round(3).to_string())

fig, ax = plt.subplots(figsize=(10, 6))
im = ax.imshow(ret.values, cmap="Blues", vmin=0, vmax=0.5, aspect="auto")
ax.set_xticks(range(ret.shape[1]))
ax.set_yticks(range(ret.shape[0]))
ax.set_yticklabels([str(i) for i in ret.index], fontsize=7)
ax.set_xlabel("Months since first order")
ax.set_ylabel("Cohort")
ax.set_title("Monthly retention by cohort")
fig.colorbar(im, label="Retention")
FIGURES.mkdir(parents=True, exist_ok=True)
fig.savefig(FIGURES / "cohort_retention.png", dpi=130, bbox_inches="tight")
print("Saved reports/figures/cohort_retention.png")
