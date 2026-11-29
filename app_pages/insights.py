import datetime as dt
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agentprep import insights, progress
from agentprep.ui import data, go_theory

d = data()
start, today = progress.start_date(d), dt.date.today()
st.title("Insights")
st.caption("Your progress data turned into decisions: are you on pace, where are you weak, what should you do next?")

p = insights.pace(d, start, today)
c = st.columns(4)
c[0].metric("Tasks done", f"{p['done']}/{p['total']}")
c[1].metric("Behind plan", p["behind"], help="Tasks scheduled up to today that aren't ticked yet.")
c[2].metric("Pace (last 14 days)", f"{p['rate_per_day']}/day")
c[3].metric("Projected finish", f"{p['projected_finish']:%d %b %Y}" if p["projected_finish"] else "—",
            f"{p['late_days']:+d} days vs plan" if p["late_days"] is not None else None, delta_color="inverse")

st.subheader("Do next")
for a in insights.next_actions(d, start, today):
    st.markdown(f"- {a}")

st.subheader("By week")
wk = pd.DataFrame(insights.weekly(d))
fig = go.Figure([go.Bar(name="tasks done", x=wk.week, y=wk.tasks_done),
                 go.Bar(name="cards solid", x=wk.week, y=wk.cards_solid)])
fig.update_layout(barmode="group", height=300, yaxis=dict(range=[0, 1], tickformat=".0%"), margin=dict(t=20),
                  xaxis_title="week")
st.plotly_chart(fig, width="stretch")

st.subheader("Weak topics (from mock interviews)")
weak = insights.weak_topics(d)
if weak:
    st.dataframe(pd.DataFrame(weak), hide_index=True, width="stretch")
    pick = st.selectbox("Re-read the week for", [w["tag"] for w in weak if w["week"]])
    if pick and st.button("Open theory", icon=":material/menu_book:"):
        go_theory(next(w["week"] for w in weak if w["tag"] == pick))
else:
    st.info("Do a mock interview (Self-test page) to see which topics need work.")

st.subheader("Export for a review")
st.caption("Bring this file to a review session with Claude after two weeks: \"here's my data — what should change?\"")
st.download_button("Download insights.json", json.dumps(insights.export(d, start, today), indent=1, default=str),
                   file_name=f"agentlab-insights-{today.isoformat()}.json", mime="application/json")
