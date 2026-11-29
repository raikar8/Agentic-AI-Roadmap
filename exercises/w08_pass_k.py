"""
title: pass@k and pass^k estimators
week: 8
day: 4
level: easy
time: 30
tags: evals, statistics
core: yes

From n trials with c successes:

* `pass_at_k(n, c, k)` — unbiased estimate of P(at least one of k succeeds) = 1 − C(n−c, k)/C(n, k)
  (Chen et al., 2021). Return 1.0 when n − c < k.
* `pass_hat_k(n, c, k)` — unbiased estimate of P(all k succeed) = C(c, k)/C(n, k) (τ-bench).
* `suite_scores(results, k)` — `results` maps task → list of booleans (trials). Return
  `{"pass@1", "pass@k", "pass^k"}` averaged over tasks.
"""


import math



def pass_at_k(n, c, k):
    raise NotImplementedError  # TODO: implement


def pass_hat_k(n, c, k):
    raise NotImplementedError  # TODO: implement


def suite_scores(results, k):
    raise NotImplementedError  # TODO: implement
