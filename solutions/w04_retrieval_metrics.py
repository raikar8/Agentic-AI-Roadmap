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
    return len(set(ranked[:k]) & set(relevant)) / len(relevant) if relevant else 0.0


def mrr(ranked_lists, relevant_sets):
    tot = 0.0
    for r, rel in zip(ranked_lists, relevant_sets):
        tot += next((1 / i for i, d in enumerate(r, 1) if d in rel), 0.0)
    return tot / max(1, len(ranked_lists))


def ndcg_at_k(ranked, gains, k):
    dcg = sum(gains.get(d, 0) / math.log2(i + 1) for i, d in enumerate(ranked[:k], 1))
    ideal = sorted(gains.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 1) for i, g in enumerate(ideal, 1))
    return dcg / idcg if idcg else 0.0
