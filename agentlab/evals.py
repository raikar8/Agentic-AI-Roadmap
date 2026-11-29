"""Evaluation maths for agents: pass@k vs pass^k, confidence intervals, judge agreement, cost-aware comparison.

pass@k  P(at least one of k attempts succeeds) — the right metric when a verifier can pick the good attempt
        (code with tests). Unbiased estimator from n samples with c successes (Chen et al., 2021, Codex paper).
pass^k  P(all k attempts succeed) — the right metric for an agent users rely on every time (τ-bench, 2024).
"""
from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np


def pass_at_k(n: int, c: int, k: int) -> float:
    """1 − C(n−c, k)/C(n, k), computed stably."""
    if n - c < k:
        return 1.0
    return 1.0 - float(np.prod(1.0 - k / np.arange(n - c + 1, n + 1)))


def pass_hat_k(n: int, c: int, k: int) -> float:
    """Unbiased estimate of P(k independent trials all succeed): C(c, k)/C(n, k)."""
    if k > n:
        raise ValueError("k > n")
    return math.comb(c, k) / math.comb(n, k)


def bootstrap_ci(values: Sequence[float], stat: Callable = np.mean, n_boot: int = 2000, alpha: float = 0.05,
                 seed: int = 0) -> tuple[float, float, float]:
    """(estimate, low, high) percentile-bootstrap interval."""
    x = np.asarray(values, float)
    rng = np.random.default_rng(seed)
    boots = np.array([stat(rng.choice(x, len(x), replace=True)) for _ in range(n_boot)])
    return float(stat(x)), float(np.quantile(boots, alpha / 2)), float(np.quantile(boots, 1 - alpha / 2))


def paired_bootstrap_diff(a: Sequence[float], b: Sequence[float], n_boot: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    """CI of mean(b − a) on the same tasks. If the interval excludes 0, the difference is unlikely to be noise."""
    d = np.asarray(b, float) - np.asarray(a, float)
    return bootstrap_ci(d, n_boot=n_boot, seed=seed)


def cohen_kappa(a: Sequence, b: Sequence) -> float:
    """Agreement between two raters beyond chance: (p_o − p_e)/(1 − p_e)."""
    a, b = list(a), list(b)
    labels = sorted(set(a) | set(b), key=str)
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def position_consistency(judge: Callable[[str, str, str], str], items: list[tuple[str, str, str]]) -> float:
    """For pairwise judges: fraction of (question, A, B) items where swapping A and B flips the verdict
    consistently ('A' ↔ 'B'). Low values reveal position bias."""
    ok = 0
    for q, x, y in items:
        v1, v2 = judge(q, x, y), judge(q, y, x)
        ok += (v1 == "A" and v2 == "B") or (v1 == "B" and v2 == "A") or (v1 == v2 == "tie")
    return ok / max(1, len(items))


def pareto_front(points: list[tuple[str, float, float]]) -> list[str]:
    """points = (name, cost, accuracy). A system is on the front if nothing is both cheaper-or-equal and
    more-accurate-or-equal (and strictly better in one). 'AI Agents That Matter' (Kapoor et al., 2024)."""
    front = []
    for n, c, a in points:
        dominated = any((c2 <= c and a2 >= a) and (c2 < c or a2 > a) for _, c2, a2 in points)
        if not dominated:
            front.append(n)
    return front


@dataclass
class Case:
    id: str
    input: str
    expected: object = None
    tags: tuple[str, ...] = ()


def run_suite(system: Callable[[str], object], cases: list[Case], grader: Callable[[Case, object], float],
              trials: int = 1) -> list[dict]:
    """Run every case `trials` times; grader returns a score in [0, 1]. Returns one row per trial."""
    rows = []
    for c in cases:
        for t in range(trials):
            try:
                out = system(c.input)
                s = float(grader(c, out))
                err = ""
            except Exception as e:
                out, s, err = None, 0.0, f"{type(e).__name__}: {e}"
            rows.append({"case": c.id, "trial": t, "score": s, "output": out, "error": err, "tags": c.tags})
    return rows
