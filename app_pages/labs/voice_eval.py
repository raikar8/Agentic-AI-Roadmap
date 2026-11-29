import math

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from agentlab.evals import pass_hat_k
from agentprep.ui import lab_intro, sources

lab_intro(12, "Voice-agent evaluation",
          "Simulated callers book appointments by saying a date, a time and a 6-digit member number. An ASR noise "
          "model corrupts words (substitutions such as *fifteen → fifty*, digit drops). The agent either "
          "**trusts the transcript** or **confirms critical slots** ('That's member 4-1-7-2-0-9, right?'), which "
          "costs a turn. Success = the booking tool receives the exact intended arguments. We report pass^k across "
          "repeated trials, the reliability metric from τ-bench that voice benchmarks such as τ-Voice also adopt.",
          [("Word error rate", "share of words the ASR gets wrong"),
           ("Confirm critical slots", "read back member number and time before acting"),
           ("Trials", "independent simulated calls per scenario")],
          ["At 5% WER, how often does 'trust' book the wrong member?",
           "Confirmation: what does it do to success and to average call length?",
           "Raise trials to 8: pass^8 vs mean success — which would you put on a dashboard?"])

c = st.columns(3)
wer = c[0].slider("Word error rate", 0.0, 0.3, 0.06, 0.01)
confirm = c[1].toggle("Confirm critical slots", True)
trials = c[2].slider("Trials per scenario", 1, 10, 4)
rng = np.random.default_rng(42)
N = 40
words_per_call = 6 + 3           # 6 digits + date + time + name
succ = np.zeros((N, trials), bool)
turns = []
for i in range(N):
    for j in range(trials):
        errs = rng.random(words_per_call) < wer
        if not errs.any():
            succ[i, j], t = True, (5 if confirm else 4)
        elif confirm:
            # the caller corrects a read-back; each error caught with p=0.9, costs one extra turn
            caught = rng.random(errs.sum()) < 0.9
            succ[i, j], t = bool(caught.all()), 5 + int(errs.sum())
        else:
            succ[i, j], t = False, 4
        turns.append(t)
k = trials
c_per = succ.sum(1)
ph = np.mean([pass_hat_k(trials, int(c), k) for c in c_per])
m = st.columns(3)
m[0].metric("Mean success per call", f"{succ.mean():.0%}")
m[1].metric(f"pass^{k} (all {k} trials succeed)", f"{ph:.0%}")
m[2].metric("Average turns per call", f"{np.mean(turns):.1f}")
ws = np.linspace(0, 0.3, 31)
p_ok = (1 - ws) ** words_per_call
p_conf = [sum(math.comb(words_per_call, e) * (1 - w) ** (words_per_call - e) * w ** e * 0.9 ** e
              for e in range(words_per_call + 1)) for w in ws]
fig = go.Figure([go.Scatter(x=ws, y=p_ok ** k, name=f"trust transcript — pass^{k}"),
                 go.Scatter(x=ws, y=np.array(p_conf) ** k, name=f"confirm slots — pass^{k}")])
fig.update_layout(height=300, xaxis_title="word error rate", yaxis_range=[0, 1.02], margin=dict(t=20))
st.plotly_chart(fig, width="stretch")
st.caption("Toy model: independent word errors, a cooperative caller. Real ASR errors cluster on numbers, names "
           "and accents — evaluate on audio you recorded, with the benchmarks listed below as references.")
sources(["τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains",
         "τ-Voice: Benchmarking Full-Duplex Voice Agents on Real-World Domains",
         "EVA-Bench: A New End-to-end Framework for Evaluating Voice Agents",
         "VoiceBench: Benchmarking LLM-Based Voice Assistants"])
