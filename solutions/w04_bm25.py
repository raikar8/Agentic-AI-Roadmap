"""
title: BM25 from the formula
week: 4
day: 2
level: medium
time: 40
tags: retrieval, bm25
core: yes

Implement `bm25_scores(query_tokens, docs_tokens, k1=1.5, b=0.75) -> list[float]` where docs are lists of tokens.

idf(t) = ln(1 + (N − n_t + 0.5) / (n_t + 0.5)), n_t = number of docs containing t;
score(d) = Σ_t idf(t) · f(t,d)·(k1+1) / (f(t,d) + k1·(1 − b + b·|d|/avgdl)).

Repeated query terms count once. Return one score per document, in order.
"""


import math
from collections import Counter



def bm25_scores(query_tokens, docs_tokens, k1=1.5, b=0.75):
    N = len(docs_tokens)
    avgdl = sum(len(d) for d in docs_tokens) / max(1, N)
    df = Counter(t for d in docs_tokens for t in set(d))
    out = []
    for d in docs_tokens:
        tf = Counter(d)
        s = 0.0
        for t in set(query_tokens):
            if t in tf:
                idf = math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avgdl))
        out.append(s)
    return out
