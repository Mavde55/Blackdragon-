import numpy as np
import pandas as pd
from analytics import pct_change, safe_divide, cohort_retention, rfm_table


def test_pct_change():
    assert pct_change(110, 100) == 10
    assert np.isnan(pct_change(5, 0))


def test_safe_divide():
    out = safe_divide([1, 2, 3], [1, 0, 3])
    assert out[0] == 1 and np.isnan(out[1]) and out[2] == 1


def _orders():
    return pd.DataFrame({
        "customer_id": ["a", "a", "b", "b", "c"],
        "order_date": pd.to_datetime(["2024-01-05", "2024-02-10", "2024-01-20",
                                      "2024-03-02", "2024-02-01"]),
        "revenue": [10, 20, 30, 40, 50],
    })


def test_cohort_retention_shape_and_values():
    r = cohort_retention(_orders())
    assert (r[0] == 1.0).all()
    assert r.loc[pd.Period("2024-01"), 1] == 0.5   # a returned in month 1, b did not
    assert r.loc[pd.Period("2024-01"), 2] == 0.5   # b returned in month 2


def test_rfm_scores_in_range():
    rng = np.random.default_rng(0)
    o = pd.DataFrame({
        "customer_id": rng.integers(0, 50, 400),
        "order_date": pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, 300, 400), "D"),
        "revenue": rng.uniform(5, 100, 400),
    })
    t = rfm_table(o, pd.Timestamp("2024-12-01"))
    for c in ("r_score", "f_score", "m_score"):
        assert t[c].between(1, 5).all()
