import numpy as np
from analytics import two_proportion_ztest, bootstrap_ci, cohens_h


def test_identical_rates_not_significant():
    r = two_proportion_ztest(100, 1000, 100, 1000)
    assert r["p_value"] > 0.99 and r["abs_lift"] == 0


def test_clear_difference_significant():
    r = two_proportion_ztest(100, 1000, 160, 1000)
    assert r["p_value"] < 0.001 and r["ci95"][0] > 0


def test_cohens_h_sign():
    assert cohens_h(0.1, 0.2) > 0 > cohens_h(0.2, 0.1)


def test_bootstrap_ci_contains_mean():
    x = np.random.default_rng(1).normal(50, 5, 500)
    lo, hi = bootstrap_ci(x, n_boot=1000)
    assert lo < x.mean() < hi
