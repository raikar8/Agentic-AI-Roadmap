"""A4 — Validator: every reported number vs its reproduction, in code, with tolerances and seed spread."""
from __future__ import annotations

import math

from .schemas import Check, PaperCard, RunRecord

DEFAULT_TOL = {"SNR improvement (dB)": 0.3}


def compare(card: PaperCard, runs: list[RunRecord], tolerances: dict | None = None) -> list[Check]:
    tol = {**DEFAULT_TOL, **(tolerances or {})}
    by = {(r.method, r.condition.replace(" ", "")): r for r in runs}
    checks = []
    for rep in card.reported:
        t = tol.get(rep.metric, 0.05 * abs(rep.value) + 1e-9)
        run = by.get((rep.method, rep.condition.replace(" ", "")))
        if run is None or math.isnan(run.value):
            checks.append(Check(rep.method, rep.condition, rep.value, None, t, "missing", rep.where))
            continue
        allowed = max(t, 2 * run.std)            # a gap within run-to-run variation is not a failure
        diff = abs(run.value - rep.value)
        verdict = "reproduced" if diff <= allowed else ("partially" if diff <= 3 * allowed else "not reproduced")
        checks.append(Check(rep.method, rep.condition, rep.value, run.value, round(allowed, 3), verdict, rep.where))
    return checks


def ranking_claims(card: PaperCard, runs: list[RunRecord]) -> list[str]:
    """Does the best method in the paper stay best in the reproduction, per condition?"""
    notes = []
    for cond in sorted({r.condition for r in card.reported}):
        paper = sorted((r for r in card.reported if r.condition == cond), key=lambda r: -r.value)
        repro = sorted((r for r in runs if r.condition.replace(" ", "") == cond.replace(" ", "") and not math.isnan(r.value)),
                       key=lambda r: -r.value)
        if paper and repro:
            same = paper[0].method == repro[0].method
            notes.append(f"{cond}: paper best = {paper[0].method}; reproduced best = {repro[0].method} "
                         f"({'consistent' if same else 'DIFFERENT'})")
    return notes


def report_markdown(card: PaperCard, checks: list[Check], runs: list[RunRecord]) -> str:
    n = {v: sum(c.verdict == v for c in checks) for v in ("reproduced", "partially", "not reproduced", "missing")}
    lines = [f"# Reproduction report — {card.title}", "",
             f"Based on: {runs[0].based_on if runs else 'n/a'} · seeds {runs[0].seeds if runs else []}", "",
             f"**{n['reproduced']}/{len(checks)} reproduced**, {n['partially']} partially, "
             f"{n['not reproduced']} not reproduced, {n['missing']} missing.", "",
             "| Method | Condition | Reported | Reproduced | Allowed ± | Verdict | Source |", "|---|---|---|---|---|---|---|"]
    for c in checks:
        rp = "—" if c.reproduced is None else f"{c.reproduced:.2f}"
        lines.append(f"| {c.method} | {c.condition} | {c.reported:.2f} | {rp} | {c.tolerance:.2f} | {c.verdict} | {c.where} |")
    lines += ["", "**Ranking claims**", *[f"- {x}" for x in ranking_claims(card, runs)]]
    return "\n".join(lines)
