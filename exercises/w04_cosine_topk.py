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
    raise NotImplementedError  # TODO: implement


def topk(q, X, k):
    raise NotImplementedError  # TODO: implement
