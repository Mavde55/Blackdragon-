"""Generate a reproducible synthetic e-commerce dataset (with deliberate data-quality issues).

Outputs (data/raw/):
  customers.csv     - one row per customer
  products.csv      - product catalogue
  orders.csv        - one row per order line
  ab_test.csv       - checkout A/B experiment results
  daily_sessions.csv- daily website sessions (for forecasting)

Run:  python scripts/generate_data.py [--seed 42]
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "raw"


def main(seed: int = 42):
    rng = np.random.default_rng(seed)
    OUT.mkdir(parents=True, exist_ok=True)

    # ---------- products ----------
    cats = {"Electronics": (40, 400), "Home": (10, 120), "Beauty": (5, 60),
            "Sports": (15, 200), "Books": (5, 40)}
    rows = []
    pid = 1
    for cat, (lo, hi) in cats.items():
        for _ in range(12):
            price = round(float(rng.uniform(lo, hi)), 2)
            rows.append((f"P{pid:03d}", f"{cat} Item {pid}", cat, price,
                         round(price * float(rng.uniform(0.45, 0.8)), 2)))
            pid += 1
    products = pd.DataFrame(rows, columns=["product_id", "product_name", "category",
                                           "unit_price", "unit_cost"])

    # ---------- customers ----------
    n_cust = 3000
    start, end = pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-31")
    signup_days = rng.integers(0, (end - start).days - 30, n_cust)
    customers = pd.DataFrame({
        "customer_id": [f"C{i:05d}" for i in range(1, n_cust + 1)],
        "signup_date": start + pd.to_timedelta(signup_days, unit="D"),
        "country": rng.choice(["KE", "UG", "TZ", "NG", "ZA"], n_cust,
                              p=[.4, .15, .15, .15, .15]),
        "channel": rng.choice(["organic", "paid_search", "social", "referral", "email"],
                              n_cust, p=[.3, .25, .2, .15, .1]),
        "age": rng.normal(32, 9, n_cust).round().clip(18, 70),
    })
    # data-quality issues: missing ages, inconsistent country casing
    customers.loc[rng.choice(n_cust, 120, replace=False), "age"] = np.nan
    mask = rng.choice(n_cust, 90, replace=False)
    customers.loc[mask, "country"] = customers.loc[mask, "country"].str.lower()

    # ---------- orders ----------
    order_rows = []
    oid = 1
    # customers have different purchase propensities; retention decays
    propensity = rng.gamma(2.0, 0.6, n_cust)
    for i, c in customers.iterrows():
        n_orders = rng.poisson(propensity[i] * 3) + 1
        t = c["signup_date"]
        for _ in range(n_orders):
            t = t + pd.Timedelta(days=int(rng.exponential(35)))
            if t > end:
                break
            n_lines = rng.integers(1, 4)
            for p in products.sample(n_lines, random_state=int(rng.integers(1e9))).itertuples():
                qty = int(rng.integers(1, 4))
                discount = float(rng.choice([0, 0, 0, 0.1, 0.2]))
                order_rows.append((f"O{oid:06d}", c["customer_id"], t, p.product_id,
                                   qty, discount))
            oid += 1
    orders = pd.DataFrame(order_rows, columns=["order_id", "customer_id", "order_date",
                                               "product_id", "quantity", "discount"])
    # data-quality issues: duplicates, negative quantity (returns), string dates, orphan customer
    dupes = orders.sample(60, random_state=1)
    orders = pd.concat([orders, dupes], ignore_index=True)
    orders.loc[orders.sample(40, random_state=2).index, "quantity"] *= -1
    orders.loc[orders.sample(15, random_state=3).index, "customer_id"] = "C99999"
    orders["order_date"] = orders["order_date"].dt.strftime("%Y-%m-%d")
    orders = orders.sample(frac=1, random_state=4).reset_index(drop=True)

    # ---------- A/B test ----------
    n_ab = 8000
    variant = rng.choice(["control", "treatment"], n_ab)
    base, lift = 0.110, 0.018
    p = np.where(variant == "treatment", base + lift, base)
    converted = rng.random(n_ab) < p
    revenue = np.where(converted, rng.lognormal(3.6, 0.6, n_ab), 0).round(2)
    ab = pd.DataFrame({
        "user_id": [f"U{i:05d}" for i in range(1, n_ab + 1)],
        "variant": variant,
        "device": rng.choice(["mobile", "desktop"], n_ab, p=[.65, .35]),
        "converted": converted.astype(int),
        "revenue": revenue,
    })

    # ---------- daily sessions ----------
    days = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    t = np.arange(len(days))
    weekly = 1 + 0.18 * np.sin(2 * np.pi * (days.dayofweek.values - 1) / 7)
    yearly = 1 + 0.12 * np.sin(2 * np.pi * t / 365.25)
    sessions = (1500 + 2.2 * t) * weekly * yearly * rng.normal(1, 0.05, len(days))
    daily = pd.DataFrame({"date": days.strftime("%Y-%m-%d"),
                          "sessions": sessions.round().astype(int)})
    daily.loc[rng.choice(len(daily), 6, replace=False), "sessions"] *= 3  # outliers

    for name, df in [("products", products), ("customers", customers),
                     ("orders", orders), ("ab_test", ab), ("daily_sessions", daily)]:
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(f"wrote {name}.csv  ({len(df):,} rows)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    main(ap.parse_args().seed)
