"""A5 — Novelty scout: limitations + gaps in the survey table → candidate ideas → prior-art check → shortlist.
The researcher chooses; the scout shows its evidence (LLM ideas tend to be novel but less feasible, and LLM
self-evaluation of ideas is unreliable — Si et al., 2025)."""
from __future__ import annotations

from itertools import product

from agentlab.llm import LLM
from agentlab.retrieval import tokenize

from .schemas import Idea, PaperCard

CONSTRAINTS = {"real_time": "real-time / low-latency (hearing aids, in-car)"}


def gaps(rows: list[dict]) -> list[tuple[str, str]]:
    """(method family, constraint) pairs with no paper in the survey table."""
    fams = sorted({r["family"] for r in rows if r["family"] not in ("other", "ASR")})
    have = {(r["family"], "real_time") for r in rows if r["real_time"]}
    return [(f, c) for f, c in product(fams, CONSTRAINTS) if (f, c) not in have]


def candidate_ideas(card: PaperCard, rows: list[dict], llm: LLM | None = None) -> list[Idea]:
    ideas = []
    for lim in card.limitations:
        l = lim.lower()
        if "non-stationary" in l or "stationary" in l:
            ideas.append(Idea("Decision-directed Wiener gains under non-stationary noise",
                              "Replacing the leading-silence noise estimate with minimum-statistics tracking keeps "
                              "the DD gain's advantage in non-stationary noise.",
                              "Same toy setup with babble/car noise; compare fixed vs tracked noise PSD at 0/5/10 dB.",
                              "Tracking lag may over-suppress speech onsets."))
        if "perceptual" in l:
            ideas.append(Idea("Does SNR improvement predict perceived quality for DD gains?",
                              "Ranking by SNR improvement disagrees with a perceptual metric for some α values.",
                              "Sweep α ∈ {0.9, 0.95, 0.98, 0.99}; report SNRi and a perceptual metric; check rank correlation.",
                              "Needs a validated perceptual metric or a small listening test."))
    for fam, c in gaps(rows):
        ideas.append(Idea(f"{fam} under a {CONSTRAINTS[c]} budget",
                          f"A {fam} method can meet a {CONSTRAINTS[c]} constraint with limited quality loss.",
                          "Define a latency/compute budget; distil or prune the best model; measure quality vs budget.",
                          "May already exist outside the surveyed set — check prior art."))
    return ideas


def prior_art(ideas: list[Idea], sources: list, k: int = 3, close: float = 0.5) -> list[Idea]:
    """Search for each idea; record the closest papers; flag likely duplicates by word overlap with titles."""
    for idea in ideas:
        hits = [p for s in sources for p in s.search(idea.title, k)]
        idea.prior_art = [f"{p.id}: {p.title}" for p in hits[:k]]
        words = set(tokenize(idea.title)) - {"budget", "real-time", "low-latency", "in-car"}
        overlap = max((len(words & set(tokenize(p.title + " " + p.abstract))) / max(1, len(words)) for p in hits), default=0)
        idea.novelty_flag = "close prior art" if overlap >= close else "likely novel"
    return ideas


def shortlist(card: PaperCard, rows: list[dict], sources: list, n: int = 5) -> list[Idea]:
    ideas = prior_art(candidate_ideas(card, rows), sources)
    return sorted(ideas, key=lambda i: i.novelty_flag != "likely novel")[:n]
