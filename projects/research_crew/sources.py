"""Where papers come from. Offline: the fictional fixture corpus. Online: official scholarly APIs.

Live sources use only the standard library (urllib) so they work on Windows without extra packages. Respect each
API's terms and rate limits, and cache responses (``cache_dir``) so runs are reproducible.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Protocol

from agentlab.retrieval import Index

from .schemas import Paper

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class Source(Protocol):
    def search(self, query: str, limit: int = 10) -> list[Paper]: ...
    def get(self, paper_id: str) -> Paper | None: ...
    def cited_by(self, paper_id: str) -> list[Paper]: ...


class FixtureSource:
    """Hybrid search over fixtures/corpus.json (fictional papers)."""

    def __init__(self, path: Path = FIXTURES / "corpus.json"):
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        self.papers = {p["id"]: Paper(**p) for p in d["papers"]}
        self.relevance = d.get("relevance", {})
        self.index = Index([{"text": f"{p.title}. {p.abstract}", "id": p.id} for p in self.papers.values()])

    def search(self, query: str, limit: int = 10, mode: str = "hybrid") -> list[Paper]:
        return [self.papers[h["id"]] for h in self.index.search(query, k=limit, mode=mode)]

    def get(self, paper_id: str) -> Paper | None:
        return self.papers.get(paper_id)

    def cited_by(self, paper_id: str) -> list[Paper]:
        return [p for p in self.papers.values() if paper_id in p.cites]


class _Cached:
    def __init__(self, cache_dir: str | Path = ".cache/research_crew", min_interval_s: float = 3.0):
        self.cache = Path(cache_dir)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.min_interval_s, self._last = min_interval_s, 0.0

    def fetch(self, url: str, headers: dict | None = None) -> bytes:
        f = self.cache / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".bin")
        if f.exists():
            return f.read_bytes()
        wait = self.min_interval_s - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)                     # be polite: rate-limit our own requests
        req = urllib.request.Request(url, headers={"User-Agent": "agent-lab-research-crew/0.1", **(headers or {})})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        self._last = time.time()
        f.write_bytes(data)
        return data


class ArxivSource(_Cached):
    """arXiv API (Atom feed). https://info.arxiv.org/help/api/ — keep requests slow (≥3 s apart)."""
    NS = {"a": "http://www.w3.org/2005/Atom"}

    def search(self, query: str, limit: int = 10) -> list[Paper]:
        q = urllib.parse.urlencode({"search_query": f"all:{query}", "max_results": limit})
        root = ET.fromstring(self.fetch(f"https://export.arxiv.org/api/query?{q}"))
        out = []
        for e in root.findall("a:entry", self.NS):
            pid = e.findtext("a:id", "", self.NS).rsplit("/", 1)[-1]
            out.append(Paper(id=f"arxiv:{pid}", title=" ".join(e.findtext("a:title", "", self.NS).split()),
                             year=int(e.findtext("a:published", "0000", self.NS)[:4]), venue="arXiv",
                             abstract=" ".join(e.findtext("a:summary", "", self.NS).split()), source="arxiv"))
        return out

    def get(self, paper_id: str) -> Paper | None:
        hits = self.search(paper_id.replace("arxiv:", ""), 1)
        return hits[0] if hits else None

    def cited_by(self, paper_id: str) -> list[Paper]:
        return []            # arXiv has no citation graph; use SemanticScholarSource for that


class SemanticScholarSource(_Cached):
    """Semantic Scholar Graph API. https://api.semanticscholar.org/api-docs/ (an API key raises rate limits)."""
    FIELDS = "title,year,venue,abstract,externalIds"

    def __init__(self, api_key: str | None = None, **kw):
        super().__init__(**kw)
        self.headers = {"x-api-key": api_key} if api_key else {}

    def _paper(self, d: dict) -> Paper:
        ext = d.get("externalIds") or {}
        pid = f"arxiv:{ext['ArXiv']}" if ext.get("ArXiv") else f"s2:{d.get('paperId')}"
        return Paper(id=pid, title=d.get("title") or "", year=d.get("year") or 0, venue=d.get("venue") or "",
                     abstract=d.get("abstract") or "", source="semantic_scholar")

    def search(self, query: str, limit: int = 10) -> list[Paper]:
        q = urllib.parse.urlencode({"query": query, "limit": limit, "fields": self.FIELDS})
        d = json.loads(self.fetch(f"https://api.semanticscholar.org/graph/v1/paper/search?{q}", self.headers))
        return [self._paper(x) for x in d.get("data", [])]

    def get(self, paper_id: str) -> Paper | None:
        key = paper_id.replace("arxiv:", "arXiv:").replace("s2:", "")
        d = json.loads(self.fetch(f"https://api.semanticscholar.org/graph/v1/paper/{key}?fields={self.FIELDS}", self.headers))
        return self._paper(d)

    def cited_by(self, paper_id: str) -> list[Paper]:
        key = paper_id.replace("arxiv:", "arXiv:").replace("s2:", "")
        d = json.loads(self.fetch(f"https://api.semanticscholar.org/graph/v1/paper/{key}/citations?fields={self.FIELDS}&limit=20", self.headers))
        return [self._paper(x["citingPaper"]) for x in d.get("data", []) if x.get("citingPaper")]
