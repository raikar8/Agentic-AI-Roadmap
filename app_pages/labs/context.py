import plotly.graph_objects as go
import streamlit as st

from agentlab.llm import estimate_tokens, text_block, tool_use_block
from agentlab.memory import clear_old_tool_results, make_compactor
from agentprep.ui import lab_intro, sources

lab_intro(5, "Context window & compaction",
          "A synthetic 40-step research run: every step the agent calls a tool and gets a long result back. "
          "We apply three strategies to the **same** history and count tokens with `estimate_tokens` (~4 chars per "
          "token). Clearing old tool results is the cheapest, safest first move; summarising (compaction) frees "
          "more but loses detail; caching does not shrink the context, it makes the stable prefix cheaper.",
          [("Steps", "length of the run"), ("Tool-result size", "characters returned per tool call"),
           ("Keep last N", "tool results kept verbatim when clearing"),
           ("Compaction threshold", "tokens above which old turns are summarised")],
          ["Find the step where 'keep everything' passes the threshold.",
           "Keep last 1: what can the agent no longer see? (It can call the tool again.)",
           "Read the compacted history: is the original task still message #1?"])

c1, c2, c3, c4 = st.columns(4)
steps = c1.slider("Steps", 5, 60, 40)
size = c2.slider("Tool-result size (chars)", 500, 40_000, 8_000, 500)
keep = c3.slider("Keep last N", 1, 10, 3)
thr = c4.slider("Compaction threshold (tokens)", 5_000, 100_000, 30_000, 1_000)

msgs = [{"role": "user", "content": "Survey complex-spectrum speech enhancement and reproduce the best baseline."}]
full, cleared, compacted = [], [], []
compactor = make_compactor(lambda s: "Found toy.0004–0006; DD baseline chosen; seeds 0–2 planned.", max_tokens=thr)
cur = list(msgs)
for i in range(steps):
    call = tool_use_block("search_papers", {"query": f"q{i}"}, id=f"t{i}")
    res = {"type": "tool_result", "tool_use_id": f"t{i}", "content": f"result {i}: " + "x" * size}
    for h in (msgs, cur):
        h += [{"role": "assistant", "content": [text_block(f"Step {i}."), call]}, {"role": "user", "content": [res]}]
    cur = compactor(cur)
    full.append(estimate_tokens(msgs))
    cleared.append(estimate_tokens(clear_old_tool_results(msgs, keep)))
    compacted.append(estimate_tokens(cur))
xs = list(range(1, steps + 1))
fig = go.Figure([go.Scatter(x=xs, y=full, name="keep everything"), go.Scatter(x=xs, y=cleared, name=f"clear (keep {keep})"),
                 go.Scatter(x=xs, y=compacted, name="compact")])
fig.add_hline(y=thr, line_dash="dot", annotation_text="threshold")
fig.update_layout(height=340, xaxis_title="step", yaxis_title="tokens in context", margin=dict(t=20))
st.plotly_chart(fig, width="stretch")
st.metric("Tokens sent over the whole run", f"{sum(full):,} → {sum(cleared):,} (clear) / {sum(compacted):,} (compact)")
with st.expander("The compacted history (first 4 messages)"):
    for m in cur[:4]:
        st.code(str(m)[:600])
sources(["Effective context engineering for AI agents", "Lost in the Middle: How Language Models Use Long Contexts",
         "Context Rot: How Increasing Input Tokens Impacts LLM Performance", "Compaction (Claude API docs)"])
