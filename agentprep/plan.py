"""Turn the curriculum into a dated, day-by-day task list.

Every week has the same rhythm:
  Days 1-5  Theory section (with live figures) + coding exercise(s) + that day's questions
  Day 6     Lab & build day: the week's interactive lab, the capstone milestone, and one Claude-mastery module
  Day 7     Review day: spaced-repetition review + a timed self-test + a teach-back note
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from . import content

TOTAL_WEEKS = 12
DAY_NAMES = {1: "Theory + code", 2: "Theory + code", 3: "Theory + code", 4: "Theory + code",
             5: "Theory + code", 6: "Lab & project", 7: "Review & self-test"}

# lab key -> (title, page file, short description)
LABS = {
    "autonomy": ("Autonomy levels explorer", "app_pages/labs/autonomy.py",
                 "From autocomplete to vibe coding to fully autonomous agents: place real systems on the ladder."),
    "agent_loop": ("Agent loop X-ray", "app_pages/labs/agent_loop.py",
                   "Step through a real tool-using loop message by message, with tokens, cost and the trace."),
    "workflows": ("Workflow patterns playground", "app_pages/labs/workflows.py",
                  "Chaining, routing, parallel DAGs and evaluator-optimizer loops: latency and cost side by side."),
    "retrieval": ("Retrieval lab", "app_pages/labs/retrieval.py",
                  "BM25 vs dense vs hybrid on a paper corpus, with recall@k, MRR and nDCG you can trust."),
    "context": ("Context window & compaction", "app_pages/labs/context.py",
                "Watch the history grow every step, then clear tool results, summarise, and cache the prefix."),
    "multiagent": ("Multi-agent cost & latency", "app_pages/labs/multiagent.py",
                   "Single agent vs orchestrator-workers: tokens, wall-clock and failure risk as you add workers."),
    "mcp": ("MCP wire inspector", "app_pages/labs/mcp.py",
            "Send JSON-RPC to a from-scratch MCP-style server and read every byte that comes back."),
    "evals": ("Eval statistics lab", "app_pages/labs/evals.py",
              "pass@k vs pass^k, bootstrap intervals, judge agreement and the cost–accuracy Pareto front."),
    "injection": ("Prompt-injection red team", "app_pages/labs/injection.py",
                  "Attack a toy email agent with indirect injections, then turn on guards and watch them hold."),
    "voice_latency": ("Voice-agent latency waterfall", "app_pages/labs/voice_latency.py",
                      "Millisecond timeline of a voice turn with a tool call: streaming, fillers and speculation."),
    "turn_taking": ("Endpointing & barge-in", "app_pages/labs/turn_taking.py",
                    "Silence timeouts vs cut-offs, hysteresis, and repairing the history when the user interrupts."),
    "voice_eval": ("Voice-agent evaluation", "app_pages/labs/voice_eval.py",
                   "Simulated callers, ASR noise on tool arguments, and pass^k reliability of a voice agent."),
}


@dataclass
class Task:
    tid: str
    kind: str  # theory | exercise | quiz | lab | project | review | mock | note
    title: str
    minutes: int
    week: int
    day: int
    ref: str = ""  # exercise key / lab key / etc.


def week_day_for(start: dt.date, date: dt.date) -> tuple[int, int] | None:
    idx = (date - start).days
    if idx < 0 or idx >= TOTAL_WEEKS * 7:
        return None
    return idx // 7 + 1, idx % 7 + 1


def date_for(start: dt.date, week: int, day: int) -> dt.date:
    return start + dt.timedelta(days=(week - 1) * 7 + day - 1)


def tasks_for(week: int, day: int) -> list[Task]:
    w = content.weeks().get(week)
    if w is None:
        return []
    out: list[Task] = []
    base = f"w{week:02d}d{day}"
    if day <= 5:
        sec = next((s for s in w.days if s.day == day), None)
        if sec:
            words = len(sec.body.split())
            out.append(Task(f"{base}-theory", "theory", f"Read: {sec.title}", max(25, words // 10), week, day))
        for ex in content.exercises_for(week, day):
            out.append(Task(f"{base}-ex-{ex.key}", "exercise", f"Code: {ex.title}", ex.minutes, week, day, ex.key))
        qs = [q for q in w.questions if q.day == day]
        if qs:
            out.append(Task(f"{base}-quiz", "quiz", f"Answer {len(qs)} questions out loud, then check",
                            5 * len(qs), week, day))
    elif day == 6:
        if w.lab and w.lab in LABS:
            out.append(Task(f"{base}-lab", "lab", f"Lab: {LABS[w.lab][0]}", 45, week, day, w.lab))
        if w.project:
            out.append(Task(f"{base}-project", "project", "Capstone build (see the week page)", 120, week, day))
        cm = content.claude_modules().get(week)
        if cm:
            out.append(Task(f"{base}-claude", "claude", f"Claude, step by step: {cm.title}", 45, week, day, str(week)))
    else:
        out.append(Task(f"{base}-review", "review", "Spaced-repetition review of all due cards", 30, week, day))
        out.append(Task(f"{base}-mock", "mock", f"Timed self-test: week {week} ({w.title})", 30, week, day))
        out.append(Task(f"{base}-note", "note", "Teach-back: explain this week to a friend in 5 points", 15,
                        week, day))
    return out


def all_tasks() -> list[Task]:
    return [t for wk in range(1, TOTAL_WEEKS + 1) for d in range(1, 8) for t in tasks_for(wk, d)]


def unlocked_questions(start: dt.date, today: dt.date):
    """Questions whose scheduled day has arrived (they join the review deck)."""
    return [q for q in content.all_questions() if date_for(start, q.week, q.day) <= today]
