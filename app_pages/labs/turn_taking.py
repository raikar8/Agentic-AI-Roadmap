import numpy as np
import plotly.graph_objects as go
import streamlit as st

from agentlab.voice import endpoint, truncate_spoken
from agentprep.ui import lab_intro, sources

lab_intro(11, "Endpointing & barge-in",
          "**Endpointing** decides when the user has finished. Here a synthetic VAD probability track (speech, a "
          "mid-sentence pause, more speech, a noise burst) goes through `agentlab.voice.endpoint`: hysteresis "
          "(start above *on*, keep going above *off*), a minimum speech length, and a silence timeout. "
          "**Barge-in**: when the user talks over the agent, the history must hold what was actually *heard*, not "
          "what was generated — otherwise the agent believes it said things the user never heard.",
          [("on / off", "hysteresis thresholds on the VAD probability"),
           ("Silence timeout", "silence needed to close a segment (adds directly to latency)"),
           ("Min speech", "ignore blips shorter than this (coughs, clicks)"),
           ("Pause length", "the user's mid-sentence pause"), ("Played ms", "how much reply audio played before barge-in")],
          ["Make the timeout shorter than the pause: the turn is cut in two.",
           "Lower min speech to 20 ms: the noise burst becomes a 'turn'.",
           "Set on = off: watch the segment flicker near threshold (why hysteresis exists)."])

c = st.columns(5)
on = c[0].slider("on", 0.3, 0.95, 0.6, 0.05)
off = c[1].slider("off", 0.1, 0.9, 0.4, 0.05)
sil = c[2].slider("Silence timeout (ms)", 100, 1500, 500, 20)
mn = c[3].slider("Min speech (ms)", 20, 400, 120, 10)
pause = c[4].slider("Pause length (ms)", 100, 1200, 400, 20)
rng = np.random.default_rng(0)
f = 20


def seg(ms, level):
    return list(np.clip(level + 0.12 * rng.standard_normal(int(ms // f)), 0, 1))


vad = seg(300, 0.05) + seg(1200, 0.85) + seg(pause, 0.15) + seg(900, 0.8) + seg(900, 0.05) + seg(60, 0.9) + seg(1200, 0.05)
segs = endpoint(vad, f, on, off, mn, sil)
t = np.arange(len(vad)) * f
fig = go.Figure(go.Scatter(x=t, y=vad, name="VAD probability", line=dict(width=1)))
fig.add_hline(y=on, line_dash="dot", annotation_text="on")
fig.add_hline(y=off, line_dash="dot", annotation_text="off")
for s, e in segs:
    fig.add_vrect(x0=s, x1=e, fillcolor="green", opacity=0.15, line_width=0)
fig.update_layout(height=300, xaxis_title="ms", yaxis_range=[0, 1.05], margin=dict(t=20))
st.plotly_chart(fig, width="stretch")
st.markdown(f"**{len(segs)} turn(s)** detected: " + ", ".join(f"{s:.0f}–{e:.0f} ms" for s, e in segs) +
            ("  ✅ one turn, as intended" if len(segs) == 1 else "  ⚠️ the user said one sentence"))

st.subheader("Barge-in history repair")
reply = st.text_area("Agent reply (generated)", "Your appointment is on Tuesday at nine fifteen with Doctor Rao. "
                     "Shall I also send a reminder to your phone the evening before?")
played = st.slider("Audio played before the user interrupted (ms)", 0, 8000, 2500, 100)
heard = truncate_spoken(reply, played)
st.markdown(f"**Store in history:** “{heard or '(nothing)'}” — not the full reply.")
st.caption("Pipecat and LiveKit do this for you if you wire interruptions correctly; test it anyway (week 12).")
sources(["Universals and cultural variation in turn-taking in conversation",
         "Full-Duplex-Bench: A Benchmark to Evaluate Full-duplex Spoken Dialogue Models on Turn-taking Capabilities",
         "Moshi: a speech-text foundation model for real-time dialogue"])
