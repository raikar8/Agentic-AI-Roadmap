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
    n = len(a)
    labels = set(a) | set(b)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((list(a).count(l) / n) * (list(b).count(l) / n) for l in labels)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def position_consistent(verdicts_ab, verdicts_ba):
    good = {("A", "B"), ("B", "A"), ("tie", "tie")}
    return sum((x, y) in good for x, y in zip(verdicts_ab, verdicts_ba)) / len(verdicts_ab)
