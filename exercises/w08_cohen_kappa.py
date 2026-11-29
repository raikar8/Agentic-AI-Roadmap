"""
title: Calibrate an LLM judge with Cohen's kappa
week: 8
day: 3
level: easy
time: 30
tags: evals, llm-judge
core: no

* `cohen_kappa(a, b)` — agreement beyond chance between two label lists: (p_o − p_e)/(1 − p_e), where p_e sums,
  over labels, the product of each rater's label frequencies. Return 1.0 if p_e == 1.
* `position_consistent(verdicts_ab, verdicts_ba)` — fraction of items where a pairwise judge's verdict flips
  consistently when answers are swapped: (`"A"`,`"B"`), (`"B"`,`"A"`) or (`"tie"`,`"tie"`).
"""






def cohen_kappa(a, b):
    raise NotImplementedError  # TODO: implement


def position_consistent(verdicts_ab, verdicts_ba):
    raise NotImplementedError  # TODO: implement
