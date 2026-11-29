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
    raise NotImplementedError  # TODO: implement


def vote(answers):
    raise NotImplementedError  # TODO: implement


def p_majority_correct(p, n):
    raise NotImplementedError  # TODO: implement
