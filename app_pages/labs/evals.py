import numpy as np
import plotly.graph_objects as go
import streamlit as st

from agentlab.evals import bootstrap_ci, cohen_kappa, pareto_front, pass_at_k, pass_hat_k
from agentprep.ui import lab_intro, sources

lab_intro(8, "Eval statistics lab",
          "Agents are stochastic, so a single run proves little. Four tools: **pass@k vs pass^k** (capability vs "
          "reliability), **bootstrap confidence intervals** (how sure is your mean with 30 tasks?), **Cohen's kappa** "
          "(does your LLM judge agree with you beyond chance?) and the **cost–accuracy Pareto front** (Kapoor et al., "
          "*AI Agents That Matter*: report cost with accuracy).",
          [("True success rate", "the agent's real per-trial success probability"),
           ("Tasks / trials", "size of your eval set and repeats per task"),
           ("Judge agreement", "how often the LLM judge gives the same label as you")],
          ["With 20 tasks, how wide is the 95% CI at p = 0.7? With 200?",
           "Judge agrees 85% of the time but kappa is low — find the base rate that causes it.",
           "Which configurations are dominated on the Pareto plot?"])

st.subheader("1 · pass@k vs pass^k")
p = st.slider("True per-trial success rate", 0.05, 0.99, 0.8, 0.01)
ks = list(range(1, 11))
fig = go.Figure([go.Scatter(x=ks, y=[1 - (1 - p) ** k for k in ks], name="pass@k = 1−(1−p)^k"),
                 go.Scatter(x=ks, y=[p ** k for k in ks], name="pass^k = p^k")])
fig.update_layout(height=280, xaxis_title="k", yaxis_range=[0, 1.02], margin=dict(t=20))
st.plotly_chart(fig, width="stretch")
st.caption(f"Estimated from data with n=10, c={round(10 * p)}: pass@3 = {pass_at_k(10, round(10 * p), 3):.2f}, "
           f"pass^3 = {pass_hat_k(10, round(10 * p), 3):.2f}.")

st.subheader("2 · Bootstrap CI")
c1, c2 = st.columns(2)
n = c1.slider("Tasks in the eval set", 5, 500, 30)
seed = c2.number_input("Seed", 0, 1000, 0)
scores = (np.random.default_rng(int(seed)).random(n) < p).astype(float)
est, lo, hi = bootstrap_ci(scores)
st.metric("Measured success", f"{est:.2f}", f"95% CI [{lo:.2f}, {hi:.2f}] · width {hi - lo:.2f}", delta_color="off")

st.subheader("3 · Judge agreement")
c1, c2 = st.columns(2)
base = c1.slider("Share of answers you label 'pass'", 0.05, 0.95, 0.85, 0.05)
agree = c2.slider("Raw agreement of judge with you", 0.5, 1.0, 0.85, 0.01)
rng = np.random.default_rng(1)
human = (rng.random(400) < base).astype(int)
judge = np.where(rng.random(400) < agree, human, 1 - human)
st.metric("Cohen's kappa", f"{cohen_kappa(list(human), list(judge)):.2f}",
          f"raw agreement {np.mean(human == judge):.2f}", delta_color="off")
st.caption("κ corrects for chance agreement. With a skewed base rate a judge that always says 'pass' already agrees "
           "often. Rule of thumb used in this course: trust a judge only at κ ≥ 0.6 on your own labels.")

st.subheader("4 · Cost–accuracy Pareto front")
pts = [("Haiku, no tools", 0.002, 0.41), ("Haiku + retrieval", 0.004, 0.58), ("Sonnet, 1 run", 0.03, 0.71),
       ("Sonnet, vote×5", 0.15, 0.75), ("Sonnet multi-agent", 0.45, 0.78), ("Opus, 1 run", 0.06, 0.77),
       ("Opus, vote×5", 0.30, 0.79)]
front = set(pareto_front(pts))
fig = go.Figure(go.Scatter(x=[c for _, c, _ in pts], y=[a for *_, a in pts], text=[n for n, *_ in pts],
                           mode="markers+text", textposition="top center",
                           marker=dict(size=12, color=["#3b6fb6" if n in front else "#bbbbbb" for n, *_ in pts])))
fig.update_layout(height=340, xaxis=dict(type="log", title="USD per task"), yaxis_title="accuracy", margin=dict(t=20))
st.plotly_chart(fig, width="stretch")
st.caption("Illustrative numbers. Blue = on the front (no other point is both cheaper and better).")
sources(["Demystifying evals for AI agents", "AI Agents That Matter", "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains",
         "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena"])
