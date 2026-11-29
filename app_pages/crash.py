"""Crash course in a week: the essentials of agents and voice agents in seven days."""
import streamlit as st

from agentprep import content
from agentprep.ui import go_theory, lab_link, question_expander

st.title("Crash course in a week")
st.markdown("Interview or project starting soon? Seven days, ~2–3 hours each: the essential theory sections, the labs "
            "that build intuition fastest, and the ★ questions to answer out loud.")
PLAN = [
    ("What an agent is, and the LLM inside it", [(1, 1), (1, 2), (1, 3)], ["autonomy"]),
    ("Tools and the agent loop", [(2, 1), (2, 2), (2, 3)], ["agent_loop"]),
    ("Workflow patterns, RAG and context", [(3, 4), (4, 2), (5, 1), (5, 2)], ["workflows", "context"]),
    ("Multi-agent systems and MCP", [(6, 1), (6, 3), (7, 1), (7, 4)], ["multiagent", "mcp"]),
    ("Evals and security", [(8, 1), (8, 4), (9, 1), (9, 2)], ["evals", "injection"]),
    ("Voice agents: architecture, latency, turn-taking", [(10, 1), (10, 2), (10, 4), (10, 5)], ["voice_latency", "turn_taking"]),
    ("Voice agents: tools in real time, evaluation, system design", [(11, 1), (12, 1), (12, 3)], ["voice_eval"]),
]
weeks = content.weeks()
for i, (title, secs, labs) in enumerate(PLAN, 1):
    with st.expander(f"Day {i} · {title}", expanded=(i == 1)):
        st.markdown("**Read**")
        for wk, dy in secs:
            sec = next(s for s in weeks[wk].days if s.day == dy)
            c1, c2 = st.columns([0.8, 0.2], vertical_alignment="center")
            c1.markdown(f"W{wk} · D{dy} — {sec.title}")
            if c2.button("Open", key=f"crash-{i}-{wk}-{dy}", width="stretch"):
                go_theory(wk, dy)
        st.markdown("**Play**")
        for lab in labs:
            lab_link(lab)
        st.markdown("**Answer out loud (★)**")
        for wk in sorted({w for w, _ in secs}):
            for q in [q for q in weeks[wk].questions if q.core and q.day in {d for w, d in secs if w == wk}]:
                question_expander(q, f"crash{i}")
