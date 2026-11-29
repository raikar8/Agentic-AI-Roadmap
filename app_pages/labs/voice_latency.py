import plotly.graph_objects as go
import streamlit as st

from agentlab.voice import LatencyModel, TurnOptions, simulate_turn
from agentprep.ui import lab_intro, sources

lab_intro(10, "Voice-agent latency waterfall",
          "One voice turn on a millisecond timeline, t = 0 at the start of the user's speech. **Voice-to-voice "
          "latency** runs from the end of the user's speech to the first reply audio reaching them. The defaults are "
          "illustrative placeholders, not measurements — replace them with numbers from your own stack (week 12). "
          "Humans leave gaps of roughly 200 ms between turns across languages (Stivers et al., PNAS 2009), which is "
          "why every stage matters.",
          [("Endpoint silence", "how long the endpointer waits in silence before ending the turn"),
           ("LLM TTFT / tokens per s", "time to first token, output speed"),
           ("Tool", "one API round trip"), ("Stream TTS", "speak the first sentence while the rest is generated"),
           ("Filler", "say 'Let me check that' while the tool runs"),
           ("Speculative tool", "start the LLM on a confident partial transcript during the silence wait")],
          ["Turn off streaming TTS: how much does a 60-token reply cost you?",
           "With a 900 ms tool, compare filler vs no filler: which number did the filler change, and which not?",
           "Turn on speculation: what risk did you just accept? (The transcript may still change.)"])

c = st.columns(4)
lm = LatencyModel(endpoint_silence_ms=c[0].slider("Endpoint silence (ms)", 100, 1200, 500, 50),
                  asr_final_ms=c[1].slider("ASR final (ms)", 30, 600, 150, 10),
                  llm_ttft_ms=c[2].slider("LLM TTFT (ms)", 100, 2000, 450, 50),
                  llm_tokens_per_s=c[3].slider("LLM tokens/s", 20, 200, 60, 5),
                  tool_ms=c[0].slider("Tool (ms)", 0, 3000, 900, 50),
                  tts_ttfb_ms=c[1].slider("TTS first byte (ms)", 50, 800, 200, 10),
                  network_ms=c[2].slider("Network (ms)", 0, 300, 60, 10))
o = st.columns(4)
opt = TurnOptions(uses_tool=o[0].toggle("Uses a tool", True), filler=o[1].toggle("Filler phrase", False),
                  stream_tts=o[2].toggle("Stream TTS", True), speculative_tool=o[3].toggle("Speculative tool", False))
sim = simulate_turn(lm, opt)
lanes = ["user", "vad", "asr", "llm", "tool", "tts", "audio"]
ev = sim["events"]
fig = go.Figure()
for e in ev:
    fig.add_trace(go.Scatter(x=[e.t_ms], y=[e.lane], mode="markers", marker=dict(size=11),
                             hovertext=f"{e.t_ms:.0f} ms — {e.what}", hoverinfo="text", showlegend=False))
fig.add_vrect(x0=1800, x1=1800 + sim["voice_to_voice_ms"], fillcolor="orange", opacity=0.12, line_width=0,
              annotation_text="voice-to-voice")
fig.update_layout(height=360, xaxis_title="ms since the user started speaking",
                  yaxis=dict(categoryorder="array", categoryarray=lanes[::-1]), margin=dict(t=30))
st.plotly_chart(fig, width="stretch")
m = st.columns(2)
m[0].metric("Voice-to-voice", f"{sim['voice_to_voice_ms']:.0f} ms")
m[1].metric("Silence until any audio", f"{sim['silent_gap_ms']:.0f} ms")
st.dataframe([{"t (ms)": round(e.t_ms), "lane": e.lane, "event": e.what} for e in ev], hide_index=True, width="stretch")
sources(["Universals and cultural variation in turn-taking in conversation", "Pipecat", "LiveKit Agents: voice agents",
         "Fine-grained tool streaming (Claude API docs)"])

st.subheader("Your measurements (week 10 build day)")
st.caption("Upload a CSV with one row per turn and these columns, all in ms on one clock: "
           "`vad_end, asr_final, llm_first_token, tts_start, audio_out`.")
up = st.file_uploader("Latency CSV", type="csv")
if up is not None:
    import pandas as pd
    df = pd.read_csv(up)
    need = ["vad_end", "asr_final", "llm_first_token", "tts_start", "audio_out"]
    missing = [c for c in need if c not in df.columns]
    if missing:
        st.error(f"Missing columns: {missing}")
    else:
        stages = pd.DataFrame({"ASR final": df.asr_final - df.vad_end,
                               "LLM first token": df.llm_first_token - df.asr_final,
                               "to first TTS chunk": df.tts_start - df.llm_first_token,
                               "TTS + transport": df.audio_out - df.tts_start,
                               "after end of turn (total)": df.audio_out - df.vad_end})
        summary = stages.quantile([0.5, 0.95]).T.round(0)
        summary.columns = ["p50 (ms)", "p95 (ms)"]
        st.dataframe(summary, width="stretch")
        st.caption(f"{len(df)} turns. Add your endpoint silence setting to the total to get voice-to-voice latency "
                   "(the VAD end timestamp is taken after the silence wait in most pipelines — check yours).")
