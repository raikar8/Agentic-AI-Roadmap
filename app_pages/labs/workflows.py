import plotly.graph_objects as go
import streamlit as st

from agentlab.llm import ScriptedLLM, last_user_text, reply
from agentlab.workflows import as_call, route
from agentprep.ui import lab_intro, sources

lab_intro(3, "Workflow patterns playground",
          "Anthropic's five workflow patterns — **prompt chaining, routing, parallelisation (sectioning / voting), "
          "orchestrator-workers, evaluator-optimizer** — are code paths you write around LLM calls. Each trades "
          "latency and tokens for quality differently. The cost model below is a back-of-envelope simulator; the "
          "router at the bottom runs real `agentlab.workflows.route` code with a scripted classifier.",
          [("Calls / latency per call", "how many LLM calls a pattern makes and how long one takes"),
           ("Parallel width", "sub-tasks run at the same time (sectioning, voting, workers)"),
           ("Refinement rounds", "generate → critique → revise iterations")],
          ["Make voting 5-wide: tokens ×5, wall-clock almost unchanged.",
           "Add evaluator rounds and watch latency grow linearly — set a stopping rule, not a fixed count.",
           "Route 'I want to cancel my booking' and 'what's your refund policy?' — which needs an agent at all?"])

c1, c2, c3, c4 = st.columns(4)
lat = c1.slider("Latency per LLM call (s)", 0.3, 10.0, 2.0, 0.1)
tok = c2.slider("Tokens per call", 200, 20_000, 2_000, 100)
width = c3.slider("Parallel width", 1, 10, 4)
rounds = c4.slider("Refinement rounds", 1, 6, 2)
P = {"single call": (1, 1),
     "chain (3 steps)": (3, 3),
     "routing (classify + 1)": (2, 2),
     "parallel sectioning": (width + 1, 2),
     "voting": (width, 1),
     "orchestrator-workers": (width + 2, 3),
     "evaluator-optimizer": (2 * rounds, 2 * rounds)}
names = list(P)
fig = go.Figure([go.Bar(name="tokens (k)", x=names, y=[P[n][0] * tok / 1e3 for n in names]),
                 go.Bar(name="wall-clock (s)", x=names, y=[P[n][1] * lat for n in names])])
fig.update_layout(barmode="group", height=360, margin=dict(t=20))
st.plotly_chart(fig, width="stretch")
st.caption("Calls on the critical path set wall-clock; total calls set tokens. Parallel patterns buy speed with tokens.")

st.subheader("Live router")
ROUTES = {"faq": lambda x: "FAQ answer from the knowledge base (single call + retrieval).",
          "booking": lambda x: "Booking flow: an agent with calendar tools, confirms before acting (L4).",
          "human": lambda x: "Handing over to a human — complaint or legal topic."}


def classifier(messages, system, tools):
    t = last_user_text(messages).split("Request:")[-1].lower()
    lab = "booking" if any(w in t for w in ("book", "cancel", "reschedule")) else \
        "human" if any(w in t for w in ("complain", "lawyer", "angry")) else "faq"
    return reply(lab)


text = st.text_input("Caller says", "I want to cancel my booking for tomorrow")
label, out = route(as_call(ScriptedLLM(policy=classifier)), ROUTES, text, default="faq")
st.info(f"route → **{label}**: {out}")
sources(["Building effective agents", "ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models",
         "Self-Consistency Improves Chain of Thought Reasoning in Language Models"])
