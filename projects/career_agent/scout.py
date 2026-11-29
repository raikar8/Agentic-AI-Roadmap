"""B3 — Job scout: public ATS job-board APIs → normalised jobs → filters → explained fit scores.

Live boards (no auth needed for published jobs):
  Greenhouse  https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true   (developers.greenhouse.io/job-board.html)
  Lever       https://api.lever.co/v0/postings/{company}?mode=json                     (github.com/lever/postings-api)
  Ashby       https://api.ashbyhq.com/posting-api/job-board/{name}                     (developers.ashbyhq.com)
Keep a list of target companies and their board tokens; respect rate limits; cache responses.
"""
from __future__ import annotations

import html
import json
import re
import urllib.request
from pathlib import Path

from .profile import skills_in
from .schemas import Evidence, Job

FIX = Path(__file__).resolve().parent / "fixtures" / "jobs"
DOMAIN = ["voice agent", "voice", "speech", "audio", "dsp", "asr", "tts", "conversational", "real-time", "latency"]


def _get(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "agent-lab-career-agent/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def _clean(h: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(h or ""))).strip()


def greenhouse(token: str, data=None) -> list[Job]:
    d = data or _get(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true")
    return [Job(f"gh-{j['id']}", token, j["title"], (j.get("location") or {}).get("name", ""),
                "remote" in (j.get("location") or {}).get("name", "").lower(), j.get("absolute_url", ""),
                _clean(j.get("content", "")), "greenhouse", j.get("updated_at", "")) for j in d.get("jobs", [])]


def lever(company: str, data=None) -> list[Job]:
    d = data or _get(f"https://api.lever.co/v0/postings/{company}?mode=json")
    return [Job(f"lv-{j['id']}", company, j["text"], (j.get("categories") or {}).get("location", ""),
                j.get("workplaceType") == "remote", j.get("hostedUrl", ""),
                _clean(j.get("descriptionPlain") or j.get("description", "")), "lever") for j in d]


def ashby(name: str, data=None) -> list[Job]:
    d = data or _get(f"https://api.ashbyhq.com/posting-api/job-board/{name}")
    return [Job(f"ab-{j['id']}", name, j["title"], j.get("location", ""), bool(j.get("isRemote")),
                j.get("jobUrl", ""), _clean(j.get("descriptionHtml") or j.get("descriptionPlain", "")), "ashby",
                j.get("publishedAt", "")) for j in d.get("jobs", [])]


def fixture_jobs() -> list[Job]:
    out = []
    for f in sorted(FIX.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        out += {"greenhouse": greenhouse, "lever": lever, "ashby": ashby}[d["ats"]](d["board"], d["payload"])
    return out


def dedupe(jobs: list[Job]) -> list[Job]:
    seen, out = set(), []
    for j in jobs:
        k = (j.company.lower(), re.sub(r"\W+", " ", j.title.lower()).strip(), j.location.lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def keep(job: Job, locations: list[str], remote_ok: bool = True) -> bool:
    loc = job.location.lower()
    return (remote_ok and job.remote) or any(l.lower() in loc for l in locations)


def score(job: Job, evidence: list[Evidence]) -> dict:
    """Explainable rubric (0–100): skill overlap with verified evidence, domain fit, seniority signal."""
    verified = [e for e in evidence if e.verified]
    mine = {s for e in verified for s in e.skills}
    wanted = set(skills_in(job.title + " " + job.description))
    overlap = sorted(mine & wanted)
    missing = sorted(wanted - mine)
    t = (job.title + " " + job.description).lower()
    domain = [d for d in DOMAIN if d in t]
    s = 60 * (len(overlap) / max(1, len(wanted))) + 30 * min(1, len(domain) / 4) + (10 if re.search(r"senior|staff|lead", t) else 5)
    return {"job_id": job.id, "score": round(s, 1), "overlap": overlap, "missing": missing, "domain": domain,
            "why": f"{len(overlap)}/{len(wanted)} required skills evidenced; domain signals: {', '.join(domain) or 'none'}"}
