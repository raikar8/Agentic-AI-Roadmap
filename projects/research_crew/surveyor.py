"""A1 — Surveyor: question → perspectives → multi-source search → dedupe → rank → citation hop → survey table.

The pipeline is a workflow; the *search* step can be agentic (``agentic_search``) — the model decides which
queries to run with a search tool and when coverage is enough. Offline everything is deterministic.
"""
from __future__ import annotations

import re

from agentlab import Agent, ScriptedLLM, reply, tool
from agentlab.llm import LLM, last_user_text
from agentlab.workflows import parse_json

from .schemas import Paper

PERSPECTIVES = ["method", "task", "evaluation metric", "constraint (real-time, embedded)", "dataset or condition"]


def expand_queries(question: str, llm: LLM | None = None, n: int = 5) -> list[str]:
    """Perspective-guided query expansion (after STORM). With an LLM: ask for JSON; offline: templates."""
    if llm is not None:
        r = llm.complete([{"role": "user", "content":
                           f"Research question: {question}\nWrite {n} short search queries, each from a different "
                           f"perspective ({', '.join(PERSPECTIVES)}). Reply with a JSON list of strings."}],
                         max_tokens=400)
        try:
            qs = [str(q) for q in parse_json(r.text)][:n]
            if qs:
                return [question] + qs
        except ValueError:
            pass
    words = question.lower()
    extra = {"method": f"{words} method", "task": f"{words} benchmark task",
             "evaluation metric": f"{words} evaluation metric quality",
             "constraint (real-time, embedded)": f"{words} real-time low-latency embedded",
             "dataset or condition": f"{words} noise conditions dataset"}
    return [question] + [extra[p] for p in PERSPECTIVES][: n]


def norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def dedupe(papers: list[Paper]) -> list[Paper]:
    seen_ids, seen_titles, out = set(), set(), []
    for p in papers:
        nt = norm_title(p.title)
        if p.id in seen_ids or nt in seen_titles:
            continue
        seen_ids.add(p.id)
        seen_titles.add(nt)
        out.append(p)
    return out


def search_all(queries: list[str], sources: list, per_query: int = 8) -> list[Paper]:
    hits: list[Paper] = []
    for q in queries:
        for s in sources:
            hits += s.search(q, per_query)
    return dedupe(hits)


def rank(papers: list[Paper], question: str, sources: list, now_year: int = 2026, k: int = 12) -> list[Paper]:
    """Relevance (rank in a hybrid search for the question) + citation signal + mild recency."""
    rel_rank = {}
    for s in sources:
        for i, p in enumerate(s.search(question, 50)):
            rel_rank.setdefault(p.id, i)
    cited = {pid: sum(pid in q.cites for q in papers) for pid in (p.id for p in papers)}

    def score(p: Paper) -> float:
        rel = 1.0 / (1 + rel_rank.get(p.id, 60))
        return rel + 0.05 * cited.get(p.id, 0) + 0.01 * max(0, 5 - (now_year - p.year))
    return sorted(papers, key=score, reverse=True)[:k]


def citation_hop(top: list[Paper], sources: list, max_new: int = 5) -> list[Paper]:
    """One hop through the citation graph from the top 3: papers they cite and papers citing them."""
    new: list[Paper] = []
    have = {p.id for p in top}
    for p in top[:3]:
        cand = []
        for s in sources:
            cand += [s.get(c) for c in p.cites] + s.cited_by(p.id)
        for c in cand:
            if c is not None and c.id not in have:
                have.add(c.id)
                new.append(c)
    return new[:max_new]


def method_family(p: Paper) -> str:
    t = f"{p.title} {p.abstract}".lower()
    for fam, keys in [("diffusion / generative", ["diffusion", "score-based"]),
                      ("complex-domain DNN", ["complex"]), ("mixture-of-experts", ["mixture-of-experts"]),
                      ("statistical gain (Wiener/MMSE)", ["wiener", "a priori snr", "spectral subtraction", "mmse"]),
                      ("adaptive filtering", ["nlms", "adaptive filter"]), ("ASR", ["recognition"])]:
        if any(k in t for k in keys):
            return fam
    return "other"


def survey_table(papers: list[Paper]) -> list[dict]:
    rows = []
    for p in papers:
        t = f"{p.title} {p.abstract}".lower()
        rows.append({"id": p.id, "title": p.title, "year": p.year, "venue": p.venue, "family": method_family(p),
                     "real_time": any(k in t for k in ["real-time", "latency", "embedded", "microcontroller", "hearing aid"]),
                     "code": bool(p.code_url)})
    return rows


def verify_citations(rows: list[dict], known_ids: set[str]) -> list[str]:
    """Every row must cite a paper actually returned in this run. Returns the offending ids."""
    return [r["id"] for r in rows if r["id"] not in known_ids]


def run(question: str, sources: list, llm: LLM | None = None, k: int = 10) -> tuple[list[Paper], list[dict]]:
    queries = expand_queries(question, llm)
    found = search_all(queries, sources)
    top = rank(found, question, sources, k=k)
    top = dedupe(top + citation_hop(top, sources))
    rows = survey_table(top)
    bad = verify_citations(rows, {p.id for p in found} | {p.id for p in top})
    assert not bad, f"unverifiable rows: {bad}"
    return top, rows


# ---------------------------------------------------------------- agentic variant (the loop decides the searches)
def make_search_tool(sources: list, seen: dict):
    @tool
    def search_papers(query: str, limit: int = 6) -> list[dict]:
        """Search the paper index by keywords. Returns id, title, year and venue for each hit.

        Args:
            query: Keywords, e.g. "complex ratio mask speech enhancement".
            limit: Maximum number of results (1-10).
        """
        out = []
        for s in sources:
            for p in s.search(query, min(10, max(1, limit))):
                seen[p.id] = p
                out.append({"id": p.id, "title": p.title, "year": p.year, "venue": p.venue})
        return out[:limit]
    return search_papers


def offline_search_policy(queries: list[str]):
    """A tiny rule-based 'model' for offline runs: issue each query once, then stop with the IDs it saw."""
    state = {"i": 0}

    def policy(messages, system, tools):
        if state["i"] < len(queries):
            q = queries[state["i"]]
            state["i"] += 1
            return reply(f"Searching: {q}", ("search_papers", {"query": q, "limit": 6}))
        ids = sorted(set(re.findall(r"toy\.\d{4}", " ".join(str(m["content"]) for m in messages))))
        return reply("Coverage looks sufficient. Relevant ids: " + ", ".join(ids))
    return policy


def agentic_search(question: str, sources: list, llm: LLM | None = None, max_steps: int = 8) -> dict[str, Paper]:
    seen: dict[str, Paper] = {}
    queries = expand_queries(question)
    llm = llm or ScriptedLLM(policy=offline_search_policy(queries))
    system = ("You are the Surveyor. Use search_papers with varied queries (method, task, metric, constraints) until "
              "you have good coverage, then list the relevant paper ids. Never invent ids.")
    Agent(llm, [make_search_tool(sources, seen)], system=system,
          budget=__import__("agentlab").Budget(max_steps=max_steps), name="surveyor").run(question)
    return seen
