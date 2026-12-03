"""Business metric helpers: cohorts, RFM, growth."""
from __future__ import annotations
import numpy as np
import pandas as pd


def safe_divide(a, b, fill=np.nan):
    """Element-wise division that returns `fill` where the denominator is 0."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    out = np.full(np.broadcast(a, b).shape, fill, dtype=float)
    np.divide(a, b, out=out, where=b != 0)
    return out


def pct_change(new: float, old: float) -> float:
    """Percent change from old to new. Returns NaN if old == 0."""
    if old == 0:
        return float("nan")
    return (new - old) / old * 100


def cohort_retention(orders: pd.DataFrame, customer_col="customer_id",
                     date_col="order_date") -> pd.DataFrame:
    """Monthly cohort retention matrix (rows = cohort month, cols = months since first order).

    Values are the share of the cohort that ordered in each period.
    """
    df = orders[[customer_col, date_col]].copy()
    df["order_month"] = df[date_col].dt.to_period("M")
    df["cohort"] = df.groupby(customer_col)["order_month"].transform("min")
    df["period"] = (df["order_month"] - df["cohort"]).apply(lambda x: x.n)
    counts = (df.groupby(["cohort", "period"])[customer_col]
                .nunique().unstack(fill_value=0))
    sizes = counts[0]
    return counts.div(sizes, axis=0).round(4)


def rfm_table(orders: pd.DataFrame, as_of: pd.Timestamp,
              customer_col="customer_id", date_col="order_date",
              value_col="revenue") -> pd.DataFrame:
    """Recency / Frequency / Monetary table with 1-5 quintile scores (5 = best)."""
    g = orders.groupby(customer_col).agg(
        recency=(date_col, lambda s: (as_of - s.max()).days),
        frequency=(date_col, "count"),
        monetary=(value_col, "sum"),
    )
    # rank(method="first") avoids duplicate-edge errors in qcut
    g["r_score"] = pd.qcut(g["recency"].rank(method="first"), 5,
                           labels=[5, 4, 3, 2, 1]).astype(int)
    g["f_score"] = pd.qcut(g["frequency"].rank(method="first"), 5,
                           labels=[1, 2, 3, 4, 5]).astype(int)
    g["m_score"] = pd.qcut(g["monetary"].rank(method="first"), 5,
                           labels=[1, 2, 3, 4, 5]).astype(int)
    g["rfm_score"] = g["r_score"] * 100 + g["f_score"] * 10 + g["m_score"]
    return g
