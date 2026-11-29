import streamlit as st

from agentprep import content
from agentprep.ui import md

st.title("Claude, step by step")
st.markdown("Twelve modules, one per week (day 6). They take you from your first API call to Claude Code, the "
            "Agent SDK, MCP, skills, hooks, plugins and scheduled agents. Each module ends with a checklist. "
            "Facts are linked to Anthropic's docs as of 29 Nov 2026; features move fast, so follow the links.")
mods = content.claude_modules()
pick = st.session_state.pop("claude_week", None)
for m in mods.values():
    with st.expander(f"Week {m.week} · {m.title}", expanded=(pick == m.week)):
        if m.goal:
            st.info(m.goal)
        md(m.body)
