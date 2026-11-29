"""B2 — Resume tailor: JD → requirements → matching verified evidence → bullets that cite evidence → verifier.
Offline it selects evidence verbatim (safe by construction); with an LLM it rephrases and the verifier enforces
that nothing was added. Bullets that fail are dropped and reported, never 'fixed' by inventing."""
from __future__ import annotations

import re

from agentlab.llm import LLM
from agentlab.retrieval import Index

from . import verifier
from .profile import skills_in
from .schemas import Bullet, Evidence, Job


def requirements(job: Job) -> dict:
    t = job.description
    nice = re.split(r"nice to have:|a plus|bonus:", t, flags=re.I)
    must_text = nice[0]
    return {"must": skills_in(job.title + " " + must_text),
            "nice": [s for s in skills_in(" ".join(nice[1:])) if s not in skills_in(must_text)]}


def match(evidence: list[Evidence], reqs: list[str], k: int = 2) -> dict[str, list[Evidence]]:
    ver = [e for e in evidence if e.verified]
    if not ver:
        return {r: [] for r in reqs}
    idx = Index([{"text": e.text + " " + " ".join(e.skills), "id": e.id} for e in ver])
    by = {e.id: e for e in ver}
    return {r: [by[h["id"]] for h in idx.search(r, k) if r in by[h["id"]].skills or r in by[h["id"]].text.lower()]
            for r in reqs}


def draft_bullets(job: Job, evidence: list[Evidence], llm: LLM | None = None, max_bullets: int = 6) -> list[Bullet]:
    reqs = requirements(job)
    got = match(evidence, reqs["must"] + reqs["nice"])
    bullets, used = [], set()
    for req, evs in got.items():
        for e in evs:
            if e.id in used:
                continue
            used.add(e.id)
            text = e.text
            if llm is not None:
                r = llm.complete([{"role": "user", "content":
                                   "Rewrite this resume line to emphasise '" + req + "' for the job '" + job.title +
                                   "'. Use ONLY facts in the line; add no numbers, tools or claims. One line.\n\n" + e.text}],
                                 max_tokens=120)
                text = r.text.strip() or e.text
            bullets.append(Bullet(text, [e.id], req))
            break
        if len(bullets) >= max_bullets:
            break
    return bullets


def tailor(job: Job, evidence: list[Evidence], llm: LLM | None = None) -> dict:
    ev = {e.id: e for e in evidence}
    out, rejected = [], []
    for b in draft_bullets(job, evidence, llm):
        probs = verifier.check(b, ev)
        (rejected if probs else out).append((b, probs))
    reqs = requirements(job)
    covered = {b.requirement for b, _ in out}
    return {"bullets": [b for b, _ in out], "rejected": rejected,
            "covered": sorted(covered), "gaps": [r for r in reqs["must"] if r not in covered]}


def render_markdown(name: str, job: Job, result: dict) -> str:
    lines = [f"# {name}", f"*Tailored for: {job.title} — {job.company}*", "", "## Selected experience"]
    lines += [f"- {b.text}" for b in result["bullets"]]
    lines += ["", f"<!-- coverage: {', '.join(result['covered'])} | honest gaps: {', '.join(result['gaps']) or 'none'} -->"]
    return "\n".join(lines)
