"""
title: Generative-agents memory retrieval
week: 5
day: 3
level: medium
time: 40
tags: memory, retrieval
core: no

Implement retrieval scoring from *Generative Agents* (Park et al., 2023). Each memory is a dict
`{"text", "t_last_access" (hours), "importance" (1..10), "vec" (list of floats)}`.

* `recency(m, now, decay=0.995)` = decay ** (now − t_last_access).
* `relevance(m, qvec)` = cosine similarity mapped to [0, 1] as (cos + 1)/2.
* `minmax(xs)` = min-max normalise a list to [0, 1] (all-equal → all 1.0).
* `retrieve(memories, qvec, now, k, w=(1, 1, 1))` — score = w0·minmax(recency) + w1·minmax(importance/10) +
  w2·minmax(relevance); return the texts of the top k (ties → earlier memory first) and update their
  `t_last_access` to `now`.
"""


import math



def recency(m, now, decay=0.995):
    return decay ** (now - m['t_last_access'])


def relevance(m, qvec):
    a, b = m["vec"], qvec
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    cos = sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0
    return (cos + 1) / 2


def minmax(xs):
    lo, hi = min(xs), max(xs)
    return [1.0] * len(xs) if hi == lo else [(x - lo) / (hi - lo) for x in xs]


def retrieve(memories, qvec, now, k, w=(1, 1, 1)):
    if not memories:
        return []
    r = minmax([recency(m, now) for m in memories])
    i = minmax([m["importance"] / 10 for m in memories])
    v = minmax([relevance(m, qvec) for m in memories])
    s = [w[0] * a + w[1] * b + w[2] * c for a, b, c in zip(r, i, v)]
    idx = sorted(range(len(memories)), key=lambda j: (-s[j], j))[:k]
    for j in idx:
        memories[j]["t_last_access"] = now
    return [memories[j]["text"] for j in idx]
