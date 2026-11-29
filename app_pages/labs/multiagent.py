import json

import plotly.graph_objects as go
import streamlit as st

from agentlab.llm import ScriptedLLM, last_user_text, reply
from agentlab.workflows import as_call, orchestrator_workers
from agentprep.ui import lab_intro, sources

lab_intro(6, "Multi-agent cost & latency",
          "Anthropic reports its multi-agent research system beat a single agent on broad research tasks, at roughly "
          "15× the tokens of a chat; Cognition argues that for tightly coupled work (coding) shared context matters "
          "more and sub-agents make conflicting decisions. This lab models both sides, then runs a real "
          "`orchestrator_workers` with a scripted planner so you can read every message.",
          [("Breadth", "how many independent sub-questions the task really has"),
           ("Coupling", "how much each sub-task depends on decisions made in others"),
           ("Workers", "parallel sub-agents, each with a fresh context")],
          ["Breadth 8, coupling low: multi-agent wins on wall-clock.",
           "Coupling high: the 'conflict risk' term dominates — one agent with good context engineering wins.",
           "In the live run, find what context each worker actually received. Is it enough?"])

c1, c2, c3 = st.columns(3)
breadth = c1.slider("Breadth (independent sub-questions)", 1, 12, 6)
coupling = c2.slider("Coupling (0 = independent, 1 = every step depends on the others)", 0.0, 1.0, 0.2, 0.05)
workers = c3.slider("Workers", 1, 10, 4)
sub_s, sub_tok = 45, 30_000
single_t = breadth * sub_s
multi_t = 20 + -(-breadth // workers) * sub_s + 25
single_tok = int(breadth * sub_tok * 1.5)
multi_tok = int(breadth * sub_tok + (workers + 1) * 12_000)
conflict = 1 - (1 - 0.6 * coupling) ** (workers - 1) if workers > 1 else 0.0
fig = go.Figure([go.Bar(name="wall-clock (s)", x=["single agent", "orchestrator + workers"], y=[single_t, multi_t]),
                 go.Bar(name="tokens (k)", x=["single agent", "orchestrator + workers"], y=[single_tok / 1e3, multi_tok / 1e3])])
fig.update_layout(barmode="group", height=320, margin=dict(t=20))
st.plotly_chart(fig, width="stretch")
st.metric("Risk that workers make conflicting decisions (toy model)", f"{conflict:.0%}")
st.caption("Toy model with made-up constants — the shape of the trade-off, not measured numbers. Measure your own "
           "system with the week-8 harness.")

st.subheader("Live orchestrator-workers (scripted)")
task = st.text_input("Task", "Compare three speech-enhancement families for hearing aids")


def planner(messages, system, tools):
    t = last_user_text(messages)
    if "Break this task" in t:
        return reply(json.dumps(["Summarise statistical gains (Wiener/MMSE) for hearing aids",
                                 "Summarise complex-spectrum DNNs and their latency",
                                 "Summarise diffusion enhancement and few-step variants"]))
    return reply("Final: statistical gains are cheapest; complex DNNs best quality per ms; diffusion needs few-step "
                 "sampling to be viable. (Synthesised from 3 worker reports.)")


out = orchestrator_workers(as_call(ScriptedLLM(policy=planner)), lambda s: f"[worker report on: {s}]",
                           as_call(ScriptedLLM(policy=planner)), task)
for s, r in zip(out["subtasks"], out["results"]):
    st.markdown(f"- **{s}** → {r}")
st.success(out["final"])
st.subheader("MAST: why multi-agent systems fail (Cemri et al.)")
st.markdown("Three families: **specification & system design** (disobeying role or task spec, step repetition, "
            "losing conversation history), **inter-agent misalignment** (withholding information, ignoring other "
            "agents, reasoning–action mismatch), **task verification** (premature termination, no or incorrect "
            "verification). Most fixes are design fixes, not prompt fixes.")
sources(["How we built our multi-agent research system", "Don't Build Multi-Agents", "Why Do Multi-Agent LLM Systems Fail?"])
