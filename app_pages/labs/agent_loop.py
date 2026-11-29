import json

import streamlit as st

from agentlab.cost import usage_cost
from agentlab.examples.tool_loop import add, offline, snr_db
from agentlab import Agent
from agentlab.llm import ScriptedLLM, default_llm
from agentprep.ui import lab_intro

lab_intro(2, "Agent loop X-ray",
          "An agent is a model, tools and a loop. Each call sends the **whole history**; the model replies either "
          "with text (`stop_reason: end_turn`) or with `tool_use` blocks; your code runs the tools and sends "
          "`tool_result` blocks back in a user message, matched by `tool_use_id`.",
          [("Use Claude", "runs the real API if ANTHROPIC_API_KEY is set; otherwise a scripted model with the same shapes"),
           ("Step", "which message of the history to inspect")],
          ["Find the tool_use_id in step 2 and its matching tool_result in step 3.",
           "Watch input tokens grow on every call although each new message is short.",
           "Change the question so no tool is needed and see the loop stop after one call."])

q = st.text_input("Task", "Signal power 2.0, noise power 0.05: what's the SNR in dB, and what is it after adding a 3 dB gain?")
use_claude = st.toggle("Use Claude (needs ANTHROPIC_API_KEY)", False)
llm = default_llm(offline) if use_claude else ScriptedLLM(policy=offline)
if st.button("Run the agent", type="primary") or "loop_res" not in st.session_state:
    st.session_state.loop_res = Agent(llm, [snr_db, add], system="Use tools for arithmetic. Answer in one sentence.").run(q)
res = st.session_state.loop_res
st.success(res.text)
c1, c2, c3 = st.columns(3)
c1.metric("LLM calls", res.steps)
c2.metric("Tokens in / out", f"{res.usage.input_tokens} / {res.usage.output_tokens}")
c3.metric("Cost (Sonnet 5.5 prices)", f"${usage_cost(res.usage, 'claude-sonnet-5-5'):.5f}")

i = st.slider("Message", 1, len(res.messages), len(res.messages))
m = res.messages[i - 1]
st.markdown(f"**#{i} · role = `{m['role']}`**")
st.code(json.dumps(m["content"], indent=2, default=str), language="json")
st.subheader("Trace")
st.code(res.trace.pretty())
rows = [{"call": s.name, "input tokens": s.attrs.get("input_tokens"), "output tokens": s.attrs.get("output_tokens"),
         "stop": s.attrs.get("stop_reason")} for s in res.trace.spans if s.kind == "llm"]
st.dataframe(rows, hide_index=True)
