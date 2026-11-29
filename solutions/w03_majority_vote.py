"""
title: Self-consistency voting
week: 3
day: 1
level: easy
time: 25
tags: reasoning, self-consistency
core: no

* `normalize(answer)` — lower-case, strip whitespace and a trailing period, remove thousands separators in numbers
  (`"1,000"` → `"1000"`), and turn `"12.0"` into `"12"` (integral floats).
* `vote(answers)` — `(winner, agreement)` where winner is the most common normalised answer (ties broken by the
  answer that appeared **first**) and agreement is its count / len(answers).
* `p_majority_correct(p, n)` — probability that a strict majority of `n` independent samples (odd n) is correct
  when each is correct with probability `p` (binomial tail). Use `math.comb`.
"""


import math
import re
from collections import Counter



def normalize(answer):
    s = answer.strip().lower().rstrip(".").strip()
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)
    try:
        f = float(s)
        if f.is_integer():
            return str(int(f))
    except ValueError:
        pass
    return s


def vote(answers):
    norm = [normalize(a) for a in answers]
    counts = Counter(norm)
    best = max(counts.values())
    winner = next(a for a in norm if counts[a] == best)
    return winner, best / len(norm)


def p_majority_correct(p, n):
    k0 = n // 2 + 1
    return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(k0, n + 1))
