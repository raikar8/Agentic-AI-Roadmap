"""Retrieval from scratch: tokenising, BM25, embeddings, cosine search, hybrid fusion, chunking and metrics.

``HashingEmbedder`` is a deterministic stand-in for a neural embedding model (feature hashing of words and
character n-grams + a random projection). It needs no download, so labs and tests run anywhere, and it behaves
like a weak embedding model: similar wording → nearby vectors. Swap in a real model (e.g. sentence-transformers,
Voyage) through the same ``embed(list[str]) -> np.ndarray`` interface.
"""
from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass, field

import numpy as np

STOP = set("a an and are as at be by for from has in is it its of on or that the to was were will with this we our "
           "which using use used can into than then their these those via over under about".split())


def tokenize(text: str, stop: bool = True) -> list[str]:
    toks = re.findall(r"[a-z0-9]+(?:[-'][a-z0-9]+)*", text.lower())
    return [t for t in toks if not (stop and t in STOP)]


class BM25:
    """Okapi BM25. score(q, d) = Σ_t idf(t) · tf·(k1+1) / (tf + k1·(1 − b + b·|d|/avgdl))."""

    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = [tokenize(d) for d in docs]
        self.N = len(docs)
        self.avgdl = sum(map(len, self.docs)) / max(1, self.N)
        self.df = Counter(t for d in self.docs for t in set(d))
        self.tf = [Counter(d) for d in self.docs]

    def idf(self, t: str) -> float:
        n = self.df.get(t, 0)
        return math.log(1 + (self.N - n + 0.5) / (n + 0.5))

    def scores(self, query: str) -> np.ndarray:
        q = tokenize(query)
        out = np.zeros(self.N)
        for i, (tf, d) in enumerate(zip(self.tf, self.docs)):
            norm = self.k1 * (1 - self.b + self.b * len(d) / (self.avgdl or 1))
            out[i] = sum(self.idf(t) * tf[t] * (self.k1 + 1) / (tf[t] + norm) for t in q if t in tf)
        return out

    def search(self, query: str, k: int = 5) -> list[tuple[int, float]]:
        s = self.scores(query)
        idx = np.argsort(-s)[:k]
        return [(int(i), float(s[i])) for i in idx if s[i] > 0]


class HashingEmbedder:
    def __init__(self, dim: int = 256, n_buckets: int = 4096, seed: int = 0):
        self.dim, self.n_buckets = dim, n_buckets
        self.proj = np.random.default_rng(seed).normal(size=(n_buckets, dim)) / math.sqrt(dim)

    def _features(self, text: str) -> np.ndarray:
        v = np.zeros(self.n_buckets)
        words = tokenize(text)
        grams = [f"w:{w}" for w in words] + [f"c:{w[i:i + 4]}" for w in words for i in range(max(1, len(w) - 3))]
        for g in grams:
            h = int(hashlib.md5(g.encode()).hexdigest(), 16)
            v[h % self.n_buckets] += 1.0 if g.startswith("w:") else 0.5
        return np.log1p(v)

    def embed(self, texts: list[str]) -> np.ndarray:
        X = np.stack([self._features(t) for t in texts]) @ self.proj
        return X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)


def cosine_topk(q: np.ndarray, X: np.ndarray, k: int = 5) -> list[tuple[int, float]]:
    qn = q / (np.linalg.norm(q) + 1e-12)
    Xn = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)
    s = Xn @ qn
    idx = np.argsort(-s)[:k]
    return [(int(i), float(s[i])) for i in idx]


def rrf(rankings: list[list[int]], k: int = 60) -> list[tuple[int, float]]:
    """Reciprocal rank fusion: score(d) = Σ_r 1/(k + rank_r(d)), ranks starting at 1."""
    sc: dict[int, float] = {}
    for r in rankings:
        for pos, d in enumerate(r, 1):
            sc[d] = sc.get(d, 0.0) + 1.0 / (k + pos)
    return sorted(sc.items(), key=lambda x: -x[1])


def mmr(q: np.ndarray, X: np.ndarray, k: int = 5, lam: float = 0.7) -> list[int]:
    """Maximal marginal relevance: pick relevant but non-redundant items."""
    rel = X @ q
    chosen: list[int] = []
    cand = list(range(len(X)))
    while cand and len(chosen) < k:
        best = max(cand, key=lambda i: lam * rel[i] - (1 - lam) * max((float(X[i] @ X[j]) for j in chosen), default=0))
        chosen.append(best)
        cand.remove(best)
    return chosen


# ---------------------------------------------------------------- chunking
def chunk_fixed(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Character windows with overlap (simple, robust baseline)."""
    if size <= overlap:
        raise ValueError("size must exceed overlap")
    out, i = [], 0
    while i < len(text):
        out.append(text[i:i + size])
        if i + size >= len(text):
            break
        i += size - overlap
    return out


def chunk_by_headings(md: str, max_chars: int = 1500) -> list[dict]:
    """Split Markdown at headings, keep the heading path as context, and split long sections by paragraph."""
    out, path = [], []
    for block in re.split(r"(?m)^(?=#{1,6} )", md):
        if not block.strip():
            continue
        m = re.match(r"(#{1,6}) (.*)", block)
        if m:
            lvl = len(m.group(1))
            path = path[:lvl - 1] + [m.group(2).strip()]
        body, buf = block, ""
        for para in re.split(r"\n\s*\n", body):
            if len(buf) + len(para) > max_chars and buf:
                out.append({"heading": " > ".join(path), "text": buf.strip()})
                buf = ""
            buf += para + "\n\n"
        if buf.strip():
            out.append({"heading": " > ".join(path), "text": buf.strip()})
    return out


# ---------------------------------------------------------------- metrics
def recall_at_k(retrieved: list, relevant: set, k: int) -> float:
    return len(set(retrieved[:k]) & relevant) / max(1, len(relevant))


def mrr(retrieved: list, relevant: set) -> float:
    for i, d in enumerate(retrieved, 1):
        if d in relevant:
            return 1.0 / i
    return 0.0


def ndcg_at_k(retrieved: list, gains: dict, k: int) -> float:
    dcg = sum(gains.get(d, 0) / math.log2(i + 1) for i, d in enumerate(retrieved[:k], 1))
    ideal = sorted(gains.values(), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 1) for i, g in enumerate(ideal, 1))
    return dcg / idcg if idcg else 0.0


@dataclass
class Index:
    """A small hybrid index over documents with metadata: BM25 + embeddings, fused with RRF."""
    docs: list[dict]                       # each has "text" and any metadata
    embedder: HashingEmbedder = field(default_factory=HashingEmbedder)

    def __post_init__(self):
        texts = [d["text"] for d in self.docs]
        self.bm25 = BM25(texts)
        self.X = self.embedder.embed(texts) if texts else np.zeros((0, self.embedder.dim))

    def search(self, query: str, k: int = 5, mode: str = "hybrid") -> list[dict]:
        if not self.docs:
            return []
        lex = [i for i, _ in self.bm25.search(query, k=max(20, k))]
        q = self.embedder.embed([query])[0]
        sem = [i for i, _ in cosine_topk(q, self.X, k=max(20, k))]
        order = lex if mode == "bm25" else sem if mode == "dense" else [i for i, _ in rrf([lex, sem])]
        return [dict(self.docs[i], _rank=r) for r, i in enumerate(order[:k], 1)]
