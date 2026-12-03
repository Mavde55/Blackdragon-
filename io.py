"""Paths and data loading helpers."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"


def load_raw(name: str, parse_dates=None) -> pd.DataFrame:
    """Load a CSV from data/raw by name (without extension)."""
    path = DATA_RAW / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run `python scripts/generate_data.py` first."
        )
    return pd.read_csv(path, parse_dates=parse_dates)
