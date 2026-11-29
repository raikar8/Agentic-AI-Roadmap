import json

import streamlit as st

from agentlab.mcp_min import InProcessClient, MiniServer, _demo_registry, request
from agentprep.ui import lab_intro, sources

lab_intro(7, "MCP wire inspector",
          "MCP is JSON-RPC 2.0 between a client (your agent host) and a server (tools, resources, prompts). This "
          "lab talks to `agentlab.mcp_min.MiniServer`, a from-scratch teaching server with the core shapes "
          "(`server/discover`, `tools/list`, `tools/call`, JSON-RPC errors). It is **not** a complete implementation "
          "of the 2026-07-28 spec — use the official SDK for real servers (ResearchCrew ships one).",
          [("Method", "the JSON-RPC method to send"), ("Params", "the params object, as JSON")],
          ["Call tools/list and find the JSON Schema the model will see.",
           "Call tools/call with a wrong argument type: is it a JSON-RPC error or a tool error (isError)? Why does it matter?",
           "Call a method that doesn't exist and read the error code (-32601)."])

server = MiniServer(_demo_registry())
EX = {"server/discover": {}, "tools/list": {},
      "tools/call": {"name": "snr_db", "arguments": {"signal_power": 2.0, "noise_power": 0.05}},
      "tools/call (bad args)": {"name": "snr_db", "arguments": {"signal_power": "loud"}},
      "nope/unknown": {}}
pick = st.selectbox("Example", list(EX))
method = st.text_input("Method", pick.split(" ")[0])
params = st.text_area("Params (JSON)", json.dumps(EX[pick], indent=2), height=140)
try:
    msg = request(1, method, json.loads(params or "{}"))
except json.JSONDecodeError as e:
    st.error(f"Params are not valid JSON: {e}")
    st.stop()
c1, c2 = st.columns(2)
c1.markdown("**→ request**")
c1.code(json.dumps(msg, indent=2), language="json")
c2.markdown("**← response**")
c2.code(json.dumps(server.handle(msg), indent=2), language="json")
st.subheader("What the model sees")
st.caption("The client converts MCP tool listings to Anthropic tool definitions:")
st.code(json.dumps(InProcessClient(server).as_anthropic_tools(), indent=2), language="json")
sources(["Model Context Protocol specification (2026-07-28)", "The 2026-07-28 MCP Specification",
         "Code execution with MCP: Building more efficient agents"])
