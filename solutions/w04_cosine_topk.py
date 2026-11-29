"""
title: Cosine top-k search with NumPy
week: 4
day: 1
level: easy
time: 25
tags: retrieval, embeddings, numpy
core: no

* `normalize_rows(X)` — L2-normalise each row (rows of zeros stay zero, no NaNs).
* `topk(q, X, k)` — indices and cosine scores of the k most similar rows of X to vector q, best first. Use one
  matrix–vector product on normalised data; ties broken by lower index.
"""


import numpy as np



def normalize_rows(X):
    X = np.asarray(X, float)
    n = np.linalg.norm(X, axis=1, keepdims=True)
    return np.divide(X, n, out=np.zeros_like(X), where=n > 0)


def topk(q, X, k):
    Xn = normalize_rows(X)
    qn = normalize_rows(np.asarray(q, float)[None, :])[0]
    s = Xn @ qn
    idx = sorted(range(len(s)), key=lambda i: (-s[i], i))[:k]
    return [int(i) for i in idx], [float(s[i]) for i in idx]
