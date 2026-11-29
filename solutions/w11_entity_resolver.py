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
    return re.sub(r'[^a-z0-9]', '', s.lower())


def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def resolve(spoken, catalogue, max_ratio=0.34, margin=0.15):
    s = norm(spoken)
    scored = sorted(((levenshtein(s, norm(c)) / max(len(s), len(norm(c)), 1), c) for c in catalogue), key=lambda x: x[0])
    best_r, best = scored[0]
    if best_r > max_ratio:
        return {"match": None, "ratio": best_r, "ask": True}
    ambiguous = len(scored) > 1 and scored[1][0] - best_r < margin
    return {"match": best, "ratio": best_r, "ask": ambiguous}
