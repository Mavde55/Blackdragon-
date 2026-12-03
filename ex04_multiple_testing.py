"""Exercise 04 - Slice an A/B test responsibly.

1. Run two_proportion_ztest on the A/B test for every (device) segment AND for the overall population.
2. Apply a Bonferroni correction (alpha / number_of_tests).
3. Decide: which results are significant after correction?
4. Bonus: simulate 1,000 A/A tests (random split of the control group only) and show the
   false-positive rate at alpha=0.05 is ~5%.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from analytics import load_raw, two_proportion_ztest


def segment_tests():
    ab = load_raw("ab_test")
    # TODO: return a DataFrame with columns segment, abs_lift, p_value, p_adjusted, significant
    raise NotImplementedError


def aa_false_positive_rate(n_sims=1000, seed=0):
    # TODO (bonus)
    raise NotImplementedError


if __name__ == "__main__":
    print(segment_tests())
