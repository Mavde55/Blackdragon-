"""Exercise 01 - Build a data quality report.

Write `quality_report(df, key)` returning a dict with:
  rows, duplicate_rows, duplicate_keys, null_pct (dict col -> % null), negative_numeric (dict col -> count)
Then run it on data/raw/orders.csv and customers.csv and list 3 issues you found.
Hint: df.duplicated(), df.isna().mean(), df.select_dtypes("number").
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analytics import load_raw


def quality_report(df, key):
    # TODO: implement
    raise NotImplementedError


if __name__ == "__main__":
    for name, key in [("orders", "order_id"), ("customers", "customer_id")]:
        print(name, quality_report(load_raw(name), key))
