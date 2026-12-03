"""Lesson 03 - RFM customer segmentation.

Skills: quantile scoring, rule-based segments, segment economics.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
from analytics import rfm_table, DATA_PROCESSED

df = pd.read_csv(DATA_PROCESSED / "orders_clean.csv", parse_dates=["order_date"])
sales = df[~df["is_return"]]
orders = (sales.groupby(["order_id", "customer_id", "order_date"], as_index=False)
               ["revenue"].sum())

as_of = orders["order_date"].max() + pd.Timedelta(days=1)
rfm = rfm_table(orders, as_of)


def segment(row):
    r, f = row["r_score"], row["f_score"]
    if r >= 4 and f >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal"
    if r >= 4 and f <= 2:
        return "New / Promising"
    if r <= 2 and f >= 4:
        return "At risk (high value)"
    if r <= 2:
        return "Hibernating"
    return "Needs attention"


rfm["segment"] = rfm.apply(segment, axis=1)
summary = (rfm.groupby("segment")
              .agg(customers=("monetary", "size"),
                   avg_recency=("recency", "mean"),
                   avg_orders=("frequency", "mean"),
                   total_revenue=("monetary", "sum"))
              .assign(revenue_share=lambda d: d["total_revenue"] / d["total_revenue"].sum())
              .sort_values("total_revenue", ascending=False)
              .round(2))
print(summary)
rfm.to_csv(DATA_PROCESSED / "rfm_segments.csv")
print("\nSaved data/processed/rfm_segments.csv")
