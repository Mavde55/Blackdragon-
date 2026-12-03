"""Load the raw CSVs into a local SQLite database (data/analytics.db) for the SQL lessons."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "analytics.db"

con = sqlite3.connect(DB)
for csv in sorted((ROOT / "data" / "raw").glob("*.csv")):
    pd.read_csv(csv).to_sql(csv.stem, con, if_exists="replace", index=False)
    print(f"loaded {csv.stem}")
con.close()
print(f"database ready: {DB}")
