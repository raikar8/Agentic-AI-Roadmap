"""
title: Recall@k, MRR and nDCG
week: 4
day: 3
level: easy
time: 30
tags: retrieval, evaluation
core: yes

* `recall_at_k(ranked, relevant, k)` — |top-k ∩ relevant| / |relevant| (0 if no relevant items).
* `mrr(ranked_lists, relevant_sets)` — mean over queries of 1/rank of the first relevant item (0 if none).
* `ndcg_at_k(ranked, gains, k)` — DCG = Σ gain/log2(rank+1) over the top k, divided by the ideal DCG.
"""


import math



def recall_at_k(ranked, relevant, k):
    raise NotImplementedError  # TODO: implement


def mrr(ranked_lists, relevant_sets):
    raise NotImplementedError  # TODO: implement


def ndcg_at_k(ranked, gains, k):
    raise NotImplementedError  # TODO: implement
