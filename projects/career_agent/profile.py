"""B1 — Profile builder: resume (Markdown) + public GitHub repos → evidence records that YOU verify."""
from __future__ import annotations

import json
import re
import urllib.request
from dataclasses import asdict
from pathlib import Path

from .schemas import Evidence

SKILL_VOCAB = ["python", "numpy", "pytorch", "c++", "streamlit", "speech enhancement", "acoustic echo cancellation",
               "aec", "noise suppression", "beamforming", "spatial audio", "hrtf", "itu-t", "listening tests", "asr",
               "tts", "vad", "voice agent", "rag", "evals", "mcp", "android", "on-device", "embedded", "latency",
               "turn-taking", "dsp", "mixture-of-experts", "dcunet", "statistical signal processing"]


def skills_in(text: str) -> list[str]:
    t = text.lower()
    return [s for s in SKILL_VOCAB if re.search(r"(?<![a-z])" + re.escape(s) + r"(?![a-z])", t)]


def parse_resume_md(md: str) -> list[Evidence]:
    out, section, n = [], "experience", 0
    for line in md.splitlines():
        h = re.match(r"^##\s+(.+)", line)
        if h:
            section = h.group(1).strip().lower().rstrip("s") or "experience"
            continue
        b = re.match(r"^\s*[-*]\s+(.+)", line)
        if not b:
            continue
        n += 1
        text = b.group(1).strip()
        url = re.search(r"https?://\S+", text)
        kind = {"experience": "experience", "project": "project", "skill": "skill", "paper": "paper"}.get(section, "experience")
        out.append(Evidence(f"ev{n:03d}", kind, re.sub(r"\s+—\s+https?://\S+$", "", text), skills_in(text),
                            url.group(0) if url else "resume"))
    return out


def github_repos(user: str, token: str | None = None) -> list[Evidence]:
    """Public repositories via the GitHub REST API (unauthenticated requests are rate-limited)."""
    req = urllib.request.Request(f"https://api.github.com/users/{user}/repos?per_page=100&sort=pushed",
                                 headers={"Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        repos = json.loads(r.read())
    return [Evidence(f"gh-{x['name']}", "project", f"{x['name']}: {x.get('description') or ''}".strip(": "),
                     skills_in(f"{x.get('description') or ''} {x.get('language') or ''}"), x["html_url"])
            for x in repos if not x.get("fork")]


def save(evs: list[Evidence], path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps([asdict(e) for e in evs], indent=1), encoding="utf-8")


def load(path: str | Path) -> list[Evidence]:
    return [Evidence(**d) for d in json.loads(Path(path).read_text(encoding="utf-8"))]
