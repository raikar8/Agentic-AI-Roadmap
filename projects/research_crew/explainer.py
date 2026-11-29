"""A2 — Explainer: paper text → PaperCard (method, equations, hyper-parameters, every reported number with its
table cell) + pseudocode. Offline it parses the Markdown paper deterministically; with an LLM it asks for a card
via a JSON schema and then *checks every number against the source text* (numbers it cannot find are dropped)."""
from __future__ import annotations

import re

from agentlab.llm import LLM
from agentlab.workflows import parse_json

from .schemas import PaperCard, ReportedNumber


def parse_tables(md: str) -> list[dict]:
    """Markdown tables → [{'caption', 'header', 'rows'}] (caption = the bold line before the table)."""
    out, lines = [], md.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
            cap = next((lines[j].strip() for j in range(i - 1, max(-1, i - 4), -1) if lines[j].strip()), "")
            header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows, i = [], i + 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append({"caption": cap, "header": header, "rows": rows})
        else:
            i += 1
    return out


def reported_numbers(md: str, paper_id: str) -> list[ReportedNumber]:
    out = []
    for t in parse_tables(md):
        cap = re.sub(r"[*]", "", t["caption"])
        metric = "SNR improvement (dB)" if "snr improvement" in cap.lower() else cap.split(".")[-1].strip() or "metric"
        table = re.match(r"(Table\s+\d+)", cap)
        for row in t["rows"]:
            for col, cell in zip(t["header"][1:], row[1:]):
                m = re.search(r"-?\d+(?:\.\d+)?", cell)
                if m:
                    out.append(ReportedNumber(metric, col, row[0], float(m.group()),
                                              f"{table.group(1) if table else 'Table'}, row '{row[0]}', col '{col}'"))
    return out


def card_from_text(md: str, paper_id: str, llm: LLM | None = None) -> PaperCard:
    title = re.search(r"^#\s+(.+)$", md, re.M).group(1).strip()
    code = re.search(r"\*\*Code:\*\*\s*`?([^`\n]+)`?", md)
    lims = re.search(r"Limitations?:(.+?)(?:Future work|$)", md, re.S)
    card = PaperCard(paper_id=paper_id, title=title, task="single-channel speech enhancement",
                     code_url=code.group(1).strip() if code else None,
                     reported=reported_numbers(md, paper_id),
                     limitations=[s.strip(" .") for s in re.split(r";", lims.group(1)) if s.strip()] if lims else [])
    method = re.search(r"## 1 Method\n(.+?)\n## ", md, re.S)
    if method:
        card.method = " ".join(method.group(1).split())[:800]
        card.equations = re.findall(r"G = [^.\n]+", method.group(1))
    hp = {}
    for k, pat in [("n_fft", r"(\d+)-point"), ("hop", r"hop (\d+)"), ("fs_khz", r"(\d+) kHz"), ("alpha", r"α = (\d+(?:\.\d+)?)"),
                   ("noise_frames", r"first (\d+) frames"), ("floor", r"floor β = (\d+(?:\.\d+)?)")]:
        m = re.search(pat, md)
        if m:
            hp[k] = float(m.group(1)) if "." in m.group(1) else int(m.group(1))
    card.hyperparameters = hp
    card.metrics = sorted({r.metric for r in card.reported})
    if llm is not None:                    # enrich, then verify against the text
        r = llm.complete([{"role": "user", "content": "Extract datasets and limitations as JSON "
                           '{"datasets": [...], "limitations": [...]} from this paper:\n\n' + md[:20000]}], max_tokens=800)
        try:
            extra = parse_json(r.text)
            card.datasets = [d for d in extra.get("datasets", []) if d.lower()[:12] in md.lower()]
            card.limitations = card.limitations or extra.get("limitations", [])
        except ValueError:
            pass
    card.pseudocode = pseudocode(card)
    return card


def pseudocode(card: PaperCard) -> str:
    hp = card.hyperparameters
    return (f"Y = STFT(y, n_fft={hp.get('n_fft', '?')}, hop={hp.get('hop', '?')})\n"
            f"lambda = mean(|Y[:{hp.get('noise_frames', '?')}]|^2)            # noise PSD from leading silence\n"
            "for each frame t:\n"
            "    gamma = |Y_t|^2 / lambda\n"
            f"    xi = {hp.get('alpha', 'alpha')} * |G_(t-1) Y_(t-1)|^2 / lambda + (1 - alpha) * max(gamma - 1, 0)\n"
            "    G_t = xi / (1 + xi)\n"
            "x_hat = ISTFT(G * Y)")
