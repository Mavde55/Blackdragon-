"""Exercise 03 - Is repeat purchase rate different across channels?

1. For each customer, flag `repeat` = placed 2+ distinct orders (sales only).
2. Compute repeat rate by acquisition channel.
3. Run a chi-square test of independence (scipy.stats.chi2_contingency) between channel and repeat.
4. Write one sentence interpreting the p-value. Is the difference practically meaningful?
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
from scipy import stats
from analytics import DATA_PROCESSED


def repeat_by_channel():
    df = pd.read_csv(DATA_PROCESSED / "orders_clean.csv")
    # TODO: return (rates_series, chi2_p_value)
    raise NotImplementedError


if __name__ == "__main__":
    print(repeat_by_channel())
