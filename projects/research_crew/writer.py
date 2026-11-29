"""A6 — Co-writer: LaTeX 'Related work' + BibTeX built ONLY from papers in the research state, and a citation
checker that fails on any \\cite key that isn't in the bibliography (no hallucinated references, ever)."""
from __future__ import annotations

import re

from .schemas import Paper


def bib_key(p: Paper) -> str:
    first = re.sub(r"[^a-z]", "", p.title.split()[0].lower()) or "paper"
    return f"{first}{p.year}{p.id.replace('.', '').replace(':', '')[-4:]}"


def bibtex(papers: list[Paper]) -> str:
    out = []
    for p in papers:
        out.append(f"@inproceedings{{{bib_key(p)},\n  title = {{{p.title}}},\n  year = {{{p.year}}},\n"
                   f"  booktitle = {{{p.venue}}},\n  note = {{{p.id}}}\n}}")
    return "\n\n".join(out)


def related_work(rows: list[dict], papers: dict[str, Paper]) -> str:
    fams: dict[str, list[str]] = {}
    for r in rows:
        fams.setdefault(r["family"], []).append(r["id"])
    parts = ["\\section{Related work}"]
    for fam, ids in fams.items():
        cites = ",".join(bib_key(papers[i]) for i in ids if i in papers)
        parts.append(f"\\paragraph{{{fam.capitalize()}.}} {len(ids)} surveyed works fall in this family "
                     f"\\cite{{{cites}}}.")
    return "\n\n".join(parts)


def check_citations(tex: str, bib: str) -> list[str]:
    keys = set(re.findall(r"@\w+\{([^,]+),", bib))
    cited = {k.strip() for grp in re.findall(r"\\cite[tp]?\{([^}]*)\}", tex) for k in grp.split(",")}
    return sorted(cited - keys)
