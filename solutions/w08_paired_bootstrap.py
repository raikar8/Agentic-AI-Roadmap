"""
title: Is system B really better? Paired bootstrap
week: 8
day: 4
level: medium
time: 35
tags: evals, statistics
core: no

Implement `paired_bootstrap(a, b, n_boot=5000, seed=0, alpha=0.05) -> (mean_diff, low, high)` for per-task scores
of systems A and B **on the same tasks**: resample task indices with replacement (NumPy `default_rng(seed)`), compute
mean(b − a) for each resample, and return the observed mean difference with the percentile interval.
Also `significant(a, b, **kw)` → True if the interval excludes 0.
"""


import numpy as np



def paired_bootstrap(a, b, n_boot=5000, seed=0, alpha=0.05):
    d = np.asarray(b, float) - np.asarray(a, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    boots = d[idx].mean(axis=1)
    return float(d.mean()), float(np.quantile(boots, alpha / 2)), float(np.quantile(boots, 1 - alpha / 2))


def significant(a, b, **kw):
    _, lo, hi = paired_bootstrap(a, b, **kw)
    return lo > 0 or hi < 0
