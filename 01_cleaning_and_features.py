"""Lesson 01 - Cleaning messy data and engineering features.

Skills: dtype fixes, deduplication, validation, merges, derived columns, groupby.
Output: data/processed/orders_clean.csv
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd
from analytics import load_raw, DATA_PROCESSED

orders = load_raw("orders")
customers = load_raw("customers", parse_dates=["signup_date"])
products = load_raw("products")

print("== Raw shapes ==", orders.shape, customers.shape, products.shape)

# 1. Types -----------------------------------------------------------------
orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")
assert orders["order_date"].notna().all()

# 2. Exact duplicates ------------------------------------------------------
n_dupes = orders.duplicated().sum()
orders = orders.drop_duplicates()
print(f"Removed {n_dupes} exact duplicate rows")

# 3. Standardise categoricals ---------------------------------------------
customers["country"] = customers["country"].str.upper()

# 4. Missing values: impute age with median per channel, keep a flag -------
customers["age_missing"] = customers["age"].isna()
customers["age"] = customers["age"].fillna(
    customers.groupby("channel")["age"].transform("median")
)

# 5. Referential integrity: orders whose customer doesn't exist ------------
orphans = ~orders["customer_id"].isin(customers["customer_id"])
print(f"Orphan order lines (no matching customer): {orphans.sum()}")
orders = orders[~orphans]

# 6. Returns: negative quantity -> flag, keep separate from sales ----------
orders["is_return"] = orders["quantity"] < 0
print(f"Return lines: {orders['is_return'].sum()}")

# 7. Merge and compute revenue/profit -------------------------------------
df = (orders.merge(products, on="product_id", how="left", validate="m:1")
            .merge(customers[["customer_id", "country", "channel", "signup_date"]],
                   on="customer_id", how="left", validate="m:1"))
df["revenue"] = df["quantity"] * df["unit_price"] * (1 - df["discount"])
df["profit"] = df["revenue"] - df["quantity"] * df["unit_cost"]

# 8. Features -------------------------------------------------------------
df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
df["days_since_signup"] = (df["order_date"] - df["signup_date"]).dt.days

# 9. Quick insights -------------------------------------------------------
sales = df[~df["is_return"]]
print("\nRevenue by category:")
print(sales.groupby("category")[["revenue", "profit"]].sum().round(0)
           .sort_values("revenue", ascending=False))
print("\nMargin by channel (%):")
m = sales.groupby("channel")[["revenue", "profit"]].sum()
print((m["profit"] / m["revenue"] * 100).round(1))

DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
df.to_csv(DATA_PROCESSED / "orders_clean.csv", index=False)
print(f"\nSaved {len(df):,} rows -> data/processed/orders_clean.csv")
