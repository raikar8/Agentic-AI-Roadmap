import datetime as dt

import pandas as pd
import streamlit as st

from agentprep import content, plan, progress, srs
from agentprep.content import PHASES
from agentprep.ui import data, go_theory

d = data()
start = progress.start_date(d)
today = dt.date.today()
cur = plan.week_day_for(start, today)

st.title("Roadmap")
st.markdown(
    "12 weeks (three months) in five phases, written for a speech/audio engineer who has never built an agent, and "
    "aimed at a **Voice Agents engineer** role. **Foundations** (what an agent is, the LLM inside it, tools and the "
    "loop, reasoning and workflow patterns) → **Knowledge** (RAG from scratch, memory and context engineering) → "
    "**Many agents and protocols** (multi-agent systems, MCP, A2A, the industry frameworks) → **Reliability** "
    "(honest evals, prompt-injection defences, production) → **Voice agents** (latency, turn-taking, tools in real "
    "time, deployment, evaluation). Every week adds one piece to a capstone — ResearchCrew, CareerAgent, then a "
    "voice mock-interview coach — and one module of the Claude track."
)

rows = []
for wk, w in content.weeks().items():
    tasks = [t for dd in range(1, 8) for t in plan.tasks_for(wk, dd)]
    done = sum(progress.is_done(d, t.tid) for t in tasks)
    cards = [d["cards"].get(q.qid) for q in w.questions]
    solid = sum(srs.mastery(c) in ("solid", "mastered") for c in cards)
    rows.append({"Week": wk, "Phase": PHASES[w.phase][0], "Starts": plan.date_for(start, wk, 1),
                 "Topic": w.title, "Lab": plan.LABS[w.lab][0] if w.lab in plan.LABS else "project only",
                 "Exercises": len(content.exercises_for(wk)), "Tasks done": done / max(1, len(tasks)),
                 "Cards solid": solid / max(1, len(cards))})
df = pd.DataFrame(rows)

for ph, (name, blurb) in PHASES.items():
    sub = df[df.Phase == name]
    if sub.empty:
        continue
    st.subheader(f"Phase {ph} · {name}")
    st.caption(f"Weeks {sub.Week.min()}–{sub.Week.max()} · {blurb}")
    st.dataframe(
        sub.drop(columns=["Phase"]), hide_index=True, width="stretch",
        column_config={
            "Starts": st.column_config.DateColumn(format="ddd D MMM YYYY"),
            "Tasks done": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
            "Cards solid": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1,
                                                           help="Share of the week's questions you've reviewed "
                                                                "to an interval of 6+ days."),
        })

st.divider()
if cur:
    st.markdown(f"You are in **week {cur[0]}**, day {cur[1]}.")
pick = st.selectbox("Open a week", list(content.weeks()), format_func=lambda k: f"Week {k}: "
                    f"{content.weeks()[k].title}", index=(cur[0] - 1) if cur else 0)
if st.button("Open theory for this week", icon=":material/menu_book:"):
    go_theory(pick)
