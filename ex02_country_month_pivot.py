"""Exercise 02 - Revenue pivot.

Using data/processed/orders_clean.csv (run lesson 01 first):
  1. Build a pivot: rows = order_month, columns = country, values = revenue (sales only, no returns).
  2. Add a 'total' column and a month-over-month % growth column for the total.
  3. Return the country with the highest share of revenue in the LAST complete month.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
from analytics import DATA_PROCESSED


def revenue_pivot() -> pd.DataFrame:
    df = pd.read_csv(DATA_PROCESSED / "orders_clean.csv")
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    print(revenue_pivot().tail())
