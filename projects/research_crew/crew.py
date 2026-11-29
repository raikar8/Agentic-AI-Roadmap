"""The orchestrator: run the stages in order with a checkpoint after each, so a crash or a human pause resumes.

    Surveyor → Explainer → Reproducer → Validator → Novelty scout → (you pick an idea) → Co-writer
"""
from __future__ import annotations

from pathlib import Path

from agentlab.llm import LLM

from . import explainer, novelty, reproducer, surveyor, validator, writer
from .sources import FIXTURES, FixtureSource
from .state import ResearchState


def stage_survey(st: ResearchState, ctx):
    top, rows = surveyor.run(st.question, ctx["sources"], ctx.get("llm"))
    st.write("surveyor", "papers", {p.id: p for p in top})
    st.write("surveyor", "survey", rows)


def stage_explain(st: ResearchState, ctx):
    pid, md = ctx["target"]
    st.write("explainer", "cards", {pid: explainer.card_from_text(md, pid, ctx.get("llm"))})


def stage_reproduce(st: ResearchState, ctx):
    card = next(iter(st.cards.values()))
    st.write("reproducer", "runs", reproducer.reproduce(card, seeds=ctx.get("seeds", (0, 1, 2))))


def stage_validate(st: ResearchState, ctx):
    card = next(iter(st.cards.values()))
    st.write("validator", "checks", validator.compare(card, st.runs))


def stage_novelty(st: ResearchState, ctx):
    card = next(iter(st.cards.values()))
    st.write("novelty", "ideas", novelty.shortlist(card, st.survey, ctx["sources"]))


def stage_write(st: ResearchState, ctx):
    bib = writer.bibtex(list(st.papers.values()))
    tex = writer.related_work(st.survey, st.papers)
    missing = writer.check_citations(tex, bib)
    if missing:
        raise ValueError(f"citations without bibliography entries: {missing}")
    card = next(iter(st.cards.values()))
    st.write("writer", "draft", {"related_work.tex": tex, "refs.bib": bib,
                                 "reproduction_report.md": validator.report_markdown(card, st.checks, st.runs)})


STAGES = [("survey", stage_survey), ("explain", stage_explain), ("reproduce", stage_reproduce),
          ("validate", stage_validate), ("novelty", stage_novelty), ("approve:idea", None), ("write", stage_write)]


def run(question: str, checkpoint: str | Path, llm: LLM | None = None, sources=None, target=None,
        approve=None, stop_after: str | None = None) -> ResearchState:
    """Resume from `checkpoint` if it exists. `approve(state) -> bool` is the human gate before writing; if it is
    None the run pauses there (status visible in state.done)."""
    cp = Path(checkpoint)
    st = ResearchState.load(cp) if cp.exists() else ResearchState(question)
    ctx = {"sources": sources or [FixtureSource()], "llm": llm,
           "target": target or ("toy.0001", (FIXTURES / "toy_paper.md").read_text(encoding="utf-8"))}
    for name, fn in STAGES:
        if name in st.done:
            continue
        if fn is None:
            if approve is None or not approve(st):
                st.save(cp)
                return st
        else:
            fn(st, ctx)
        st.done.append(name)
        st.save(cp)
        if stop_after == name:
            return st
    return st
