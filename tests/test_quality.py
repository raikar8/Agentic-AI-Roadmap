"""Content quality gates — the rubric from docs/SPEC.md, enforced so it can't silently erode.

v1 relied on careful writing and a final review. v2 makes the rules executable: if a change adds a theory day without
a source, links to an unreviewed domain, or mentions a file or command that doesn't exist, CI fails.
"""
import importlib.util
import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\]\((https?://[^)\s]+)\)")
DOCS = [ROOT / "README.md", ROOT / "projects" / "README.md"]
CURRICULUM = sorted((ROOT / "content").rglob("*.md")) + DOCS

MIN_WORDS_PER_DAY = 120          # rubric: an explained idea, not a bullet list
MIN_WORDS_PER_ANSWER = 15        # rubric: a model answer you could say out loud
PLANNED_PATHS = {".claude/skills/paper-card/SKILL.md"}   # where the learner moves files during the course


def _days():
    from agentprep import content
    return [(wk, d) for wk, w in content.weeks().items() for d in w.days]


@pytest.mark.parametrize("wk,day", [(wk, d.day) for wk, d in _days()])
def test_theory_day_meets_rubric(wk, day):
    from agentprep import content
    d = next(x for x in content.weeks()[wk].days if x.day == day)
    words = len(re.sub(r"```.*?```", " ", d.body, flags=re.S).split())
    assert words >= MIN_WORDS_PER_DAY, f"W{wk} D{day} has {words} words of prose (min {MIN_WORDS_PER_DAY})"
    assert LINK.search(d.body), f"W{wk} D{day} cites no source"


def test_every_answer_is_substantive():
    from agentprep import content
    short = [(q.week, q.text[:60]) for q in content.all_questions() if len(q.answer.split()) < MIN_WORDS_PER_ANSWER]
    assert not short, short


def test_links_are_https_and_domains_reviewed():
    allowed = {line.split("#")[0].strip() for line in (ROOT / "content/allowed_domains.txt").read_text().splitlines()
               if line.strip() and not line.startswith("#")}
    bad, new = [], set()
    for f in CURRICULUM:
        for u in LINK.findall(f.read_text(encoding="utf-8")):
            if not u.startswith("https://"):
                bad.append((f.name, u))
            host = urlparse(u).netloc.lower()
            if host not in allowed:
                new.add((host, f.name))
    assert not bad, f"non-https links: {bad}"
    assert not new, f"unreviewed domains (add to content/allowed_domains.txt after review): {sorted(new)}"


def test_reading_list_entries_are_complete_and_unique():
    lines = [line for line in (ROOT / "content/reading.md").read_text(encoding="utf-8").splitlines()
             if line.startswith("- [")]
    fmt = re.compile(r"^- \[[^\]]+\]\(https://[^)]+\) — .+(19|20)\d\d.*\. .+")
    assert all(fmt.match(line) for line in lines), [line[:80] for line in lines if not fmt.match(line)]
    urls = [LINK.search(line).group(1) for line in lines]
    dupes = {u for u in urls if urls.count(u) > 1}
    assert not dupes, dupes


def test_referenced_files_exist():
    """Catches the v1 bug class: text describing files/flags that the code doesn't have."""
    pat = re.compile(r"(?<![\w/.])((?:projects|agentlab|app_pages|tools|exercises|solutions|skills|tests|scripts|"
                     r"docs|\.claude|\.github|content)/[\w./-]+\.(?:py|md|json|csv|yml|txt|ps1))")
    missing = set()
    for f in CURRICULUM + [ROOT / "CLAUDE.md"]:
        if f.exists():
            missing |= {p for p in pat.findall(f.read_text(encoding="utf-8"))
                        if not (ROOT / p).exists() and p not in PLANNED_PATHS and "NN" not in p}
    assert not missing, sorted(missing)


def test_referenced_modules_exist():
    mods = set()
    for f in CURRICULUM + [ROOT / "CLAUDE.md"]:
        if f.exists():
            mods |= set(re.findall(r"python -m ((?:agentlab|projects)[\w.]*)", f.read_text(encoding="utf-8")))
    assert mods and not [m for m in mods if importlib.util.find_spec(m) is None]


def test_dated_facts_carry_a_date():
    """Prices and 'current' claims rot. Pages that state them must say when they were checked."""
    for rel in ["agentlab/cost.py", "content/deep/toolbox.md"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert re.search(r"\b20\d\d\b", text) and re.search(r"checked|as checked|as of", text, re.I), rel
