"""Smoke tests: solutions run on the generated data. Requires `make data` + lesson 01."""
import subprocess, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session", autouse=True)
def prepared_data():
    if not (ROOT / "data/raw/orders.csv").exists():
        subprocess.run([sys.executable, str(ROOT / "scripts/generate_data.py")], check=True)
    if not (ROOT / "data/processed/orders_clean.csv").exists():
        subprocess.run([sys.executable, str(ROOT / "lessons/01_cleaning_and_features.py")], check=True)


def test_ex01():
    import ex01_data_quality_report as m
    from analytics import load_raw
    rep = m.quality_report(load_raw("orders"), "order_id")
    assert rep["duplicate_rows"] > 0 and rep["negative_numeric"]["quantity"] > 0


def test_ex02():
    import ex02_country_month_pivot as m
    pv = m.revenue_pivot()
    assert "total" in pv and m.top_country_last_month(pv) in {"KE", "UG", "TZ", "NG", "ZA"}


def test_ex03():
    import ex03_repeat_rate_by_channel as m
    rates, p = m.repeat_by_channel()
    assert len(rates) == 5 and 0 <= p <= 1


def test_ex04():
    import ex04_multiple_testing as m
    df = m.segment_tests()
    assert {"p_adjusted", "significant"} <= set(df.columns)
    assert 0.02 < m.aa_false_positive_rate(300) < 0.09


def test_ex05_beats_baseline():
    import ex05_beat_the_baseline as m
    from analytics import load_raw
    ts = load_raw("daily_sessions", parse_dates=["date"]).set_index("date")["sessions"]
    assert m.mape(ts.iloc[-28:], m.forecast(ts.iloc[:-28], 28)) < 5.0
