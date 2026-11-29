from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Evidence:
    id: str
    kind: str                     # experience | project | skill | paper
    text: str
    skills: list[str] = field(default_factory=list)
    source: str = ""              # resume line, repo URL, paper URL
    verified: bool = False        # set by YOU; unverified evidence is never used


@dataclass
class Job:
    id: str
    company: str
    title: str
    location: str
    remote: bool
    url: str
    description: str
    source: str                   # greenhouse | lever | ashby | fixture
    posted: str = ""


@dataclass
class Bullet:
    text: str
    cites: list[str]
    requirement: str = ""


@dataclass
class Contact:
    name: str
    role: str
    company: str
    why: str
    source_url: str               # where this public, professional info was published


@dataclass
class Draft:
    contact: str
    job_id: str
    subject: str
    body: str
    status: str = "draft"         # draft | approved | sent (by you) | replied
