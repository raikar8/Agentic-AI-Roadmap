"""The learning loop: turn progress.json into "am I on pace, where am I weak, what next?".

Pure functions (no Streamlit), so they are unit-tested. The Insights page renders them; the export gives you a file
to bring to a review session ("here is my data after two weeks — what should change?").
"""
from __future__ import annotations

import datetime as dt
from collections import defaultdict

from . import content, plan, srs


def pace(data: dict, start: dt.date, today: dt.date) -> dict:
    """Planned vs done tasks up to today, the recent rate and a projected finish date."""
    tasks = plan.all_tasks()
    planned = [t for t in tasks if plan.date_for(start, t.week, t.day) <= today]
    done_dates = sorted(dt.date.fromisoformat(v) for v in data["done"].values())
    window = 14
    recent = sum(1 for d in done_dates if (today - d).days < window)
    rate = recent / window                                   # tasks per day, last two weeks
    left = len(tasks) - len(data["done"])
    finish = today + dt.timedelta(days=int(left / rate)) if rate > 0 else None
    planned_end = start + dt.timedelta(days=plan.TOTAL_WEEKS * 7 - 1)
    return {"planned": len(planned), "done": len(data["done"]), "total": len(tasks), "behind": len(planned) - len(
        [t for t in planned if t.tid in data["done"]]), "rate_per_day": round(rate, 2), "projected_finish": finish,
            "planned_end": planned_end, "late_days": (finish - planned_end).days if finish else None}


def weekly(data: dict) -> list[dict]:
    rows = []
    for wk, w in content.weeks().items():
        tasks = [t for d in range(1, 8) for t in plan.tasks_for(wk, d)]
        cards = [data["cards"].get(q.qid) for q in w.questions]
        rows.append({"week": wk, "title": w.title,
                     "tasks_done": sum(t.tid in data["done"] for t in tasks) / max(1, len(tasks)),
                     "cards_solid": sum(srs.mastery(c) in ("solid", "mastered") for c in cards) / max(1, len(cards))})
    return rows


def weak_topics(data: dict, min_answers: int = 2) -> list[dict]:
    """Average mock score (0–3) per question tag, weakest first. Tags with too few answers are left out."""
    qidx = content.question_index()
    by_tag: dict[str, list[int]] = defaultdict(list)
    for m in data.get("mocks", []):
        for qid, score in m.get("scores", []):
            q = qidx.get(qid)
            for tag in (q.tags if q else []):
                by_tag[tag].append(score)
    rows = [{"tag": t, "avg": round(sum(s) / len(s), 2), "n": len(s),
             "week": min((q.week for q in qidx.values() if t in q.tags), default=None)}
            for t, s in by_tag.items() if len(s) >= min_answers]
    return sorted(rows, key=lambda r: (r["avg"], -r["n"]))


def next_actions(data: dict, start: dt.date, today: dt.date) -> list[str]:
    """A short, ordered to-do list derived from the data — the point of measuring is to change what you do."""
    p, out = pace(data, start, today), []
    due = [q for q in plan.unlocked_questions(start, today)
           if data["cards"].get(q.qid, {}).get("reps", 0) > 0 and srs.is_due(data["cards"].get(q.qid), today)]
    if p["behind"] > 20:
        out.append(f"You are {p['behind']} tasks behind plan. Do exercises and quizzes first, or move your start "
                   "date on Settings rather than skipping weeks.")
    if due:
        out.append(f"Review {len(due)} due card(s) before new theory — spaced repetition only works if you keep up.")
    weak = weak_topics(data)
    if weak and weak[0]["avg"] < 1.5:
        w = weak[0]
        out.append(f"Weakest topic in mock interviews: **{w['tag']}** (avg {w['avg']}/3 over {w['n']} answers)"
                   + (f" — re-read week {w['week']} and redo its exercise." if w["week"] else "."))
    if not data.get("mocks"):
        out.append("No mock interviews yet: do one 15-minute self-test this week so this page can find weak topics.")
    if p["late_days"] and p["late_days"] > 7:
        out.append(f"At your current pace you finish about {p['late_days']} days after the plan ends. "
                   "Either add 20 minutes a day or plan for it now.")
    return out or ["On pace with no weak spots in the data. Keep going, and do a mock interview each week."]


def export(data: dict, start: dt.date, today: dt.date) -> dict:
    """A compact summary to bring to a review (no notes text, nothing personal beyond progress)."""
    p = pace(data, start, today)
    return {"generated": today.isoformat(), "start": start.isoformat(), "pace": {k: (v.isoformat() if isinstance(
        v, dt.date) else v) for k, v in p.items()}, "weekly": weekly(data), "weak_topics": weak_topics(data),
            "mocks": [{"date": m["date"], "label": m["label"], "pct": m["pct"]} for m in data.get("mocks", [])],
            "exercises_passed": sorted(k for k, v in data.get("exercise_status", {}).items() if v.get("ok"))}
