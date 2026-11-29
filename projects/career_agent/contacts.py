"""B4a — Contact finder: only public, professional information published for that purpose, each with its source.
No email guessing, no dossiers, minimal fields."""
from __future__ import annotations

import json
from pathlib import Path

from .schemas import Contact, Job

FIX = Path(__file__).resolve().parent / "fixtures" / "people_public.json"
RELEVANT = ["voice", "speech", "audio", "research", "engineering manager", "head of"]


def find(job: Job, people_path: Path = FIX) -> list[Contact]:
    people = json.loads(Path(people_path).read_text(encoding="utf-8"))["people"]
    out = []
    for p in people:
        if p["company"].lower() == job.company.lower() and any(k in p["role"].lower() for k in RELEVANT):
            out.append(Contact(p["name"], p["role"], p["company"], p["why"], p["source_url"]))
    return out
