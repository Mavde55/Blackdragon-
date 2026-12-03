"""Statistics helpers for experiments."""
from __future__ import annotations
import numpy as np
from scipy import stats


def two_proportion_ztest(x1: int, n1: int, x2: int, n2: int) -> dict:
    """Two-sided z-test for the difference between two proportions (pooled SE)."""
    p1, p2 = x1 / n1, x2 / n2
    pooled = (x1 + x2) / (n1 + n2)
    se = np.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    se_diff = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    diff = p2 - p1
    return {
        "p_control": p1, "p_treatment": p2,
        "abs_lift": diff, "rel_lift": diff / p1 if p1 else float("nan"),
        "z": z, "p_value": p_value,
        "ci95": (diff - 1.96 * se_diff, diff + 1.96 * se_diff),
    }


def cohens_h(p1: float, p2: float) -> float:
    """Effect size for two proportions."""
    return 2 * np.arcsin(np.sqrt(p2)) - 2 * np.arcsin(np.sqrt(p1))


def bootstrap_ci(values, stat=np.mean, n_boot=5000, alpha=0.05, seed=42):
    """Percentile bootstrap confidence interval for any statistic."""
    rng = np.random.default_rng(seed)
    values = np.asarray(values)
    boots = np.array([
        stat(rng.choice(values, size=len(values), replace=True))
        for _ in range(n_boot)
    ])
    return tuple(np.quantile(boots, [alpha / 2, 1 - alpha / 2]))
