"""
title: Resolve ASR-garbled entities against a catalogue
week: 11
day: 2
level: medium
time: 45
tags: voice, asr, tools
core: yes

ASR mangles names: "doctor pa tell" for "Dr. Patel". Implement:

* `norm(s)` — lower-case, drop punctuation, drop spaces (so "Pa tell" → "patell").
* `levenshtein(a, b)` — edit distance (insert/delete/substitute cost 1), iterative DP.
* `resolve(spoken, catalogue, max_ratio=0.34, margin=0.15)` — compare `norm(spoken)` with `norm` of each catalogue
  entry using ratio = distance / max(len(a), len(b)). Return `{"match": entry or None, "ratio": best ratio,
  "ask": bool}`: no match (`None`, ask=True) if best ratio > max_ratio; ask=True also when the second-best ratio is
  within `margin` of the best (ambiguous → confirm with the user); otherwise ask=False.
"""


import re



def norm(s):
    raise NotImplementedError  # TODO: implement


def levenshtein(a, b):
    raise NotImplementedError  # TODO: implement


def resolve(spoken, catalogue, max_ratio=0.34, margin=0.15):
    raise NotImplementedError  # TODO: implement
