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
    raise NotImplementedError  # TODO: implement
