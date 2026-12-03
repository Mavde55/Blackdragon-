"""Lesson 04 - A/B testing: significance, confidence intervals, segments, power.

Skills: z-test, bootstrap, Simpson's-paradox check, sample-size planning.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from scipy import stats
from analytics import load_raw, two_proportion_ztest, bootstrap_ci, cohens_h

ab = load_raw("ab_test")
g = ab.groupby("variant")["converted"].agg(["sum", "count"])
print(g)

# 1. Primary metric: conversion rate -------------------------------------
res = two_proportion_ztest(g.loc["control", "sum"], g.loc["control", "count"],
                           g.loc["treatment", "sum"], g.loc["treatment", "count"])
print("\nConversion test")
for k, v in res.items():
    print(f"  {k:12s} {v}")
print("  effect size (Cohen's h):", round(cohens_h(res["p_control"], res["p_treatment"]), 3))

# 2. Secondary metric: revenue per user (skewed -> bootstrap) -------------
rev_c = ab.loc[ab.variant == "control", "revenue"].to_numpy()
rev_t = ab.loc[ab.variant == "treatment", "revenue"].to_numpy()
rng = np.random.default_rng(0)
diffs = [rng.choice(rev_t, len(rev_t)).mean() - rng.choice(rev_c, len(rev_c)).mean()
         for _ in range(3000)]
print("\nRevenue/user lift: %.2f  95%% CI (%.2f, %.2f)" %
      (rev_t.mean() - rev_c.mean(), *np.quantile(diffs, [.025, .975])))

# 3. Segment check (device) ----------------------------------------------
print("\nBy device:")
for dev, sub in ab.groupby("device"):
    s = sub.groupby("variant")["converted"].agg(["sum", "count"])
    r = two_proportion_ztest(s.loc["control", "sum"], s.loc["control", "count"],
                             s.loc["treatment", "sum"], s.loc["treatment", "count"])
    print(f"  {dev:8s} lift={r['abs_lift']:+.4f}  p={r['p_value']:.3f}")

# 4. Planning: required sample size per arm ------------------------------
def sample_size(p_base, mde_abs, alpha=0.05, power=0.8):
    p2 = p_base + mde_abs
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    pbar = (p_base + p2) / 2
    num = (za * np.sqrt(2 * pbar * (1 - pbar)) +
           zb * np.sqrt(p_base * (1 - p_base) + p2 * (1 - p2))) ** 2
    return int(np.ceil(num / mde_abs ** 2))

print("\nSample size per arm to detect +1pp from 11%:", sample_size(0.11, 0.01))
print("Sample size per arm to detect +2pp from 11%:", sample_size(0.11, 0.02))
